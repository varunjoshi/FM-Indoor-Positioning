"""Visualization tools for FM fingerprints and location data."""

import logging
from pathlib import Path
from typing import Dict, List, Tuple
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
import numpy as np


logger = logging.getLogger(__name__)


class FingerprintVisualizer:
    """Create visualizations of FM fingerprints and location data."""
    
    @staticmethod
    def plot_fingerprint(fingerprint: Dict[float, float], 
                        title: str = "FM Signal Fingerprint",
                        output_file: str = "fingerprint.png"):
        """Create a bar chart of signal strengths."""
        if not fingerprint:
            logger.warning("Empty fingerprint, cannot plot")
            return
        
        freqs = sorted(fingerprint.keys())
        strengths = [fingerprint[f] for f in freqs]
        
        plt.figure(figsize=(12, 6))
        plt.bar(freqs, strengths, width=0.1, color='steelblue', alpha=0.8)
        plt.xlabel('Frequency (MHz)')
        plt.ylabel('Signal Strength (dB)')
        plt.title(title)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(output_file, dpi=150)
        plt.close()
        
        logger.info(f"Saved fingerprint plot to {output_file}")
    
    @staticmethod
    def plot_comparison(fp1: Dict[float, float], fp2: Dict[float, float],
                       label1: str = "Location 1", label2: str = "Location 2",
                       output_file: str = "comparison.png"):
        """Compare two fingerprints side by side."""
        all_freqs = sorted(set(fp1.keys()) | set(fp2.keys()))
        strengths1 = [fp1.get(f, -120) for f in all_freqs]
        strengths2 = [fp2.get(f, -120) for f in all_freqs]
        
        x = np.arange(len(all_freqs))
        width = 0.35
        
        plt.figure(figsize=(14, 6))
        plt.bar(x - width/2, strengths1, width, label=label1, alpha=0.8)
        plt.bar(x + width/2, strengths2, width, label=label2, alpha=0.8)
        
        plt.xlabel('Frequency (MHz)')
        plt.ylabel('Signal Strength (dB)')
        plt.title('Fingerprint Comparison')
        plt.xticks(x[::5], [f"{f:.1f}" for f in all_freqs[::5]], rotation=45)
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.savefig(output_file, dpi=150)
        plt.close()
        
        logger.info(f"Saved comparison plot to {output_file}")
    
    @staticmethod
    def plot_heatmap(fingerprints: List[Tuple[str, Dict[float, float]]],
                    output_file: str = "heatmap.png"):
        """Create a heatmap showing signal variations across locations."""
        if not fingerprints:
            logger.warning("No fingerprints to plot")
            return
        
        # Get all unique frequencies
        all_freqs = sorted(set(
            freq for _, fp in fingerprints for freq in fp.keys()
        ))
        
        # Build matrix: locations x frequencies
        locations = [loc for loc, _ in fingerprints]
        matrix = np.zeros((len(locations), len(all_freqs)))
        
        for i, (_, fp) in enumerate(fingerprints):
            for j, freq in enumerate(all_freqs):
                matrix[i, j] = fp.get(freq, -120)
        
        plt.figure(figsize=(16, max(8, len(locations) * 0.5)))
        plt.imshow(matrix, aspect='auto', cmap='viridis', interpolation='nearest')
        plt.colorbar(label='Signal Strength (dB)')
        
        plt.xlabel('Frequency (MHz)')
        plt.ylabel('Location')
        plt.title('Signal Strength Heatmap Across Locations')
        
        # Set ticks
        plt.yticks(range(len(locations)), locations)
        freq_labels = [f"{f:.1f}" for f in all_freqs[::max(1, len(all_freqs)//20)]]
        plt.xticks(range(0, len(all_freqs), max(1, len(all_freqs)//20)), 
                   freq_labels, rotation=45)
        
        plt.tight_layout()
        plt.savefig(output_file, dpi=150)
        plt.close()
        
        logger.info(f"Saved heatmap to {output_file}")
    
    @staticmethod
    def plot_location_map(fingerprints: List[Dict],
                         current_location: str = None,
                         output_file: str = "location_map.png"):
        """
        Plot a 2D map of recorded locations using dimensionality reduction.
        
        Uses signal fingerprints to estimate relative positions.
        """
        if len(fingerprints) < 2:
            logger.warning("Need at least 2 fingerprints for location map")
            return
        
        from scipy.spatial.distance import pdist, squareform
        
        # Build distance matrix based on fingerprint similarity
        n = len(fingerprints)
        distances = np.zeros((n, n))
        
        for i in range(n):
            for j in range(i+1, n):
                fp1 = fingerprints[i]["fingerprint"]
                fp2 = fingerprints[j]["fingerprint"]
                
                # Calculate dissimilarity (1 - similarity)
                common = set(fp1.keys()) & set(fp2.keys())
                if common:
                    s1 = np.array([fp1[f] for f in sorted(common)])
                    s2 = np.array([fp2[f] for f in sorted(common)])
                    dist = np.linalg.norm(s1 - s2)
                else:
                    dist = 100  # Max distance for no overlap
                
                distances[i, j] = distances[j, i] = dist
        
        # Use MDS to get 2D coordinates
        from scipy.linalg import eigh
        
        # Classical MDS
        H = np.eye(n) - np.ones((n, n)) / n
        B = -0.5 * H @ (distances ** 2) @ H
        eigenvalues, eigenvectors = eigh(B)
        
        # Take top 2 eigenvectors
        idx = eigenvalues.argsort()[::-1]
        coords = eigenvectors[:, idx[:2]] * np.sqrt(np.maximum(eigenvalues[idx[:2]], 0))
        
        # Plot
        plt.figure(figsize=(10, 8))
        plt.scatter(coords[:, 0], coords[:, 1], s=100, c='steelblue', alpha=0.6)
        
        # Label points
        for i, fp in enumerate(fingerprints):
            location = fp["location"]
            if location == current_location:
                plt.scatter(coords[i, 0], coords[i, 1], s=200, c='red', marker='*', 
                           edgecolors='black', linewidths=2, label='Current')
            plt.annotate(location, (coords[i, 0], coords[i, 1]),
                        xytext=(5, 5), textcoords='offset points',
                        fontsize=8, alpha=0.8)
        
        plt.xlabel('Dimension 1')
        plt.ylabel('Dimension 2')
        plt.title('Location Map (Estimated from Signal Patterns)')
        plt.grid(True, alpha=0.3)
        if current_location:
            plt.legend()
        plt.tight_layout()
        plt.savefig(output_file, dpi=150)
        plt.close()
        
        logger.info(f"Saved location map to {output_file}")
