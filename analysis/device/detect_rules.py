"""DETECT the robust substrate rules over a decorated piece (item 3).

Piece-level constraints re-derived structurally (no model): R.motoPerpetuo (every body bar runs
a fast stream) and R.metricConsonance (downbeats are chord tones). Emitted in the discovery
schema ({name, definition}, no bars -- rules are piece-wide governance). The offset-free `.txt`
bounds these to horizontal proxies; the roleBraid / vs-bass rules that need timing are the
item-3 DB refinement. Pure.
"""
from __future__ import annotations

from analysis.device.decorated_read import DecoratedPiece

_MOTO_MIN_NOTES: int = 6      # a bar "runs" if a voice carries >= 6 onsets (a fast stream)
_MOTO_BAR_FRAC: float = 0.90  # moto-perpetuo if >= 90% of body bars run
_METRIC_FRAC: float = 0.80    # metric consonance if >= 80% of voice-bar downbeats are chord tones
_BRAID_RUN_NOTES: int = 4     # role-braid: a running voice carries >= 4 onsets
_BRAID_HOLD_NOTES: int = 2    # ...while a held voice carries <= 2
_BRAID_FRAC: float = 0.60     # role-braid if >= 60% of body bars pair a runner with a held voice


def _body(piece: DecoratedPiece) -> list:
    return [b for b in sorted(piece.bars) if piece.bars[b]]


def _moto_perpetuo(piece: DecoratedPiece) -> bool:
    body = _body(piece)
    if not body:
        return False
    runs = sum(max((len(t) for t in piece.bars[b].values()), default=0) >= _MOTO_MIN_NOTES
               for b in body)
    return runs / len(body) >= _MOTO_BAR_FRAC


def _metric_consonance(piece: DecoratedPiece) -> bool:
    firsts = [toks[0] for voices in piece.bars.values() for toks in voices.values() if toks]
    if not firsts:
        return False
    return sum(t.chordtone for t in firsts) / len(firsts) >= _METRIC_FRAC


def _has_braid(voices: dict) -> bool:
    counts = [len(t) for t in voices.values()]
    return len(counts) >= 2 and max(counts) >= _BRAID_RUN_NOTES and min(counts) <= _BRAID_HOLD_NOTES


def _role_braid(piece: DecoratedPiece) -> bool:
    body = _body(piece)
    if not body:
        return False
    return sum(_has_braid(piece.bars[b]) for b in body) / len(body) >= _BRAID_FRAC


def detect_rules(piece: DecoratedPiece) -> list[dict]:
    """Discovery-schema rule entries for the substrate rules that hold over the piece."""
    out: list[dict] = []
    if _moto_perpetuo(piece):
        out.append({"name": "R.motoPerpetuo", "definition": "detected: >=90% of body bars run a fast stream"})
    if _metric_consonance(piece):
        out.append({"name": "R.metricConsonance", "definition": "detected: >=80% of downbeats are chord tones"})
    if _role_braid(piece):
        out.append({"name": "R.roleBraid", "definition": "detected: >=60% of body bars braid a runner with a held voice"})
    return out
