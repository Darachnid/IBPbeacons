#!/usr/bin/env python3
"""ibp_map_basemap.py
Generate a professional world map showing IBP beacon locations with colored circles
indicating which band each beacon is currently transmitting on using Basemap.

Band colors:
- 20m (14.100 MHz): Yellow
- 17m (18.110 MHz): Blue  
- 15m (21.150 MHz): Cyan
- 12m (24.930 MHz): Green
- 10m (28.200 MHz): Magenta
- Inactive: Grey
"""
import datetime as _dt
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from mpl_toolkits.basemap import Basemap
import numpy as np
import sys
import os

# IBP beacon locations with coordinates
_BEACONS = [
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

# Five standard IBP frequencies (MHz) and their colors
_FREQUENCIES = [
    (14.100, "yellow"),    # 20m
    (18.110, "blue"),      # 17m  
    (21.150, "cyan"),      # 15m
    (24.930, "green"),     # 12m
    (28.200, "magenta"),   # 10m
]

_SLOT_SECONDS = 10
_BEACON_COUNT = len(_BEACONS)
_FREQ_COUNT = len(_FREQUENCIES)
_CYCLE_SECONDS = _BEACON_COUNT * _FREQ_COUNT * _SLOT_SECONDS  # 900 s (15 min)

def _current_cycle_second(now: _dt.datetime) -> int:
    """Return the second within the 15-minute IBP cycle (0-899)."""
    minute_of_hour = now.minute
    quarter_start_minute = (minute_of_hour // 15) * 15
    sec_since_quarter = (minute_of_hour - quarter_start_minute) * 60 + now.second
    return sec_since_quarter % _CYCLE_SECONDS

def _active_beacon_index(cycle_second: int, freq_idx: int) -> int:
    """Compute which beacon index is active on freq_idx at cycle_second."""
    offset = freq_idx * _SLOT_SECONDS
    t = (cycle_second - offset) % (_BEACON_COUNT * _SLOT_SECONDS)
    return t // _SLOT_SECONDS

def create_ibp_map():
    """Create and save the IBP beacon world map using Basemap."""
    now = _dt.datetime.now(_dt.timezone.utc)
    cycle_second = _current_cycle_second(now)
    
    # Create figure with dark theme (landscape orientation for right monitor)
    plt.style.use('dark_background')
    fig, ax = plt.subplots(figsize=(19.2, 10.8))
    
    # Set background color
    fig.patch.set_facecolor('#0a0a0a')
    ax.set_facecolor('#0a0a0a')
    
    # Create Basemap instance - Robinson projection for nice world view
    m = Basemap(projection='robin', lon_0=0, resolution='c', ax=ax)
    
    # Draw map features
    m.drawcoastlines(color='#666666', linewidth=0.8)
    m.drawcountries(color='#444444', linewidth=0.5)
    m.fillcontinents(color='#2d2d2d', lake_color='#1a1a1a')
    m.drawmapboundary(fill_color='#1a1a1a')
    
    # Draw parallels and meridians
    m.drawparallels(np.arange(-90, 91, 30), color='#333333', linewidth=0.3, alpha=0.5)
    m.drawmeridians(np.arange(-180, 181, 60), color='#333333', linewidth=0.3, alpha=0.5)
    
    # Determine which beacons are active on which frequencies
    active_beacons = {}
    for freq_idx, (freq, color) in enumerate(_FREQUENCIES):
        beacon_idx = _active_beacon_index(cycle_second, freq_idx)
        active_beacons[beacon_idx] = color
    
    # Plot beacon locations
    for i, (call, location, lat, lon) in enumerate(_BEACONS):
        # Convert lat/lon to map projection coordinates
        x, y = m(lon, lat)
        
        # Determine circle color and size
        if i in active_beacons:
            color = active_beacons[i]
            alpha = 1.0
            size = 300
            edge_color = 'white'
            edge_width = 2
        else:
            color = 'grey'
            alpha = 0.6
            size = 150
            edge_color = 'darkgrey'
            edge_width = 1
            
        # Plot beacon location
        m.scatter(x, y, c=color, s=size, alpha=alpha, 
                 edgecolors=edge_color, linewidth=edge_width, zorder=5)
        
        # Add callsign label above the beacon point (no padding, no overlap)
        offset_x = 0
        offset_y = 60000  # Position above the beacon point
        
        # Adjust for edge cases to prevent labels going off map
        if lat > 70:  # Very high latitude - put label below
            offset_y = -35000
        elif lat < -50:  # Very southern locations - keep above but closer
            offset_y = 25000
            
        ax.text(x + offset_x, y + offset_y, call, 
               fontsize=9, ha='center', va='bottom',
               color='white', weight='bold', zorder=6,
               bbox=dict(boxstyle='round,pad=0', facecolor='black', 
                        alpha=0.7, edgecolor='none'))
    
    # No title - clean map display
    
    # Add legend
    legend_elements = []
    for freq, color in _FREQUENCIES:
        if freq == 14.100:
            band = "20m"
        elif freq == 18.110:
            band = "17m"
        elif freq == 21.150:
            band = "15m"
        elif freq == 24.930:
            band = "12m"
        elif freq == 28.200:
            band = "10m"
        
        legend_elements.append(plt.Line2D([0], [0], marker='o', color='w', 
                                        markerfacecolor=color, markersize=12,
                                        label=f'{band} ({freq} MHz)', linewidth=0))
    
    legend_elements.append(plt.Line2D([0], [0], marker='o', color='w', 
                                    markerfacecolor='grey', markersize=10,
                                    label='Inactive', linewidth=0))
    
    ax.legend(handles=legend_elements, loc='upper right', 
             facecolor='black', edgecolor='white', labelcolor='white',
             framealpha=0.9, fontsize=11)
    
    # Remove axes
    ax.set_xticks([])
    ax.set_yticks([])
    
    # Save the map
    output_path = '/tmp/ibp_map.png'
    plt.savefig(output_path, dpi=150, bbox_inches='tight', 
                facecolor='#0a0a0a', edgecolor='none')
    plt.close()
    
    return output_path

if __name__ == "__main__":
    try:
        map_path = create_ibp_map()
        # Silent operation for Conky
    except Exception as e:
        print(f"Error creating map: {e}", file=sys.stderr)
        sys.exit(1) 