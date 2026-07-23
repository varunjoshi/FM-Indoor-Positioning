#!/usr/bin/env python3
"""
FM-based indoor positioning system.
Uses FM radio signal fingerprints to determine location without GPS.
"""

import argparse
import logging
import sys
from pathlib import Path

from fm_scanner import FMScanner
from radio_map import RadioMap
from visualizer import FingerprintVisualizer
import config


# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('fm_locator.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


def cmd_scan(args):
    """Scan and display FM stations."""
    try:
        scanner = FMScanner()
        
        def progress(percent, message):
            print(f"\r{message} [{int(percent)}%]", end='', flush=True)
        
        fingerprint = scanner.scan(duration=args.duration, progress_callback=progress)
        print()  # New line after progress
        
        print("\n" + "="*60)
        print(f"{'FREQUENCY':<12} {'STRENGTH':<12} {'BAR'}")
        print("="*60)
        
        sorted_signals = sorted(fingerprint.items(), key=lambda x: x[1], reverse=True)
        
        for freq, power in sorted_signals[:args.top]:
            bar_length = int((power + 80) / 2)
            bar = '█' * max(0, bar_length)
            print(f"{freq:6.2f} MHz   {power:+6.1f} dB   {bar}")
        
        print("="*60)
        print(f"Total frequencies: {len(fingerprint)}")
        
        # Save visualization if requested
        if args.visualize:
            vis = FingerprintVisualizer()
            output = f"scan_{args.output}" if args.output else "scan.png"
            vis.plot_fingerprint(fingerprint, "Current FM Scan", output)
            print(f"Visualization saved to: {output}")
        
        return 0
        
    except Exception as e:
        logger.error(f"Scan failed: {e}")
        print(f"Error: {e}")
        return 1


def cmd_record(args):
    """Record a fingerprint at known location."""
    try:
        scanner = FMScanner()
        radio_map = RadioMap()
        
        print(f"\nRecording fingerprint for: {args.location}")
        print("Keep antenna still during scan...\n")
        
        def progress(percent, message):
            print(f"\r{message} [{int(percent)}%]", end='', flush=True)
        
        fingerprint = scanner.scan(duration=args.duration, progress_callback=progress)
        print()  # New line
        
        # Add metadata
        metadata = {
            "notes": args.notes if args.notes else "",
            "scan_duration": args.duration
        }
        
        radio_map.add_fingerprint(args.location, fingerprint, metadata)
        
        print(f"\n✓ Saved fingerprint for: {args.location}")
        print(f"  Frequencies detected: {len(fingerprint)}")
        print(f"  Total locations in database: {len(radio_map.fingerprints)}")
        
        # Save visualization if requested
        if args.visualize:
            vis = FingerprintVisualizer()
            output = f"record_{args.output}" if args.output else f"fingerprint_{len(radio_map.fingerprints)}.png"
            vis.plot_fingerprint(fingerprint, f"Fingerprint: {args.location}", output)
            print(f"  Visualization saved to: {output}")
        
        return 0
        
    except Exception as e:
        logger.error(f"Record failed: {e}")
        print(f"Error: {e}")
        return 1


def cmd_locate(args):
    """Determine current location."""
    try:
        scanner = FMScanner()
        radio_map = RadioMap()
        
        print("\nScanning current location...")
        
        def progress(percent, message):
            print(f"\r{message} [{int(percent)}%]", end='', flush=True)
        
        current_fp = scanner.scan(duration=args.duration, progress_callback=progress)
        print()  # New line
        
        print("\nComparing to known locations...")
        matches = radio_map.locate(current_fp, top_n=args.top)
        
        print("\n" + "="*60)
        print("LOCATION RESULTS")
        print("="*60)
        
        for i, (location, score, metadata) in enumerate(matches, 1):
            confidence = "High" if score > 0.7 else "Medium" if score > 0.5 else "Low"
            stars = '★' * int(score * 5)
            
            print(f"\n{i}. {location}")
            print(f"   Confidence: {score:.1%} ({confidence}) {stars}")
            if metadata.get("notes"):
                print(f"   Notes: {metadata['notes']}")
        
        print("\n" + "="*60)
        
        best_location, best_score, _ = matches[0]
        
        if best_score < config.MIN_CONFIDENCE_THRESHOLD:
            print("\n⚠ Warning: Low confidence match")
            print("  Suggestions:")
            print("  - Record more training locations")
            print("  - Increase scan duration (--duration)")
            print("  - Ensure antenna orientation is consistent")
            print("  - Check for FM signal interference")
        else:
            print(f"\n✓ Most likely at: {best_location}")
        
        # Save visualization if requested
        if args.visualize:
            vis = FingerprintVisualizer()
            
            # Compare with best match
            best_fp = next(fp["fingerprint"] for fp in radio_map.fingerprints 
                          if fp["location"] == best_location)
            output = f"locate_{args.output}" if args.output else "location_comparison.png"
            vis.plot_comparison(current_fp, best_fp, "Current Location", best_location, output)
            print(f"  Visualization saved to: {output}")
        
        return 0
        
    except Exception as e:
        logger.error(f"Locate failed: {e}")
        print(f"Error: {e}")
        return 1


def cmd_list(args):
    """List all recorded locations."""
    try:
        radio_map = RadioMap()
        
        if not radio_map.fingerprints:
            print("No locations recorded yet.")
            print("Use 'fm_locator.py record --location \"Location Name\"' to add locations.")
            return 0
        
        print(f"\n{'='*70}")
        print(f"RECORDED LOCATIONS ({len(radio_map.fingerprints)})")
        print("="*70)
        
        for i, record in enumerate(radio_map.fingerprints, 1):
            from datetime import datetime
            timestamp = datetime.fromtimestamp(record["timestamp"]).strftime("%Y-%m-%d %H:%M")
            freqs = len(record["fingerprint"])
            notes = record.get("metadata", {}).get("notes", "")
            
            print(f"\n{i}. {record['location']}")
            print(f"   Recorded: {timestamp}")
            print(f"   Frequencies: {freqs}")
            if notes:
                print(f"   Notes: {notes}")
        
        print("\n" + "="*70)
        
        # Show statistics
        stats = radio_map.get_statistics()
        print(f"\nDatabase Statistics:")
        print(f"  Average frequencies per location: {stats['avg_frequencies_per_location']:.1f}")
        print(f"  Range: {stats['min_frequencies']} - {stats['max_frequencies']} frequencies")
        
        return 0
        
    except Exception as e:
        logger.error(f"List failed: {e}")
        print(f"Error: {e}")
        return 1


def main():
    parser = argparse.ArgumentParser(
        description="FM-based indoor positioning system",
        epilog="Example: python fm_locator.py record --location 'Office Desk'"
    )
    subparsers = parser.add_subparsers(dest='command', required=True)
    
    # Scan command
    scan_parser = subparsers.add_parser('scan', help='Scan FM band and show stations')
    scan_parser.add_argument('--duration', type=int, default=5,
                            help='Scan duration in seconds (default: 5)')
    scan_parser.add_argument('--top', type=int, default=20,
                            help='Number of top stations to show (default: 20)')
    scan_parser.add_argument('--visualize', action='store_true',
                            help='Save visualization plot')
    scan_parser.add_argument('--output', type=str,
                            help='Output filename for visualization')
    scan_parser.set_defaults(func=cmd_scan)
    
    # Record command
    record_parser = subparsers.add_parser('record', help='Record location fingerprint')
    record_parser.add_argument('--location', required=True,
                              help='Location name (e.g., "Room 101, North Corner")')
    record_parser.add_argument('--duration', type=int, default=10,
                              help='Scan duration in seconds (default: 10)')
    record_parser.add_argument('--notes', type=str,
                              help='Optional notes about this location')
    record_parser.add_argument('--visualize', action='store_true',
                              help='Save fingerprint visualization')
    record_parser.add_argument('--output', type=str,
                              help='Output filename for visualization')
    record_parser.set_defaults(func=cmd_record)
    
    # Locate command
    locate_parser = subparsers.add_parser('locate', help='Find current location')
    locate_parser.add_argument('--duration', type=int, default=10,
                               help='Scan duration in seconds (default: 10)')
    locate_parser.add_argument('--top', type=int, default=3,
                              help='Number of top matches to show (default: 3)')
    locate_parser.add_argument('--visualize', action='store_true',
                              help='Save comparison visualization')
    locate_parser.add_argument('--output', type=str,
                              help='Output filename for visualization')
    locate_parser.set_defaults(func=cmd_locate)
    
    # List command
    list_parser = subparsers.add_parser('list', help='List recorded locations')
    list_parser.set_defaults(func=cmd_list)
    
    # Visualize command
    viz_parser = subparsers.add_parser('visualize', help='Generate heatmap and location map')
    viz_parser.set_defaults(func=cmd_visualize)
    
    # Export command
    export_parser = subparsers.add_parser('export', help='Export database to CSV')
    export_parser.add_argument('--output', type=str,
                              help='Output CSV filename')
    export_parser.set_defaults(func=cmd_export)
    
    # Remove command
    remove_parser = subparsers.add_parser('remove', help='Remove a location')
    remove_parser.add_argument('--index', type=int, required=True,
                              help='Location index to remove (from list command)')
    remove_parser.set_defaults(func=cmd_remove)
    
    # Calibrate command
    cal_parser = subparsers.add_parser('calibrate', help='Test positioning accuracy')
    cal_parser.set_defaults(func=cmd_calibrate)
    
    # Stats command
    stats_parser = subparsers.add_parser('stats', help='Show database statistics')
    stats_parser.set_defaults(func=cmd_stats)
    
    args = parser.parse_args()
    
    try:
        return args.func(args)
    except Exception as e:
        logger.critical(f"Unhandled error: {e}", exc_info=True)
        print(f"Fatal Error: {e}")
        return 1


def cmd_visualize(args):
    """Generate visualizations from database."""
    try:
        radio_map = RadioMap()
        
        if not radio_map.fingerprints:
            print("No locations in database to visualize.")
            return 1
        
        vis = FingerprintVisualizer()
        
        print(f"\nGenerating visualizations for {len(radio_map.fingerprints)} locations...")
        
        # Convert string keys to floats for visualization
        fingerprints_list = [
            (fp["location"], {float(k): v for k, v in fp["fingerprint"].items()})
            for fp in radio_map.fingerprints
        ]
        vis.plot_heatmap(fingerprints_list, "heatmap.png")
        print("✓ Saved heatmap.png")
        
        vis.plot_location_map(radio_map.fingerprints, output_file="location_map.png")
        print("✓ Saved location_map.png")
        
        print("\nVisualization complete!")
        return 0
        
    except Exception as e:
        logger.error(f"Visualize failed: {e}")
        print(f"Error: {e}")
        return 1


def cmd_export(args):
    """Export database to CSV."""
    try:
        radio_map = RadioMap()
        
        if not radio_map.fingerprints:
            print("No data to export.")
            return 1
        
        output_file = args.output if args.output else "radio_map_export.csv"
        radio_map.export_csv(output_file)
        print(f"✓ Exported {len(radio_map.fingerprints)} locations to {output_file}")
        return 0
        
    except Exception as e:
        logger.error(f"Export failed: {e}")
        print(f"Error: {e}")
        return 1


def cmd_remove(args):
    """Remove a location from database."""
    try:
        radio_map = RadioMap()
        
        if not radio_map.fingerprints:
            print("Database is empty.")
            return 1
        
        print("\nRecorded Locations:")
        for i, record in enumerate(radio_map.fingerprints, 1):
            print(f"{i}. {record['location']}")
        
        index = args.index - 1
        
        if radio_map.remove_fingerprint(index):
            print(f"✓ Removed location from database")
            return 0
        else:
            print(f"Error: Invalid index {args.index}")
            return 1
        
    except Exception as e:
        logger.error(f"Remove failed: {e}")
        print(f"Error: {e}")
        return 1


def cmd_calibrate(args):
    """Run calibration wizard to test positioning accuracy."""
    try:
        scanner = FMScanner()
        radio_map = RadioMap()
        
        if len(radio_map.fingerprints) < 2:
            print("Need at least 2 recorded locations for calibration.")
            return 1
        
        print("\n" + "="*60)
        print("CALIBRATION WIZARD")
        print("="*60)
        print("\nThis will test accuracy by scanning at known locations")
        print("and comparing predicted vs actual positions.\n")
        
        results = []
        
        for i, record in enumerate(radio_map.fingerprints, 1):
            location = record["location"]
            
            input(f"\n[{i}/{len(radio_map.fingerprints)}] Go to: {location}\nPress Enter when ready...")
            
            print("Scanning...")
            fp = scanner.scan(duration=5)
            
            matches = radio_map.locate(fp, top_n=3)
            predicted, score, _ = matches[0]
            
            correct = predicted == location
            results.append({
                "actual": location,
                "predicted": predicted,
                "score": score,
                "correct": correct
            })
            
            status = "✓ CORRECT" if correct else "✗ WRONG"
            print(f"{status} - Predicted: {predicted} (confidence: {score:.1%})")
        
        print("\n" + "="*60)
        print("CALIBRATION RESULTS")
        print("="*60)
        
        accuracy = sum(r["correct"] for r in results) / len(results)
        avg_confidence = sum(r["score"] for r in results) / len(results)
        
        print(f"\nAccuracy: {accuracy:.1%} ({sum(r['correct'] for r in results)}/{len(results)} correct)")
        print(f"Average Confidence: {avg_confidence:.1%}")
        
        print("\nDetailed Results:")
        for r in results:
            status = "✓" if r["correct"] else "✗"
            print(f"  {status} {r['actual']:<30} → {r['predicted']:<30} ({r['score']:.1%})")
        
        if accuracy < 0.5:
            print("\n⚠ Low accuracy. Recommendations:")
            print("  - Add more training locations")
            print("  - Ensure consistent antenna orientation")
            print("  - Check for FM signal interference")
            print("  - Increase scan duration")
        
        return 0
        
    except Exception as e:
        logger.error(f"Calibrate failed: {e}")
        print(f"Error: {e}")
        return 1


def cmd_stats(args):
    """Show detailed database statistics."""
    try:
        radio_map = RadioMap()
        
        if not radio_map.fingerprints:
            print("Database is empty.")
            return 1
        
        stats = radio_map.get_statistics()
        
        print("\n" + "="*60)
        print("DATABASE STATISTICS")
        print("="*60)
        
        print(f"\nLocations: {stats['total_locations']}")
        print(f"Total Frequencies: {stats['total_frequencies']}")
        print(f"Avg Frequencies/Location: {stats['avg_frequencies_per_location']:.1f}")
        print(f"Range: {stats['min_frequencies']} - {stats['max_frequencies']}")
        print(f"\nOldest: {stats['oldest_record']}")
        print(f"Newest: {stats['newest_record']}")
        
        # Get frequency range
        all_freqs = []
        for fp in radio_map.fingerprints:
            # Convert string keys to floats
            all_freqs.extend([float(f) for f in fp["fingerprint"].keys()])
        
        if all_freqs:
            print(f"\nFrequency Range: {min(all_freqs):.1f} - {max(all_freqs):.1f} MHz")
            print(f"Unique Frequencies: {len(set(all_freqs))}")
        
        return 0
        
    except Exception as e:
        logger.error(f"Stats failed: {e}")
        print(f"Error: {e}")
        return 1


if __name__ == "__main__":
    exit(main())
