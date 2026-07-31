"""CLI entry for ``analysis.device.device_recover`` (A010: src/ is library code, entry points live here).

The argv parsing and reporting lifted out of src/analysis/device/device_recover.py; the callables it drives stay
there and are imported below. Body unchanged by the move.
"""

from __future__ import annotations
import sys

from analysis.device.device_recover import read_note, recover


if __name__ == "__main__":
    notes = read_note(sys.argv[1])
    last = max(b for _o, _m, _t, b in notes)
    print("recovered:", recover(notes, [(1, last)]))
