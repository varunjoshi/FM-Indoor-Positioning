"""Radio fingerprint database management."""

import json
import logging
import shutil
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Tuple, Optional
import numpy as np
import config


logger = logging.getLogger(__name__)


class RadioMap:
    """Manages the radio fingerprint database."""
    
    def __init__(self, db_file: str = config.DATABASE_FILE):
        self.db_file = Path(db_file)
        self.fingerprints = self._load()
        self._ensure_backup_dir()
    
    def _ensure_backup_dir(self):
        """Create backup directory if it doesn't exist."""
        Path(config.BACKUP_DIR).mkdir(exist_ok=True)
    
    def _load(self) -> List[Dict]:
        """Load existing fingerprints from disk."""
        if self.db_file.exists():
            try:
                with open(self.db_file) as f:
                    data = json.load(f)
                logger.info(f"Loaded {len(data)} fingerprints from {self.db_file}")
                return data
            except json.JSONDecodeError as e:
                logger.error(f"Corrupted database file: {e}")
                # Try to restore from backup
                backup = self._get_latest_backup()
                if backup:
                    logger.info(f"Restoring from backup: {backup}")
                    shutil.copy(backup, self.db_file)
                    return self._load()
                return []
        return []
    
    def save(self):
        """Save fingerprints to disk with backup."""
        # Create backup before saving
        if self.db_file.exists():
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = Path(config.BACKUP_DIR) / f"radio_map_{timestamp}.json"
            shutil.copy(self.db_file, backup_file)
            logger.debug(f"Created backup: {backup_file}")
        
        # Save current data
        with open(self.db_file, 'w') as f:
            json.dump(self.fingerprints, f, indent=2)
        logger.info(f"Saved {len(self.fingerprints)} fingerprints")
        
        # Clean old backups (keep last 10)
        self._cleanup_old_backups(keep=10)
    
    def _cleanup_old_backups(self, keep: int = 10):
        """Remove old backup files, keeping only the most recent."""
        backup_dir = Path(config.BACKUP_DIR)
        backups = sorted(backup_dir.glob("radio_map_*.json"), 
                        key=lambda p: p.stat().st_mtime,
                        reverse=True)
        
        for old_backup in backups[keep:]:
            old_backup.unlink()
            logger.debug(f"Removed old backup: {old_backup}")
    
    def _get_latest_backup(self) -> Optional[Path]:
        """Get the most recent backup file."""
        backup_dir = Path(config.BACKUP_DIR)
        backups = sorted(backup_dir.glob("radio_map_*.json"),
                        key=lambda p: p.stat().st_mtime,
                        reverse=True)
        return backups[0] if backups else None
    
    def add_fingerprint(self, location: str, fingerprint: Dict[float, float],
                       metadata: Optional[Dict] = None):
        """Add a new location fingerprint."""
        record = {
            "location": location,
            "timestamp": time.time(),
            "fingerprint": fingerprint,
            "metadata": metadata or {}
        }
        
        self.fingerprints.append(record)
        self.save()
        logger.info(f"Added fingerprint for: {location}")
    
    def remove_fingerprint(self, index: int) -> bool:
        """Remove a fingerprint by index."""
        if 0 <= index < len(self.fingerprints):
            removed = self.fingerprints.pop(index)
            self.save()
            logger.info(f"Removed fingerprint: {removed['location']}")
            return True
        return False
    
    def update_fingerprint(self, index: int, location: str = None,
                          fingerprint: Dict[float, float] = None) -> bool:
        """Update an existing fingerprint."""
        if 0 <= index < len(self.fingerprints):
            if location:
                self.fingerprints[index]["location"] = location
            if fingerprint:
                self.fingerprints[index]["fingerprint"] = fingerprint
                self.fingerprints[index]["timestamp"] = time.time()
            self.save()
            return True
        return False
    
    def locate(self, current_fingerprint: Dict[float, float],
              top_n: int = 3) -> List[Tuple[str, float, Dict]]:
        """
        Find closest matching locations using signal strength comparison.
        
        Args:
            current_fingerprint: Current signal fingerprint
            top_n: Number of top matches to return
            
        Returns:
            List of (location_name, similarity_score, metadata) tuples
        """
        if not self.fingerprints:
            raise ValueError("No fingerprints in database. Record some locations first.")
        
        matches = []
        
        for record in self.fingerprints:
            score = self._compare_fingerprints(
                current_fingerprint,
                record["fingerprint"]
            )
            matches.append((
                record["location"],
                score,
                record.get("metadata", {})
            ))
        
        # Sort by score and return top N
        matches.sort(key=lambda x: x[1], reverse=True)
        return matches[:top_n]
    
    def _compare_fingerprints(self, fp1: Dict[float, float],
                             fp2: Dict[float, float]) -> float:
        """
        Compare two fingerprints using multiple metrics.
        
        Combines:
        - Correlation coefficient (pattern matching)
        - Euclidean distance (absolute strength)
        - Jaccard similarity (frequency overlap)
        """
        common_freqs = set(fp1.keys()) & set(fp2.keys())
        
        if len(common_freqs) < config.MIN_OVERLAP_FREQUENCIES:
            return 0.0
        
        # Extract signal strengths for common frequencies
        freqs_sorted = sorted(common_freqs)
        signals1 = np.array([fp1[f] for f in freqs_sorted])
        signals2 = np.array([fp2[f] for f in freqs_sorted])
        
        # 1. Correlation coefficient (pattern similarity)
        correlation = 0.0
        if len(signals1) > 1:
            corr_matrix = np.corrcoef(signals1, signals2)
            correlation = corr_matrix[0, 1] if not np.isnan(corr_matrix[0, 1]) else 0.0
        
        # 2. Normalized euclidean distance (strength similarity)
        distance = np.linalg.norm(signals1 - signals2)
        max_distance = np.linalg.norm(signals1) + np.linalg.norm(signals2)
        normalized_distance = 1 - (distance / max_distance if max_distance > 0 else 0)
        
        # 3. Jaccard similarity (frequency overlap)
        all_freqs = set(fp1.keys()) | set(fp2.keys())
        jaccard = len(common_freqs) / len(all_freqs)
        
        # Weighted combination
        score = (0.5 * correlation +
                0.3 * normalized_distance +
                0.2 * jaccard)
        
        return max(0.0, min(1.0, score))  # Clamp to [0, 1]
    
    def get_statistics(self) -> Dict:
        """Get database statistics."""
        if not self.fingerprints:
            return {
                "total_locations": 0,
                "total_frequencies": 0,
                "avg_frequencies_per_location": 0,
                "oldest_record": None,
                "newest_record": None
            }
        
        timestamps = [fp["timestamp"] for fp in self.fingerprints]
        freq_counts = [len(fp["fingerprint"]) for fp in self.fingerprints]
        
        return {
            "total_locations": len(self.fingerprints),
            "total_frequencies": sum(freq_counts),
            "avg_frequencies_per_location": np.mean(freq_counts),
            "min_frequencies": min(freq_counts),
            "max_frequencies": max(freq_counts),
            "oldest_record": datetime.fromtimestamp(min(timestamps)).strftime("%Y-%m-%d %H:%M:%S"),
            "newest_record": datetime.fromtimestamp(max(timestamps)).strftime("%Y-%m-%d %H:%M:%S")
        }
    
    def export_csv(self, output_file: str):
        """Export fingerprints to CSV format."""
        import csv
        
        with open(output_file, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["Location", "Timestamp", "Frequency_MHz", "Signal_Strength_dB"])
            
            for record in self.fingerprints:
                location = record["location"]
                timestamp = datetime.fromtimestamp(record["timestamp"]).isoformat()
                
                for freq, strength in sorted(record["fingerprint"].items()):
                    writer.writerow([location, timestamp, freq, strength])
        
        logger.info(f"Exported to {output_file}")
