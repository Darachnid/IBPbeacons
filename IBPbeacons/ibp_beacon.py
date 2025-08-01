#!/usr/bin/env python3
"""ibp_beacon.py
Print the International Beacon Project (IBP) beacons that *should* be on-air
right now on each of the five standard HF frequencies.

Designed for use with Conky:
    ${execi 10 python3 /full/path/ibp_beacon.py}

The schedule is deterministic – every beacon transmits for 10 s on each of the
five frequencies in sequence.  The first beacon (4U1UN) starts on 14.100 MHz at
00:00:00 UTC; the following beacons start 10 s apart.  Because of this regular
pattern we don’t need network access – everything is calculated locally.
"""
from __future__ import annotations

import datetime as _dt
import sys as _sys
from typing import List, Tuple

# Order matters!  This is the official IBP beacon list (18 stations).
#               Callsign   QTH / location
_BEACONS: List[Tuple[str, str]] = [
    ("4U1UN", "New York, USA"),
    ("VE8AT", "Inuvik NT, Canada"),
    ("W6WX", "San Francisco, USA"),
    ("KH6WO", "Hawaii, USA"),
    ("ZL6B", "Masterton, New Zealand"),
    ("VK6RBP", "Perth, Australia"),
    ("JA2IGY", "Mt Ashitaka, Japan"),
    ("RR9O", "Novosibirsk, Russia"),
    ("VR2B", "Hong Kong"),
    ("4S7B", "Colombo, Sri Lanka"),
    ("ZS6DN", "Pretoria, South Africa"),
    ("5Z4B", "Nairobi, Kenya"),
    ("4X6TU", "Tel Aviv, Israel"),
    ("OH2B", "Espoo, Finland"),
    ("CS3B", "Madeira, Portugal"),
    ("LU4AA", "Buenos Aires, Argentina"),
    ("OA4B", "Lima, Peru"),
    ("YV5B", "Caracas, Venezuela"),
]

# Five standard IBP frequencies (MHz), low-to-high order.
_FREQUENCIES_MHZ: List[float] = [14.100, 18.110, 21.150, 24.930, 28.200]

_SLOT_SECONDS = 10  # Length of each individual transmission.
_BEACON_COUNT = len(_BEACONS)
_FREQ_COUNT = len(_FREQUENCIES_MHZ)
# Total number of 10-s slots in one complete 15-minute cycle.
_CYCLE_SLOTS = _BEACON_COUNT * _FREQ_COUNT  # 90
_CYCLE_SECONDS = _CYCLE_SLOTS * _SLOT_SECONDS  # 900 s (15 min)


def _current_cycle_second(now: _dt.datetime) -> int:
    """Return the second within the 15-minute IBP cycle (0-899)."""
    # Align cycle to the previous quarter-hour (00, 15, 30, 45 minutes).
    minute_of_hour = now.minute
    quarter_start_minute = (minute_of_hour // 15) * 15
    # Seconds since the beginning of the current quarter-hour
    sec_since_quarter = (minute_of_hour - quarter_start_minute) * 60 + now.second
    return sec_since_quarter % _CYCLE_SECONDS


def _active_beacon_index(cycle_second: int, freq_idx: int) -> int:
    """Compute which beacon index is active on *freq_idx* at *cycle_second*."""
    # Each frequency is offset 10 s later than the previous one.
    offset = freq_idx * _SLOT_SECONDS
    t = (cycle_second - offset) % (_BEACON_COUNT * _SLOT_SECONDS)
    return t // _SLOT_SECONDS  # integer division → beacon index 0-17


def main() -> None:
    now = _dt.datetime.now(_dt.timezone.utc)

    cycle_second = _current_cycle_second(now)

    # Print header with timestamp (UTC).
    timestamp = now.strftime("%Y-%m-%d %H:%M:%S UTC")
    print(f"IBP Beacons ({timestamp})")
    print("Freq      Beacon   Location")
    print("–––––––– ––––––– ––––––––––––––––––––––––––––")

    for fi, freq in enumerate(_FREQUENCIES_MHZ):
        bi = _active_beacon_index(cycle_second, fi)
        call, loc = _BEACONS[bi]
        # Format: 14.100 MHz → fixed width for alignment.
        print(f"{freq:6.3f} {call:<7} {loc}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        # Never raise errors to Conky – print them instead.
        print(f"IBP widget error: {exc}", file=_sys.stderr) 