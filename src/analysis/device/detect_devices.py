"""DETECT devices over a decorated piece (item 3): the robust structural detectors.

Read straight off the offset-free decorated piece here: D.solo (one sounding voice), D.pedal (a
bass degree held across bars), D.close (the final dominant->tonic cadence), and D.sequence.up/down
(constant diatonic root motion -- detect_seq). The three harder ones live beside it: D.trade and
D.imitate in `detect_texture`, D.modulate in `detect_modulate` (#0231 -- it was the last of the
deferred residue, and while it was missing every grammar mined through DETECT dropped the key
journey). All EIGHT core devices are emitted, so DETECT and the model discovery now agree in
VOCABULARY. Emits the discovery schema (voiceless device `bars`). Pure.
"""
from __future__ import annotations

from analysis.device.decorated_read import DecoratedPiece
from analysis.device.detect_modulate import modulate_bars
from analysis.device.detect_seq import sequence_devices
from analysis.device.detect_texture import imitate_bars, trade_bars
from analysis.device.device_bars import format_voice_bars

_PEDAL_MIN_BARS: int = 2


def body_bars(piece: DecoratedPiece) -> list:
    """The piece's SOUNDING bars in order -- what every detector walks.

    Public because a measurement over the same decorated set must walk the same bars: a
    second definition of "the body" would make a mined run span and a detected one
    incomparable (A007). `tools/research/mine_sequence_spans.py` is the caller outside this pass."""
    return [b for b in sorted(piece.bars) if piece.bars[b]]


def _bass_voice(piece: DecoratedPiece, bar: int) -> str:
    """The lowest-register sounding voice in a bar (least mean midi)."""
    voices = piece.bars[bar]
    return min(voices, key=lambda v: sum(t.midi for t in voices[v]) / len(voices[v]))


def _runs_same(body: list, val: dict, minlen: int) -> list:
    """Bars in maximal runs of >= minlen consecutive bars sharing one non-None val."""
    out: list = []
    i = 0
    while i < len(body):
        j = i
        while (j + 1 < len(body) and body[j + 1] == body[j] + 1
               and val[body[i]] is not None and val[body[j + 1]] == val[body[i]]):
            j += 1
        if val[body[i]] is not None and j - i + 1 >= minlen:
            out.extend(body[i:j + 1])
        i = j + 1 if j > i else i + 1
    return out


def _pedal(piece: DecoratedPiece, body: list) -> list:
    deg: dict = {}
    for b in body:
        ds = {t.deg for t in piece.bars[b][_bass_voice(piece, b)]}
        deg[b] = next(iter(ds)) if len(ds) == 1 else None
    return _runs_same(body, deg, _PEDAL_MIN_BARS)


def _close(piece: DecoratedPiece, body: list) -> list:
    if not body:
        return []
    last = body[-1]
    if len(body) >= 2 and piece.harm.get(body[-2], ("", ""))[0].split(":")[0] == "5":
        return [body[-2], last]                          # dominant -> tonic
    return [last]


def detect_devices(piece: DecoratedPiece) -> list[dict]:
    """Discovery-schema device entries detected over the piece (voiceless bars)."""
    body = body_bars(piece)
    spans: dict = {"D.solo": [b for b in body if len(piece.bars[b]) == 1],
                   "D.pedal": _pedal(piece, body), "D.close": _close(piece, body),
                   "D.trade": trade_bars(piece, body), "D.imitate": imitate_bars(piece, body),
                   "D.modulate": modulate_bars(piece, body)}
    spans.update(sequence_devices(piece, body))
    return [{"name": name, "bars": format_voice_bars([(None, b) for b in bars]),
             "definition": f"detected: {len(bars)} bars"}
            for name, bars in spans.items() if bars]
