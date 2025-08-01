#!/usr/bin/env python3
import os
import sys
import time
import serial
from Xlib import X, display
from Xlib.ext import record
from Xlib.protocol import rq
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import cartopy.crs as ccrs
import cartopy.feature as cfeature

# IBP beacon locations with coordinates (same as ibp_map.py)
BEACONS = [
    ("4U1UN", "New York, USA", 40.7128, -74.0060),
    ("VE8AT", "Inuvik NT, Canada", 68.3607, -133.7230),
    ("W6WX", "San Francisco, USA", 37.7749, -122.4194),
    ("KH6WO", "Hawaii, USA", 21.3099, -157.8581),
    ("ZL6B", "Masterton, New Zealand", -40.9597, 175.6576),
    ("VK6RBP", "Perth, Australia", -31.9505, 115.8605),
    ("JA2IGY", "Mt Ashitaka, Japan", 35.3050, 138.9550),
    ("RR9O", "Novosibirsk, Russia", 55.0084, 82.9357),
    ("VR2B", "Hong Kong", 22.3193, 114.1694),
    ("4S7B", "Colombo, Sri Lanka", 6.9271, 79.8612),
    ("ZS6DN", "Pretoria, South Africa", -25.7479, 28.2293),
    ("5Z4B", "Nairobi, Kenya", -1.2921, 36.8219),
    ("4X6TU", "Tel Aviv, Israel", 32.0853, 34.7818),
    ("OH2B", "Espoo, Finland", 60.2055, 24.6559),
    ("CS3B", "Madeira, Portugal", 32.7607, -16.9595),
    ("LU4AA", "Buenos Aires, Argentina", -34.6118, -58.3960),
    ("OA4B", "Lima, Peru", -12.0464, -77.0428),
    ("YV5B", "Caracas, Venezuela", 10.4806, -66.9036),
]

FREQUENCIES = [
    (14.100, "yellow"),    # 20m
    (18.110, "blue"),      # 17m  
    (21.150, "teal"),      # 15m
    (24.930, "green"),     # 12m
    (28.200, "magenta"),   # 10m (pink)
]

DEFAULT_BAND_IDX = 0  # 20m, 14.100 MHz
SERIAL_PORT = "/dev/ttyUSB1"

# Check for serial port
if not os.path.exists(SERIAL_PORT):
    print(f"Error: {SERIAL_PORT} not found. Plug in the K2 and try again.")
    sys.exit(1)

def send_cat_frequency(freq_mhz):
    freq_hz = int(freq_mhz * 1_000_000)
    # K2 expects FA00014100000; for 14.100 MHz
    freq_str = f"FA{freq_hz:011d};"
    try:
        with serial.Serial(SERIAL_PORT, 4800, timeout=1) as ser:
            ser.write(freq_str.encode('ascii'))
            print(f"Sent CAT: {freq_str}")
    except Exception as e:
        print(f"Serial error: {e}")

def create_map(selected_idx=None):
    now = time.strftime('%Y-%m-%d %H:%M:%S UTC')
    fig = plt.figure(figsize=(16, 9))
    ax = fig.add_subplot(1, 1, 1, projection=ccrs.PlateCarree())
    ax.set_global()
    ax.add_feature(cfeature.LAND, color='#2d2d2d')
    ax.add_feature(cfeature.OCEAN, color='#1a1a1a')
    ax.add_feature(cfeature.COASTLINE, color='#555555', linewidth=0.5)
    ax.add_feature(cfeature.BORDERS, color='#444444', linewidth=0.3)
    fig.patch.set_facecolor('#1a1a1a')
    ax.set_facecolor('#1a1a1a')
    # Plot beacons
    for i, (call, location, lat, lon) in enumerate(BEACONS):
        color = 'grey'
        alpha = 0.6
        size = 100
        edgecolor = 'white'
        linewidth = 1
        if i == selected_idx:
            edgecolor = 'red'
            linewidth = 3
            size = 200
            alpha = 1.0
        ax.scatter(lon, lat, c=color, s=size, alpha=alpha, edgecolors=edgecolor, linewidth=linewidth, transform=ccrs.PlateCarree(), zorder=10)
        ax.text(lon, lat-8, call, fontsize=8, ha='center', va='top', color='white', weight='bold', transform=ccrs.PlateCarree())
    title = f"IBP Beacon Network - {now}"
    fig.suptitle(title, fontsize=16, color='white', y=0.95)
    ax.set_xticks([])
    ax.set_yticks([])
    output_path = '/tmp/ibp_map.png'
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='#1a1a1a', edgecolor='none')
    plt.close()
    print(f"Map updated: {output_path}")

def lonlat_from_xy(x, y, width=1920, height=1080):
    # Assumes PlateCarree projection, full world extent
    lon = (x / width) * 360.0 - 180.0
    lat = 90.0 - (y / height) * 180.0
    return lon, lat

def nearest_beacon(lon, lat):
    dists = [np.hypot(lon-blon, lat-blat) for _,_,blat,blon in BEACONS]
    idx = int(np.argmin(dists))
    return idx

def handle_click(x, y, width=1920, height=1080):
    lon, lat = lonlat_from_xy(x, y, width, height)
    idx = nearest_beacon(lon, lat)
    call, location, blat, blon = BEACONS[idx]
    print(f"Clicked at ({x},{y}) → nearest beacon: {call} at ({blat},{blon})")
    freq, _ = FREQUENCIES[DEFAULT_BAND_IDX]
    send_cat_frequency(freq)
    create_map(selected_idx=idx)

def listen_for_clicks():
    d = display.Display()
    root = d.screen().root
    root.change_attributes(event_mask=X.ButtonPressMask)
    print("Listening for left-clicks on the desktop...")
    create_map(selected_idx=None)
    while True:
        e = root.display.next_event()
        if e.type == X.ButtonPress and e.detail == 1:  # Left click
            x, y = e.root_x, e.root_y
            handle_click(x, y)

if __name__ == "__main__":
    listen_for_clicks() 