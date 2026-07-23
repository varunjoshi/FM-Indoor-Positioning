# Quick Start Guide

Get up and running in 5 minutes!

## Step 1: Hardware Setup (2 min)

1. Plug in your RTL-SDR dongle to a USB port
2. Attach the antenna
3. Test it works:
   ```bash
   rtl_test -t
   ```
   Should say "Found X device(s)" - press Ctrl+C to stop

## Step 2: Install Software (1 min)

```bash
pip install -r requirements.txt
```

## Step 3: Test FM Reception (1 min)

```bash
python fm_locator.py scan --duration 5
```

You should see a list of FM stations. If not, check:
- Antenna is connected
- You're not in a basement or shielded room
- Try moving near a window

## Step 4: Record Your First Locations (5 min)

Walk to different spots and record them:

```bash
# At your desk
python fm_locator.py record --location "My Desk"

# In the hallway
python fm_locator.py record --location "Hallway"

# In another room
python fm_locator.py record --location "Break Room"

# Near a window
python fm_locator.py record --location "Window Seat"

# In the corner
python fm_locator.py record --location "Corner Office"
```

**Tip:** Keep the antenna orientation the same for all recordings!

## Step 5: Test It Out!

Walk to one of your recorded locations and run:

```bash
python fm_locator.py locate
```

It should tell you where you are!

## Step 6: Try the Web Interface

```bash
python web_server.py
```

Open http://localhost:5000 in your browser for a nicer interface.

## Tips for Best Results

### ✅ DO:
- Record 5-10 different locations
- Keep antenna vertical and still during scans
- Use 10-second scan durations
- Record locations with clear names
- Re-record if you move your antenna

### ❌ DON'T:
- Move during scanning
- Change antenna orientation between scans
- Record locations too close together (< 2 meters)
- Expect GPS-level accuracy
- Use in wide open outdoor areas

## What's a Good Accuracy?

- **5-10 locations recorded**: Expect 5-10m accuracy
- **10-20 locations recorded**: Expect 3-5m accuracy
- **20+ locations recorded**: Expect 2-3m accuracy

## Troubleshooting

**Problem:** "No signals detected"
**Solution:** Go near a window or outside, antenna might be disconnected

**Problem:** "Low confidence matches"
**Solution:** Record more locations and increase scan duration to 15s

**Problem:** "Wrong location detected"
**Solution:** Check antenna orientation is consistent, add more training points

## Next Steps

Once you're comfortable:
- Run `python fm_locator.py calibrate` to test accuracy
- Generate visualizations with `python fm_locator.py visualize`
- Export data with `python fm_locator.py export`
- Check `README.md` for advanced features

## Need Help?

1. Check logs in `fm_locator.log`
2. Run `python fm_locator.py stats` to see database info
3. Test hardware with `rtl_test`
4. Verify Python packages: `pip list | grep -E "numpy|scipy|matplotlib|flask"`

Happy positioning! 📍
