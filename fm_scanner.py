"""FM signal scanning using RTL-SDR hardware."""

import subprocess
import logging
from pathlib import Path
from typing import Dict, Optional
import time
import config


logger = logging.getLogger(__name__)


class FMScanner:
    """Handles FM signal scanning using RTL-SDR."""
    
    def __init__(self, fm_range=(config.FM_RANGE_START, config.FM_RANGE_END), 
                 bin_size=config.BIN_SIZE):
        self.fm_range = fm_range
        self.bin_size = bin_size
        self._verify_rtl_sdr()
        
    def _verify_rtl_sdr(self) -> bool:
        """Check if RTL-SDR tools are installed and device is connected."""
        try:
            result = subprocess.run(
                ["rtl_test", "-t"],
                capture_output=True,
                text=True,
                timeout=2
            )
            if "No supported devices found" in result.stderr:
                raise RuntimeError(
                    "No RTL-SDR device detected. Please connect your RTL-SDR dongle."
                )
            logger.info("RTL-SDR device detected")
            return True
        except FileNotFoundError:
            raise RuntimeError(
                "rtl-sdr tools not found. Please install:\n"
                "Windows: https://osmocom.org/projects/rtl-sdr/wiki/Rtl-sdr\n"
                "Linux: sudo apt install rtl-sdr\n"
                "Mac: brew install rtl-sdr"
            )
        except subprocess.TimeoutExpired:
            logger.warning("RTL-SDR test timed out, proceeding anyway")
            return True
        
    def scan(self, duration: int = config.DEFAULT_SCAN_DURATION, 
             progress_callback: Optional[callable] = None) -> Dict[float, float]:
        """
        Scan FM band and return frequency -> signal strength mapping.
        
        Args:
            duration: Scan duration in seconds
            progress_callback: Optional callback(percent, message) for progress updates
            
        Returns:
            Dict mapping frequency (MHz) to signal strength (dB)
        """
        if duration < config.MIN_SCAN_DURATION:
            duration = config.MIN_SCAN_DURATION
        elif duration > config.MAX_SCAN_DURATION:
            duration = config.MAX_SCAN_DURATION
            
        logger.info(f"Scanning FM band for {duration} seconds")
        if progress_callback:
            progress_callback(0, "Starting scan...")
        
        temp_file = Path(f"temp_scan_{time.time()}.csv")
        
        try:
            cmd = [
                "rtl_power",
                "-f", f"{int(self.fm_range[0])}:{int(self.fm_range[1])}:{int(self.bin_size)}",
                "-i", "1",
                "-e", str(duration),
                "-g", str(config.RTL_GAIN),
                "-p", str(config.RTL_PPM),
                str(temp_file)
            ]
            
            logger.debug(f"Running command: {' '.join(cmd)}")
            
            # Run rtl_power with progress tracking
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            start_time = time.time()
            while process.poll() is None:
                elapsed = time.time() - start_time
                progress = min(100, (elapsed / duration) * 100)
                if progress_callback:
                    progress_callback(progress, f"Scanning... {int(elapsed)}s / {duration}s")
                time.sleep(0.5)
            
            stdout, stderr = process.communicate()
            
            if process.returncode != 0:
                logger.error(f"rtl_power stderr: {stderr}")
                raise RuntimeError(f"rtl_power failed: {stderr}")
            
            if progress_callback:
                progress_callback(100, "Processing scan data...")
            
            # Parse results
            fingerprint = self._parse_rtl_power(temp_file)
            
            if not fingerprint:
                raise RuntimeError(
                    "No FM signals detected. Check:\n"
                    "- Antenna is connected\n"
                    "- You're not in a shielded environment\n"
                    "- RTL-SDR dongle is working (try rtl_test)"
                )
            
            logger.info(f"Detected {len(fingerprint)} frequency bins")
            return fingerprint
            
        except subprocess.TimeoutExpired:
            raise RuntimeError("Scan timed out. Check RTL-SDR connection.")
        except Exception as e:
            logger.error(f"Scan failed: {e}")
            raise
        finally:
            if temp_file.exists():
                temp_file.unlink()
    
    def _parse_rtl_power(self, csv_file: Path) -> Dict[float, float]:
        """Parse rtl_power CSV output and extract signal strengths."""
        fingerprint = {}
        
        try:
            with open(csv_file) as f:
                lines = f.readlines()
                
            if not lines:
                raise ValueError("Empty scan data")
            
            for line in lines:
                parts = line.strip().split(',')
                if len(parts) < 6:
                    continue
                
                freq_low = float(parts[2])
                freq_high = float(parts[3])
                freq_step = float(parts[4])
                
                powers = [float(p) for p in parts[6:]]
                
                # Map each frequency bin to its power
                freq = freq_low
                for power in powers:
                    if power > config.MIN_SIGNAL_STRENGTH:
                        # Average if we see the same frequency multiple times
                        freq_mhz = freq / 1e6
                        if freq_mhz in fingerprint:
                            fingerprint[freq_mhz] = (fingerprint[freq_mhz] + power) / 2
                        else:
                            fingerprint[freq_mhz] = power
                    freq += freq_step
            
            return fingerprint
            
        except Exception as e:
            raise ValueError(f"Failed to parse scan data: {e}")
    
    def get_strongest_stations(self, fingerprint: Dict[float, float], 
                               top_n: int = 10) -> list:
        """Get the N strongest stations from a fingerprint."""
        return sorted(fingerprint.items(), key=lambda x: x[1], reverse=True)[:top_n]
