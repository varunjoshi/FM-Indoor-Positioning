"""Configuration settings for FM positioning system."""

# FM Band Configuration
FM_RANGE_START = 88e6  # 88 MHz
FM_RANGE_END = 108e6   # 108 MHz
BIN_SIZE = 100e3       # 100 kHz bins

# Scanning Parameters
DEFAULT_SCAN_DURATION = 10  # seconds
MIN_SCAN_DURATION = 3
MAX_SCAN_DURATION = 60

# Signal Processing
MIN_SIGNAL_STRENGTH = -100  # dB - filter noise floor
MIN_OVERLAP_FREQUENCIES = 3  # Minimum common frequencies for matching
MIN_CONFIDENCE_THRESHOLD = 0.3  # Minimum correlation for location match

# Database
DATABASE_FILE = "radio_map.json"
BACKUP_DIR = "backups"

# Visualization
HEATMAP_RESOLUTION = 50  # pixels per meter
SIGNAL_BAR_SCALE = 2    # Scaling factor for signal strength bars

# RTL-SDR Settings
RTL_GAIN = "auto"       # Can be "auto" or specific gain value
RTL_PPM = 0             # Frequency correction in PPM

# Web Interface
WEB_HOST = "0.0.0.0"
WEB_PORT = 5000
DEBUG_MODE = False
