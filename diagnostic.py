#!/usr/bin/env python3
"""
Diagnostic tool for FM Locator system.
Tests hardware, software dependencies, and system health.
"""

import sys
import subprocess
from pathlib import Path


def print_header(text):
    """Print a section header."""
    print(f"\n{'='*60}")
    print(f"  {text}")
    print('='*60)


def check_python_version():
    """Check Python version."""
    print_header("Python Version")
    version = sys.version_info
    print(f"Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 8:
        print("✓ Python version is compatible")
        return True
    else:
        print("✗ Python 3.8+ required")
        return False


def check_dependencies():
    """Check if required Python packages are installed."""
    print_header("Python Dependencies")
    
    required = {
        'numpy': 'numpy',
        'scipy': 'scipy',
        'matplotlib': 'matplotlib',
        'flask': 'flask',
        'flask_cors': 'flask-cors'
    }
    
    all_ok = True
    for import_name, package_name in required.items():
        try:
            __import__(import_name)
            print(f"✓ {package_name}")
        except ImportError:
            print(f"✗ {package_name} - MISSING")
            all_ok = False
    
    if not all_ok:
        print("\nInstall missing packages:")
        print("  pip install -r requirements.txt")
    
    return all_ok


def check_rtl_sdr():
    """Check if RTL-SDR tools are installed."""
    print_header("RTL-SDR Tools")
    
    tools = ['rtl_test', 'rtl_power', 'rtl_fm']
    all_ok = True
    
    for tool in tools:
        try:
            result = subprocess.run(
                [tool, '--help'],
                capture_output=True,
                timeout=2
            )
            if result.returncode in [0, 1]:  # Some tools return 1 for --help
                print(f"✓ {tool}")
            else:
                print(f"✗ {tool} - ERROR")
                all_ok = False
        except FileNotFoundError:
            print(f"✗ {tool} - NOT FOUND")
            all_ok = False
        except subprocess.TimeoutExpired:
            print(f"✓ {tool} (timeout but exists)")
    
    if not all_ok:
        print("\nInstall RTL-SDR tools:")
        print("  Windows: https://osmocom.org/projects/rtl-sdr/wiki/Rtl-sdr")
        print("  Linux: sudo apt install rtl-sdr")
        print("  macOS: brew install rtl-sdr")
    
    return all_ok


def check_rtl_device():
    """Check if RTL-SDR device is connected."""
    print_header("RTL-SDR Hardware")
    
    try:
        result = subprocess.run(
            ['rtl_test', '-t'],
            capture_output=True,
            text=True,
            timeout=3
        )
        
        if "Found" in result.stderr:
            # Extract device count
            for line in result.stderr.split('\n'):
                if "Found" in line:
                    print(f"✓ {line.strip()}")
                    return True
        
        if "No supported devices found" in result.stderr:
            print("✗ No RTL-SDR device detected")
            print("\nTroubleshooting:")
            print("  - Check USB connection")
            print("  - Install drivers (Windows: use Zadig)")
            print("  - Try different USB port")
            print("  - Check device with: rtl_test")
            return False
        
        print("? Device status unclear")
        print(result.stderr[:200])
        return False
        
    except FileNotFoundError:
        print("✗ rtl_test not found (install RTL-SDR tools)")
        return False
    except subprocess.TimeoutExpired:
        print("✓ Device detected (test timeout)")
        return True
    except Exception as e:
        print(f"✗ Error testing device: {e}")
        return False


def check_database():
    """Check database status."""
    print_header("Database")
    
    db_file = Path("radio_map.json")
    backup_dir = Path("backups")
    
    if db_file.exists():
        import json
        try:
            with open(db_file) as f:
                data = json.load(f)
            
            count = len(data)
            print(f"✓ Database found: {count} location(s)")
            
            if count < 5:
                print("⚠ Recommend recording 5+ locations for good accuracy")
            elif count < 10:
                print("✓ Good coverage")
            else:
                print("✓ Excellent coverage")
            
            # Check for backups
            if backup_dir.exists():
                backups = list(backup_dir.glob("radio_map_*.json"))
                print(f"✓ {len(backups)} backup(s) found")
            
            return True
            
        except json.JSONDecodeError:
            print("✗ Database corrupted")
            return False
    else:
        print("⚠ No database found (record locations first)")
        return False


def check_file_structure():
    """Check if all required files are present."""
    print_header("File Structure")
    
    required_files = [
        'fm_locator.py',
        'fm_scanner.py',
        'radio_map.py',
        'visualizer.py',
        'config.py',
        'web_server.py',
        'requirements.txt',
        'README.md'
    ]
    
    all_ok = True
    for filename in required_files:
        if Path(filename).exists():
            print(f"✓ {filename}")
        else:
            print(f"✗ {filename} - MISSING")
            all_ok = False
    
    return all_ok


def test_fm_scan():
    """Perform a quick FM scan test."""
    print_header("FM Scan Test")
    
    print("Performing 3-second test scan...")
    print("(Keep antenna connected)")
    
    try:
        from fm_scanner import FMScanner
        
        scanner = FMScanner()
        fingerprint = scanner.scan(duration=3)
        
        if fingerprint:
            print(f"✓ Scan successful: {len(fingerprint)} frequencies detected")
            
            # Show top 3 stations
            top = sorted(fingerprint.items(), key=lambda x: x[1], reverse=True)[:3]
            print("\nTop 3 signals:")
            for freq, strength in top:
                print(f"  {freq:.2f} MHz: {strength:+.1f} dB")
            
            return True
        else:
            print("✗ No signals detected")
            print("\nTroubleshooting:")
            print("  - Check antenna connection")
            print("  - Try near a window")
            print("  - Test outdoors first")
            return False
            
    except Exception as e:
        print(f"✗ Scan failed: {e}")
        return False


def print_system_info():
    """Print system information."""
    print_header("System Information")
    
    import platform
    
    print(f"OS: {platform.system()} {platform.release()}")
    print(f"Architecture: {platform.machine()}")
    print(f"Python: {platform.python_version()}")
    print(f"Platform: {platform.platform()}")


def print_recommendations(results):
    """Print recommendations based on test results."""
    print_header("Recommendations")
    
    if all(results.values()):
        print("✓ All checks passed!")
        print("\nYou're ready to use the system:")
        print("  python fm_locator.py scan")
        print("  python fm_locator.py record --location 'Location Name'")
        print("  python fm_locator.py locate")
        print("\nOr start the web interface:")
        print("  python web_server.py")
    else:
        print("⚠ Some issues detected. Fix them before proceeding:\n")
        
        if not results['python']:
            print("1. Upgrade Python to 3.8 or higher")
        
        if not results['dependencies']:
            print("2. Install Python dependencies:")
            print("   pip install -r requirements.txt")
        
        if not results['rtl_tools']:
            print("3. Install RTL-SDR tools (see above)")
        
        if not results['rtl_device']:
            print("4. Connect RTL-SDR device and install drivers")
        
        if not results['files']:
            print("5. Restore missing files from repository")
    
    print("\nFor help:")
    print("  - README.md: Full documentation")
    print("  - QUICKSTART.md: 5-minute setup guide")
    print("  - EXAMPLES.md: Usage examples")


def main():
    """Run all diagnostic tests."""
    print("\n" + "="*60)
    print("  FM LOCATOR - SYSTEM DIAGNOSTIC")
    print("="*60)
    print("\nThis will test your system setup and hardware.\n")
    
    results = {
        'system': True,
        'python': False,
        'dependencies': False,
        'rtl_tools': False,
        'rtl_device': False,
        'files': False,
        'database': False,
        'scan_test': False
    }
    
    # Run all checks
    print_system_info()
    results['python'] = check_python_version()
    results['dependencies'] = check_dependencies()
    results['files'] = check_file_structure()
    results['rtl_tools'] = check_rtl_sdr()
    results['rtl_device'] = check_rtl_device()
    results['database'] = check_database()
    
    # Only test scan if hardware is OK
    if results['rtl_tools'] and results['rtl_device']:
        results['scan_test'] = test_fm_scan()
    
    # Print recommendations
    print_recommendations(results)
    
    print("\n" + "="*60)
    print("  DIAGNOSTIC COMPLETE")
    print("="*60 + "\n")
    
    # Return 0 if all OK, 1 if issues
    return 0 if all(results.values()) else 1


if __name__ == '__main__':
    try:
        exit(main())
    except KeyboardInterrupt:
        print("\n\nDiagnostic cancelled by user.")
        exit(1)
    except Exception as e:
        print(f"\n\nDiagnostic failed: {e}")
        import traceback
        traceback.print_exc()
        exit(1)
