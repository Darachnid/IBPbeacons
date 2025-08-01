#!/usr/bin/env python3
"""ibp_map_simple.py
Generate a simple world map showing IBP beacon locations with colored circles
indicating which band each beacon is currently transmitting on.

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

def draw_simple_world_outline(ax):
    """Draw a simple world map outline."""
    # Simple continent outlines (very basic)
    # North America
    na_x = [-130, -130, -60, -60, -130]
    na_y = [25, 70, 70, 25, 25]
    ax.plot(na_x, na_y, 'white', linewidth=1, alpha=0.3)
    
    # South America
    sa_x = [-80, -80, -35, -35, -80]
    sa_y = [-55, 15, 15, -55, -55]
    ax.plot(sa_x, sa_y, 'white', linewidth=1, alpha=0.3)
    
    # Europe
    eu_x = [-10, -10, 40, 40, -10]
    eu_y = [35, 70, 70, 35, 35]
    ax.plot(eu_x, eu_y, 'white', linewidth=1, alpha=0.3)
    
    # Africa
    af_x = [-20, -20, 50, 50, -20]
    af_y = [-35, 35, 35, -35, -35]
    ax.plot(af_x, af_y, 'white', linewidth=1, alpha=0.3)
    
    # Asia
    as_x = [40, 40, 180, 180, 40]
    as_y = [0, 70, 70, 0, 0]
    ax.plot(as_x, as_y, 'white', linewidth=1, alpha=0.3)
    
    # Australia
    au_x = [110, 110, 155, 155, 110]
    au_y = [-45, -10, -10, -45, -45]
    ax.plot(au_x, au_y, 'white', linewidth=1, alpha=0.3)

def create_ibp_map():
    """Create and save the IBP beacon world map."""
    now = _dt.datetime.utcnow()
    cycle_second = _current_cycle_second(now)
    
    # Create figure
    plt.style.use('dark_background')
    fig, ax = plt.subplots(figsize=(16, 9))
    
    # Set world extent
    ax.set_xlim(-180, 180)
    ax.set_ylim(-90, 90)
    
    # Set background color
    fig.patch.set_facecolor('#0a0a0a')
    ax.set_facecolor('#0a0a0a')
    
    # Draw simple world outline
    draw_simple_world_outline(ax)
    
    # Add grid
    ax.grid(True, alpha=0.2, color='white')
    
    # Determine which beacons are active on which frequencies
    active_beacons = {}
    for freq_idx, (freq, color) in enumerate(_FREQUENCIES):
        beacon_idx = _active_beacon_index(cycle_second, freq_idx)
        active_beacons[beacon_idx] = color
    
    # Plot beacon locations
    for i, (call, location, lat, lon) in enumerate(_BEACONS):
        # Determine circle color and size
        if i in active_beacons:
            color = active_beacons[i]
            alpha = 1.0
            size = 200
            edge_color = 'white'
            edge_width = 2
        else:
            color = 'grey'
            alpha = 0.5
            size = 100
            edge_color = 'darkgrey'
            edge_width = 1
            
        # Plot beacon location
        ax.scatter(lon, lat, c=color, s=size, alpha=alpha, 
                  edgecolors=edge_color, linewidth=edge_width, zorder=5)
        
        # Add callsign label
        ax.text(lon, lat-5, call, fontsize=9, ha='center', va='top',
               color='white', weight='bold', zorder=6,
               bbox=dict(boxstyle='round,pad=0.2', facecolor='black', alpha=0.7))
    
    # Add title with timestamp
    title = f"IBP Beacon Network - {now.strftime('%Y-%m-%d %H:%M:%S')} UTC"
    ax.set_title(title, fontsize=18, color='white', pad=20)
    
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
                                        markerfacecolor=color, markersize=10,
                                        label=f'{band} ({freq} MHz)', linewidth=0))
    
    legend_elements.append(plt.Line2D([0], [0], marker='o', color='w', 
                                    markerfacecolor='grey', markersize=8,
                                    label='Inactive', linewidth=0))
    
    ax.legend(handles=legend_elements, loc='upper left', 
             facecolor='black', edgecolor='white', labelcolor='white',
             framealpha=0.8)
    
    # Set labels
    ax.set_xlabel('Longitude', color='white')
    ax.set_ylabel('Latitude', color='white')
    
    # Style the axes
    ax.tick_params(colors='white')
    for spine in ax.spines.values():
        spine.set_color('white')
    
    # Save the map
    output_path = '/tmp/ibp_map.png'
    plt.savefig(output_path, dpi=150, bbox_inches='tight', 
                facecolor='#0a0a0a', edgecolor='none')
    plt.close()
    
    return output_path

if __name__ == "__main__":
    try:
        map_path = create_ibp_map()
        print(f"Map saved to: {map_path}")
    except Exception as e:
        print(f"Error creating map: {e}", file=sys.stderr)
        sys.exit(1) 