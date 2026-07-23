#!/usr/bin/env python3
"""
Create demo database for testing FM Locator without RTL-SDR hardware.
This generates realistic-looking FM signal fingerprints.
"""

import json
import time
import random
import numpy as np


def generate_realistic_fingerprint(base_freq=95.0, num_stations=15, variance=0.3):
    """
    Generate a realistic FM fingerprint with some stations.
    
    Each location will have slightly different signal strengths
    but similar frequencies visible.
    """
    fingerprint = {}
    
    # Common FM stations in a typical area (88-108 MHz)
    fm_stations = [88.5, 90.3, 92.1, 94.5, 96.3, 98.1, 100.5, 102.7, 104.3, 106.1, 107.5]
    
    # Pick random subset of stations (some fade in different locations)
    visible_stations = random.sample(fm_stations, random.randint(8, len(fm_stations)))
    
    for freq in visible_stations:
        # Signal strength varies by location (-40 to -80 dB typical)
        base_strength = random.uniform(-50, -70)
        # Add location-specific variation
        strength = base_strength + random.gauss(0, variance * 10)
        fingerprint[freq] = round(strength, 1)
    
    return fingerprint


def create_demo_database():
    """Create a demo database with 8 locations."""
    
    print("Creating demo FM positioning database...\n")
    
    locations = [
        {
            "name": "Office Desk - North Window",
            "base_strength_offset": 5,  # Stronger signals near window
            "notes": "Near window, good reception"
        },
        {
            "name": "Conference Room A - Center",
            "base_strength_offset": -5,
            "notes": "Interior room, weaker signals"
        },
        {
            "name": "Hallway - East Wing",
            "base_strength_offset": 0,
            "notes": "Medium reception"
        },
        {
            "name": "Break Room - South Side",
            "base_strength_offset": 3,
            "notes": "Good reception, corner location"
        },
        {
            "name": "Server Room - Basement",
            "base_strength_offset": -10,
            "notes": "Poor reception, underground"
        },
        {
            "name": "Lobby - Main Entrance",
            "base_strength_offset": 7,
            "notes": "Excellent reception, glass walls"
        },
        {
            "name": "Storage Room - West Wing",
            "base_strength_offset": -3,
            "notes": "Fair reception"
        },
        {
            "name": "Rooftop Access - 3rd Floor",
            "base_strength_offset": 10,
            "notes": "Best reception, outdoor access"
        }
    ]
    
    database = []
    
    for i, loc in enumerate(locations):
        # Generate fingerprint with location-specific characteristics
        fingerprint = generate_realistic_fingerprint(
            variance=0.3 + (loc["base_strength_offset"] / 50)
        )
        
        # Adjust signal strengths based on location
        adjusted_fp = {
            freq: strength + loc["base_strength_offset"]
            for freq, strength in fingerprint.items()
        }
        
        record = {
            "location": loc["name"],
            "timestamp": time.time() - (len(locations) - i) * 3600,  # Stagger times
            "fingerprint": adjusted_fp,
            "metadata": {
                "notes": loc["notes"],
                "scan_duration": 10,
                "demo_data": True
            }
        }
        
        database.append(record)
        print(f"✓ Created: {loc['name']}")
        print(f"  Stations detected: {len(adjusted_fp)}")
        print(f"  Notes: {loc['notes']}\n")
    
    # Save to file
    with open("radio_map.json", "w") as f:
        json.dump(database, f, indent=2)
    
    print("="*60)
    print(f"✓ Demo database created: radio_map.json")
    print(f"  Total locations: {len(database)}")
    print(f"  Total fingerprints: {sum(len(loc['fingerprint']) for loc in database)}")
    print("="*60)
    print("\nYou can now test the system without hardware:")
    print("  1. List locations: python fm_locator.py list")
    print("  2. View stats: python fm_locator.py stats")
    print("  3. Generate visualizations: python fm_locator.py visualize")
    print("  4. Start web UI: python web_server.py")
    print("\nNote: You won't be able to scan or locate without RTL-SDR hardware,")
    print("but you can explore all the database and visualization features!")


if __name__ == "__main__":
    try:
        create_demo_database()
    except Exception as e:
        print(f"Error: {e}")
        exit(1)
