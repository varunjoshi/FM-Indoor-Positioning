#!/usr/bin/env python3
"""Web interface for FM positioning system."""

import json
import logging
from pathlib import Path
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS

from fm_scanner import FMScanner
from radio_map import RadioMap
from visualizer import FingerprintVisualizer
import config


app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@app.route('/')
def index():
    """Main web interface."""
    return render_template('index.html')


@app.route('/api/scan', methods=['POST'])
def api_scan():
    """Scan FM band."""
    try:
        data = request.json or {}
        duration = data.get('duration', config.DEFAULT_SCAN_DURATION)
        
        scanner = FMScanner()
        fingerprint = scanner.scan(duration=duration)
        
        # Get top stations
        top_stations = sorted(fingerprint.items(), key=lambda x: x[1], reverse=True)[:20]
        
        return jsonify({
            'success': True,
            'fingerprint': fingerprint,
            'top_stations': [{'freq': f, 'strength': s} for f, s in top_stations],
            'total_frequencies': len(fingerprint)
        })
        
    except Exception as e:
        logger.error(f"Scan failed: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/record', methods=['POST'])
def api_record():
    """Record a new location fingerprint."""
    try:
        data = request.json
        location = data.get('location')
        duration = data.get('duration', config.DEFAULT_SCAN_DURATION)
        notes = data.get('notes', '')
        
        if not location:
            return jsonify({'success': False, 'error': 'Location required'}), 400
        
        scanner = FMScanner()
        radio_map = RadioMap()
        
        fingerprint = scanner.scan(duration=duration)
        
        metadata = {
            'notes': notes,
            'scan_duration': duration
        }
        
        radio_map.add_fingerprint(location, fingerprint, metadata)
        
        return jsonify({
            'success': True,
            'location': location,
            'frequencies': len(fingerprint),
            'total_locations': len(radio_map.fingerprints)
        })
        
    except Exception as e:
        logger.error(f"Record failed: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/locate', methods=['POST'])
def api_locate():
    """Locate current position."""
    try:
        data = request.json or {}
        duration = data.get('duration', config.DEFAULT_SCAN_DURATION)
        
        scanner = FMScanner()
        radio_map = RadioMap()
        
        current_fp = scanner.scan(duration=duration)
        matches = radio_map.locate(current_fp, top_n=5)
        
        return jsonify({
            'success': True,
            'matches': [
                {
                    'location': loc,
                    'confidence': float(score),
                    'metadata': meta
                }
                for loc, score, meta in matches
            ]
        })
        
    except Exception as e:
        logger.error(f"Locate failed: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/locations', methods=['GET'])
def api_locations():
    """Get all recorded locations."""
    try:
        radio_map = RadioMap()
        
        locations = []
        for i, record in enumerate(radio_map.fingerprints):
            locations.append({
                'index': i,
                'location': record['location'],
                'timestamp': record['timestamp'],
                'frequencies': len(record['fingerprint']),
                'metadata': record.get('metadata', {})
            })
        
        return jsonify({
            'success': True,
            'locations': locations,
            'total': len(locations)
        })
        
    except Exception as e:
        logger.error(f"List failed: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/locations/<int:index>', methods=['DELETE'])
def api_delete_location(index):
    """Delete a location."""
    try:
        radio_map = RadioMap()
        
        if radio_map.remove_fingerprint(index):
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'error': 'Invalid index'}), 400
        
    except Exception as e:
        logger.error(f"Delete failed: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/stats', methods=['GET'])
def api_stats():
    """Get database statistics."""
    try:
        radio_map = RadioMap()
        stats = radio_map.get_statistics()
        
        return jsonify({
            'success': True,
            'stats': stats
        })
        
    except Exception as e:
        logger.error(f"Stats failed: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/visualize', methods=['POST'])
def api_visualize():
    """Generate visualizations."""
    try:
        radio_map = RadioMap()
        vis = FingerprintVisualizer()
        
        if not radio_map.fingerprints:
            return jsonify({'success': False, 'error': 'No data to visualize'}), 400
        
        # Generate heatmap
        fingerprints_list = [(fp["location"], fp["fingerprint"]) 
                            for fp in radio_map.fingerprints]
        vis.plot_heatmap(fingerprints_list, "static/heatmap.png")
        
        # Generate location map
        vis.plot_location_map(radio_map.fingerprints, output_file="static/location_map.png")
        
        return jsonify({
            'success': True,
            'heatmap': '/static/heatmap.png',
            'location_map': '/static/location_map.png'
        })
        
    except Exception as e:
        logger.error(f"Visualize failed: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


def main():
    """Start web server."""
    # Create static directory
    Path('static').mkdir(exist_ok=True)
    Path('templates').mkdir(exist_ok=True)
    
    print(f"\nFM Locator Web Interface")
    print(f"Open: http://localhost:{config.WEB_PORT}")
    print(f"Press Ctrl+C to stop\n")
    
    app.run(
        host=config.WEB_HOST,
        port=config.WEB_PORT,
        debug=config.DEBUG_MODE
    )


if __name__ == '__main__':
    main()
