# Usage Examples

Real-world examples of using the FM Indoor Positioning System.

## Example 1: Office Building

### Scenario
Map a 3-floor office building to help locate conference rooms.

### Setup
```bash
# Floor 1
python fm_locator.py record --location "Floor 1 - Lobby" --notes "Main entrance"
python fm_locator.py record --location "Floor 1 - Conference A" --notes "South wing"
python fm_locator.py record --location "Floor 1 - Conference B" --notes "North wing"

# Floor 2
python fm_locator.py record --location "Floor 2 - Open Office" --notes "East side"
python fm_locator.py record --location "Floor 2 - Meeting Room" --notes "West side"

# Floor 3
python fm_locator.py record --location "Floor 3 - Executive Suite" --notes "Corner office"
```

### Usage
```bash
# When someone asks "Where am I?"
python fm_locator.py locate --top 3

# Shows:
# 1. Floor 2 - Open Office (85% confidence)
# 2. Floor 2 - Meeting Room (65% confidence)
# 3. Floor 1 - Conference B (45% confidence)
```

## Example 2: Underground Parking Garage

### Scenario
GPS doesn't work underground. Use FM signals to find your parking spot.

### Setup
```bash
# Record different sections
python fm_locator.py record --location "Level B1 - Section A" --notes "Near elevator"
python fm_locator.py record --location "Level B1 - Section B"
python fm_locator.py record --location "Level B2 - Section A" --notes "Deep underground"
python fm_locator.py record --location "Level B2 - Section B"
```

### Usage
```bash
# Finding your car
python fm_locator.py locate

# You're at: Level B1 - Section A (Near elevator)
```

## Example 3: Home Automation

### Scenario
Trigger different smart home scenes based on which room you're in.

### Setup
```bash
# Record rooms
python fm_locator.py record --location "Living Room"
python fm_locator.py record --location "Bedroom"
python fm_locator.py record --location "Kitchen"
python fm_locator.py record --location "Home Office"
```

### Integration Script
```python
import subprocess
import json

def get_location():
    result = subprocess.run(
        ['python', 'fm_locator.py', 'locate'],
        capture_output=True,
        text=True
    )
    # Parse result and trigger scene
    if "Living Room" in result.stdout:
        trigger_scene("movie_mode")
    elif "Home Office" in result.stdout:
        trigger_scene("focus_mode")
```

## Example 4: Indoor Navigation

### Scenario
Create a simple indoor navigation system.

### Setup - Dense Coverage
```bash
# Record many points
for i in {1..20}; do
    echo "Go to waypoint $i"
    read -p "Press enter when ready..."
    python fm_locator.py record --location "Waypoint $i"
done
```

### Generate Map
```bash
python fm_locator.py visualize
# Creates location_map.png showing relative positions
```

## Example 5: Museum/Warehouse Asset Tracking

### Scenario
Track which section of a large space you're in.

### Setup
```bash
# Grid-based recording
python fm_locator.py record --location "Zone A1 - Northwest"
python fm_locator.py record --location "Zone A2 - Northeast"
python fm_locator.py record --location "Zone B1 - Southwest"
python fm_locator.py record --location "Zone B2 - Southeast"
python fm_locator.py record --location "Zone C1 - Center"
```

### Inventory Check
```bash
# As you walk around
python fm_locator.py locate
# Logs your current zone for inventory tracking
```

## Example 6: Accuracy Testing

### Test Different Scan Durations
```bash
# Quick scan (5s)
python fm_locator.py locate --duration 5

# Normal scan (10s)
python fm_locator.py locate --duration 10

# Thorough scan (20s)
python fm_locator.py locate --duration 20

# Longer = more accurate but slower
```

### Test Positioning Accuracy
```bash
# Full calibration test
python fm_locator.py calibrate

# Shows accuracy percentage at each location
# Example output:
# Accuracy: 85% (17/20 correct)
# Average Confidence: 72%
```

## Example 7: Export and Analysis

### Export Data for Analysis
```bash
# Export to CSV
python fm_locator.py export --output my_building.csv

# Analyze in Excel/Python:
# - Signal strength patterns
# - Best frequencies for positioning
# - Temporal variations
```

### Python Analysis
```python
import pandas as pd
import matplotlib.pyplot as plt

# Load exported data
df = pd.read_csv('my_building.csv')

# Find best discriminating frequencies
freq_variance = df.groupby('Frequency_MHz')['Signal_Strength_dB'].var()
best_freqs = freq_variance.nlargest(10)

print("Top 10 frequencies for positioning:")
print(best_freqs)
```

## Example 8: Multi-Building Campus

### Setup
```bash
# Building A
python fm_locator.py record --location "Building A - Entrance"
python fm_locator.py record --location "Building A - Cafeteria"

# Building B
python fm_locator.py record --location "Building B - Entrance"
python fm_locator.py record --location "Building B - Lab"

# Outdoor areas
python fm_locator.py record --location "Courtyard"
python fm_locator.py record --location "Parking Lot"
```

### Navigate Campus
```bash
python fm_locator.py locate
# Even works transitioning between buildings!
```

## Tips from Real Usage

### Recording Tips
1. **Antenna Orientation**: Keep it consistent (vertical works best)
2. **Timing**: Record during same time of day (FM stations vary)
3. **Duration**: Use 10-15 seconds for stable readings
4. **Spacing**: 3-5 meters minimum between recording points
5. **Notes**: Add descriptive notes to help later

### Accuracy Tips
1. **More Data**: 15-20 locations >>> 5 locations
2. **Re-calibrate**: Monthly if FM stations change
3. **Avoid Movement**: Stay still during scanning
4. **Test First**: Use `calibrate` command to verify accuracy
5. **Check Coverage**: Run `visualize` to see if you have good spatial coverage

### Performance Tips
1. **Shorter Scans**: 5s scans for quick checks
2. **Longer Scans**: 15-20s scans for high-accuracy needs
3. **Batch Recording**: Record all locations in one session
4. **Web Interface**: Use for faster interaction

## Common Patterns

### Pattern 1: Room-Level Positioning
```bash
# One fingerprint per room
# Expected accuracy: Within correct room 80%+ of time
```

### Pattern 2: Zone-Level Positioning
```bash
# One fingerprint per 10m x 10m zone
# Expected accuracy: Within correct zone 70%+ of time
```

### Pattern 3: Waypoint Navigation
```bash
# Dense coverage (every 3-5 meters)
# Expected accuracy: 2-5 meters
```

## Debugging Examples

### Problem: Low Accuracy
```bash
# Check database coverage
python fm_locator.py stats

# Visualize spatial distribution
python fm_locator.py visualize

# Run calibration test
python fm_locator.py calibrate

# Solution: Add more training points in problem areas
```

### Problem: No Matches Found
```bash
# Check scan quality
python fm_locator.py scan --duration 15 --visualize

# Compare to database
python fm_locator.py list

# Solution: Re-record if antenna orientation changed
```

### Problem: Inconsistent Results
```bash
# Test multiple times at same location
for i in {1..5}; do
    python fm_locator.py locate
    sleep 5
done

# Solution: Increase scan duration or re-record with longer scans
```
