"""Texture / imitation device detectors for DETECT (item 3, the harder devices).

D.trade -- the running (fortspinnung) texture: the decorator tags it, not a literal carrier-swap
(grammar_yaml_schema.md:130), so DETECT scopes it to a decorator-observable marker: >=2 voices each
running the fast subdivision across a bar-run (single-voice pieces have no 2nd voice, so no trade).
D.imitate -- the head contour restated in another voice after a lag (a basic entry detector; the
real imitative core is deferred, as in the executor). Pure.
"""
from __future__ import annotations

from analysis.device.decorated_read import DecoratedPiece, Tok

_TRADE_RUN_NOTES: int = 4     # a voice "runs" in a bar if it carries >= 4 onsets
_TRADE_MIN_VOICES: int = 2    # the traded texture needs >= 2 voices running at once
_TRADE_MIN_BARS: int = 2
_IMITATE_MIN_HEAD: int = 3    # the head contour must be >= 3 intervals to match on


def _consecutive_runs(bars: list, minlen: int) -> list:
    """Keep only bars lying in a maximal run of >= minlen consecutive bars."""
    bars = sorted(set(bars))
    out: list = []
    i = 0
    while i < len(bars):
        j = i
        while j + 1 < len(bars) and bars[j + 1] == bars[j] + 1:
            j += 1
        if j - i + 1 >= minlen:
            out.extend(bars[i:j + 1])
        i = j + 1
    return out


def _top_voice(piece: DecoratedPiece, bar: int) -> str:
    voices = piece.bars[bar]
    return max(voices, key=lambda v: sum(t.midi for t in voices[v]) / len(voices[v]))


def _contour(toks: tuple) -> tuple:
    return tuple(b.midi - a.midi for a, b in zip(toks, toks[1:]))


def trade_bars(piece: DecoratedPiece, body: list) -> list:
    """Bars (in runs of >= _TRADE_MIN_BARS) where >= 2 voices each run the fast subdivision."""
    hot = [b for b in body
           if sum(len(t) >= _TRADE_RUN_NOTES for t in piece.bars[b].values()) >= _TRADE_MIN_VOICES]
    return _consecutive_runs(hot, _TRADE_MIN_BARS)


def imitate_bars(piece: DecoratedPiece, body: list) -> list:
    """Bars where a non-top voice restates the opening head's pitch contour (a lagged entry)."""
    if piece.n_voices < 2 or not body:
        return []
    sop = _top_voice(piece, body[0])
    head = _contour(piece.bars[body[0]].get(sop, ()))
    if len(head) < _IMITATE_MIN_HEAD:
        return []
    hits: list = []
    for b in body[1:]:
        for voice, toks in piece.bars[b].items():
            if voice != sop and _contour(toks)[:len(head)] == head:
                hits.append(b)
                break
    return hits
