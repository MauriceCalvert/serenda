"""Put src/ and rtsf/ on sys.path so the chromatic planner imports the shipped
domain types and renderers exactly as src code does (no `src.` prefix, no
duplicate module objects), and its own modules as `chromatic.*`."""

import sys
from pathlib import Path

_RTSF: Path = Path(__file__).resolve().parent
_SRC: Path = _RTSF.parent / "src"
for p in (_SRC, _RTSF):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
