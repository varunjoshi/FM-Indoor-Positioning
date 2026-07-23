# Installation Guide

Complete installation instructions for all platforms.

## Prerequisites

- **RTL-SDR USB Dongle** (~$25)
- **Python 3.8 or higher**
- **RTL-SDR command-line tools**

## Windows Installation

### Step 1: Install Python

1. Download Python from https://www.python.org/downloads/
2. Run installer and **check "Add Python to PATH"**
3. Verify installation:
   ```cmd
   python --version
   ```

### Step 2: Install RTL-SDR Tools

1. Download Zadig: https://zadig.akeo.ie/
2. Plug in RTL-SDR dongle
3. Run Zadig:
   - Options → List All Devices
   - Select "Bulk-In, Interface (Interface 0)"
   - Select "WinUSB" driver
   - Click "Replace Driver"

4. Download rtl-sdr tools:
   - Go to: https://ftp.osmocom.org/binaries/windows/rtl-sdr/
   - Download latest zip file
   - Extract to `C:\rtl-sdr\`

5. Add to PATH:
   - Open "Environment Variables"
   - Edit "Path" variable
   - Add `C:\rtl-sdr\`
   - Click OK

6. Test installation:
   ```cmd
   rtl_test -t
   ```

### Step 3: Install FM Locator

1. Download/clone this repository
2. Open Command Prompt in the project directory
3. Install Python dependencies:
   ```cmd
   pip install -r requirements.txt
   ```

### Step 4: Run Diagnostic

```cmd
python diagnostic.py
```

If all checks pass, you're ready!

---

## Linux Installation (Ubuntu/Debian)

### Step 1: Install Dependencies

```bash
# Update package list
sudo apt update

# Install RTL-SDR tools
sudo apt install rtl-sdr

# Install Python and pip (if not already installed)
sudo apt install python3 python3-pip

# Install build tools for Python packages
sudo apt install python3-dev build-essential
```

### Step 2: Configure USB Permissions

```bash
# Add udev rules for RTL-SDR
sudo bash -c 'cat > /etc/udev/rules.d/20-rtl-sdr.rules << EOF
SUBSYSTEM=="usb", ATTRS{idVendor}=="0bda", ATTRS{idProduct}=="2838", MODE="0666"
SUBSYSTEM=="usb", ATTRS{idVendor}=="0bda", ATTRS{idProduct}=="2832", MODE="0666"
EOF'

# Reload udev rules
sudo udevadm control --reload-rules
sudo udevadm trigger

# Add user to plugdev group
sudo usermod -a -G plugdev $USER

# Log out and log back in for changes to take effect
```

### Step 3: Test RTL-SDR

```bash
# Plug in RTL-SDR dongle
rtl_test -t
# Should detect your device
```

### Step 4: Install FM Locator

```bash
# Clone or download repository
cd fm-locator

# Install Python dependencies
pip3 install -r requirements.txt

# Run diagnostic
python3 diagnostic.py
```

---

## macOS Installation

### Step 1: Install Homebrew

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

### Step 2: Install RTL-SDR Tools

```bash
brew install rtl-sdr
```

### Step 3: Install Python (if needed)

```bash
brew install python3
```

### Step 4: Install FM Locator

```bash
# Navigate to project directory
cd fm-locator

# Install Python dependencies
pip3 install -r requirements.txt

# Run diagnostic
python3 diagnostic.py
```

---

## Raspberry Pi Installation

Perfect for permanent indoor positioning installations!

### Step 1: Update System

```bash
sudo apt update
sudo apt upgrade
```

### Step 2: Install Dependencies

```bash
# RTL-SDR tools
sudo apt install rtl-sdr

# Python dependencies
sudo apt install python3-pip python3-numpy python3-scipy python3-matplotlib

# Additional tools
sudo apt install git
```

### Step 3: Install FM Locator

```bash
git clone <repository-url>
cd fm-locator
pip3 install -r requirements.txt
```

### Step 4: Configure Auto-Start (Optional)

```bash
# Create systemd service
sudo nano /etc/systemd/system/fm-locator.service

# Add:
[Unit]
Description=FM Locator Web Service
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/fm-locator
ExecStart=/usr/bin/python3 /home/pi/fm-locator/web_server.py
Restart=always

[Install]
WantedBy=multi-user.target

# Enable and start
sudo systemctl enable fm-locator
sudo systemctl start fm-locator
```

---

## Docker Installation (Advanced)

### Dockerfile

```dockerfile
FROM python:3.9-slim

# Install RTL-SDR tools
RUN apt-get update && apt-get install -y \
    rtl-sdr \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy project files
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Expose web interface port
EXPOSE 5000

# Run diagnostic on start
CMD ["python", "diagnostic.py"]
```

### Build and Run

```bash
# Build image
docker build -t fm-locator .

# Run with USB device access
docker run --privileged -v /dev/bus/usb:/dev/bus/usb -p 5000:5000 fm-locator

# Or use docker-compose
docker-compose up
```

---

## Virtual Environment (Recommended)

Use a virtual environment to avoid conflicts:

### Windows
```cmd
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Linux/macOS
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

---

## Troubleshooting

### "No module named 'numpy'"
```bash
pip install -r requirements.txt
```

### "rtl_test not found"
- Windows: Check PATH includes rtl-sdr directory
- Linux: `sudo apt install rtl-sdr`
- macOS: `brew install rtl-sdr`

### "No RTL-SDR devices found"
- Check USB connection
- Windows: Install WinUSB driver with Zadig
- Linux: Check udev rules and user permissions
- Try different USB port

### "Permission denied" (Linux)
```bash
sudo usermod -a -G plugdev $USER
# Log out and back in
```

### Python version issues
```bash
# Use specific Python version
python3.9 -m pip install -r requirements.txt
```

### Matplotlib backend issues (headless systems)
Edit `visualizer.py`, ensure this line is present:
```python
matplotlib.use('Agg')  # Non-interactive backend
```

---

## Verification

After installation, run:

```bash
python diagnostic.py
```

Should show all green checkmarks (✓).

Then try:

```bash
# Test FM scanning
python fm_locator.py scan --duration 5

# Should show FM stations
```

---

## Next Steps

Once installed:

1. Read [QUICKSTART.md](QUICKSTART.md) for first-time setup
2. See [EXAMPLES.md](EXAMPLES.md) for usage examples
3. Check [README.md](README.md) for full documentation

---

## Getting Help

If you encounter issues:

1. Run `python diagnostic.py` for detailed diagnosis
2. Check logs in `fm_locator.log`
3. Test RTL-SDR with `rtl_test`
4. Verify Python packages with `pip list`

Common issues are usually:
- RTL-SDR drivers (Windows: use Zadig)
- USB permissions (Linux: udev rules)
- Python dependencies (pip install)
