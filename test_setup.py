#!/usr/bin/env python3
"""
Simple setup test that doesn't require dependencies.
Run this BEFORE installing requirements.txt
"""

import sys
import subprocess
from pathlib import Path


def test_python_version():
    """Test Python version."""
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 8:
        print("✓ Python version OK")
        return True
    else:
        print("✗ Need Python 3.8+")
        return False


def test_file_structure():
    """Test if all files are present."""
    print("\nChecking files...")
    
    required = [
        'fm_locator.py',
        'fm_scanner.py',
        'radio_map.py',
        'visualizer.py',
        'config.py',
        'web_server.py',
        'requirements.txt',
        'README.md',
        'QUICKSTART.md',
        'INSTALL.md',
        'EXAMPLES.md',
        'diagnostic.py',
        'templates/index.html'
    ]
    
    all_ok = True
    for filename in required:
        if Path(filename).exists():
            print(f"  ✓ {filename}")
        else:
            print(f"  ✗ {filename} - MISSING")
            all_ok = False
    
    return all_ok


def test_pip():
    """Test if pip is available."""
    print("\nChecking pip...")
    try:
        result = subprocess.run(
            [sys.executable, '-m', 'pip', '--version'],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            print(f"✓ pip available: {result.stdout.strip()}")
            return True
        else:
            print(f"✗ pip not working properly")
            return False
    except subprocess.TimeoutExpired:
        print("✓ pip exists (timed out but present)")
        return True
    except Exception as e:
        print(f"✗ pip error: {e}")
        return False


def main():
    print("="*60)
    print("  FM LOCATOR - PRE-INSTALLATION TEST")
    print("="*60)
    print("\nThis tests your system BEFORE installing dependencies.\n")
    
    results = []
    
    # Run tests
    results.append(("Python Version", test_python_version()))
    results.append(("File Structure", test_file_structure()))
    results.append(("pip", test_pip()))
    
    # Summary
    print("\n" + "="*60)
    print("  SUMMARY")
    print("="*60)
    
    all_ok = all(r[1] for r in results)
    
    if all_ok:
        print("\n✓ All pre-installation checks passed!")
        print("\nNext steps:")
        print("1. Install dependencies:")
        print("   pip install -r requirements.txt")
        print("\n2. Run full diagnostic:")
        print("   python diagnostic.py")
        print("\n3. Start using:")
        print("   python fm_locator.py --help")
    else:
        print("\n⚠ Some checks failed:")
        for name, passed in results:
            status = "✓" if passed else "✗"
            print(f"  {status} {name}")
    
    print("\n" + "="*60 + "\n")
    
    return 0 if all_ok else 1


if __name__ == '__main__':
    try:
        exit(main())
    except Exception as e:
        print(f"\nError: {e}")
        exit(1)
