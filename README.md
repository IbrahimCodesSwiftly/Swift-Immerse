# Swift Immerse

Swift Immerse reads the colors on your primary display and uses them to control a Tuya-compatible smart bulb over your local network.

The project is under active development; setup and behavior may change.

## Features

- Captures and downsizes the primary display to 640 × 360 for color analysis.
- Two lighting modes: full screen average and Ambient Edge.
- Detects white and black screen content and adjusts the bulb to match.
- Smooths color changes using a configurable interpolation factor.
- Retries the connection for up to 5 minutes at startup, and recovers if it drops while running.
- Writes runtime logs to `logs/YYYY-MM-DD.log`.
- Prevents multiple copies of the app from running at the same time.

## Requirements

- Windows 10 or newer.
- Python 3.12 or newer.
- A Tuya-compatible smart bulb using protocol version 3.5.
- The bulb's Device ID, local IP address and Local Key.
- The PC and bulb on the same local network.

## Install

```powershell
git clone https://github.com/IbrahimCodesSwiftly/Swift-Immerse.git
cd Swift-Immerse
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Get your bulb credentials

TinyTuya's setup wizard can retrieve the Device ID and Local Key. It needs a Tuya developer account with a cloud project linked to your bulb:

```powershell
python -m tinytuya wizard
```

The files it creates contain private keys. Do not commit or share them.

## Configure

1. Copy `config/defaults.json` to `config/config.json`.
2. Under `tuya`, fill in `DEVICE_ID`, `IP` and `LOCAL_KEY`.
3. Adjust the other settings if needed.

| Setting | Purpose |
| --- | --- |
| `mode` | Lighting mode: `full_screen` or `ambient_edge`. |
| `tuya` | Device and connection settings. |
| `capture.fps` | Screen sampling rate in frames per second. |
| `hsv.h_threshold`, `s_threshold`, `v_threshold` | Minimum HSV changes that update the target color. |
| `smoothing.factor` | Above 0, up to 1. A value of 1 (the default) turns smoothing off; lower values are smoother. |

White detection thresholds are defined in `src/colors.py`.

`config/config.json` is ignored by Git, which keeps your Local Key private.

## Run

From the project folder:

```powershell
python -m src.main
```

Press **Ctrl+C** to stop.

## Troubleshooting

- **“Swift Immerse is already running.”** Close the other copy, then try again.
- **Connection errors:** Check the Device ID, IP address, Local Key and protocol version, and that the bulb and PC are on the same network.
- **Stopped working after re-pairing the bulb:** The Local Key has probably changed. Run the wizard again.
- **Need help diagnosing a run?** Share that day's log from `logs/`, after checking it for private details. Never share `config/config.json`.