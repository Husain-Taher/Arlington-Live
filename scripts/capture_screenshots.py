"""
Arlington Live - Automated UI Screenshot Capturer
Spawns headless Chromium (Chrome/Edge) with software WebGL SwiftShader emulation
to capture pixel-perfect screenshots of the live MapLibre GL engine and HUD views.
"""

import os
import sys
import subprocess
import time
from pathlib import Path

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "docs" / "screenshots"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

CANDIDATE_BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    "/usr/bin/google-chrome",
    "/usr/bin/chromium-browser",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
]

def find_browser():
    for path in CANDIDATE_BROWSERS:
        if os.path.exists(path):
            return path
    return None

TARGETS = [
    {
        "filename": "map_overview.png",
        "url": "http://localhost:3000/",
        "budget": 9000,
        "desc": "Photorealistic Satellite Orthophoto Basemap"
    },
    {
        "filename": "scenic_layout.png",
        "url": "http://localhost:3000/?layout=scenic",
        "budget": 9000,
        "desc": "Scenic Alpine Vector Layout"
    },
    {
        "filename": "3d_digital_twin.png",
        "url": "http://localhost:3000/?lat=32.7473&lng=-97.0931&zoom=16.2&pitch=55&view=landmark",
        "budget": 9000,
        "desc": "3D Digital Twin & AT&T Stadium Venue Card"
    },
    {
        "filename": "driver_cockpit.png",
        "url": "http://localhost:3000/?view=nav",
        "budget": 9000,
        "desc": "Driver Cockpit HUD & Signal Countdown"
    },
    {
        "filename": "health_inspector.png",
        "url": "http://localhost:3000/?view=health",
        "budget": 9000,
        "desc": "Live Data Health & Upstream Circuit Breakers"
    }
]

def capture_all():
    browser = find_browser()
    if not browser:
        print("ERROR: No supported Chromium browser found (Chrome or Edge).", file=sys.stderr)
        sys.exit(1)

    print(f"Using browser: {browser}")
    print(f"Output directory: {OUTPUT_DIR}\n")

    for target in TARGETS:
        out_path = OUTPUT_DIR / target["filename"]
        print(f"Capturing [{target['desc']}] -> {target['filename']}...")

        cmd = [
            browser,
            "--headless=new",
            "--hide-scrollbars",
            "--use-gl=angle",
            "--use-angle=swiftshader",
            f"--virtual-time-budget={target['budget']}",
            "--window-size=1920,1080",
            f"--screenshot={str(out_path)}",
            target["url"]
        ]

        try:
            subprocess.run(cmd, check=True, timeout=30)
            if out_path.exists():
                size_kb = out_path.stat().st_size / 1024
                print(f"  -> Saved {target['filename']} ({size_kb:.1f} KB)\n")
            else:
                print(f"  -> Warning: File {target['filename']} was not generated.\n")
        except Exception as e:
            print(f"  -> Error capturing {target['filename']}: {e}\n")

    print("All screenshot captures complete!")

if __name__ == "__main__":
    capture_all()
