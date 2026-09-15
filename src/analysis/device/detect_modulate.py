"""D.modulate for DETECT: a tonicisation of a non-home key, held across bars (#0231).

`detect_pass.md` S3 designs this device -- "a sustained shift of the `harm` key-area (a
tonicisation held >= 2 bars)" -- and nothing implemented it, so a grammar mined through the DETECT
pass carried seven of the eight core devices and silently dropped the whole key journey. Built
here on the SAME surface its siblings read: the decorated per-half-bar `harm` labels. That keeps
the detector PURE over a `DecoratedPiece`, which is what the offset-free `.txt` route and
`detect_eval_workset` (which scores DETECT over a decorated directory with no DB connection at all)
require. The corpus's own `tKeyArea` is the ORACLE this was measured against, never an input.

MODULATION IS MEASURED AGAINST THE HOME KEY, never against the previous area. Every `harm` degree
is already spelled relative to the home tonic, so home-relative is the frame the decorated surface
actually offers; the corpus's tonal spine anchors home from the catalogue and models the rest as
"the modulation map away and back" (`interpret_tonal`); and the consumer agrees -- `D.modulate`
carries `harmony: {op: modulate, step: fifth}` against `D.close`'s `locus: home`, a DEPARTURE. A
previous-area frame would emit `D.modulate` on the return home, which is a resolution.

THE TWO KEY TESTS ARE DELIBERATELY ASYMMETRIC. Home only has to EXPLAIN a bar (every chord
diatonic in it) to keep it: music stays in its key until something contradicts it, so a bar
sounding nothing but the dominant triad is still home. An away key must additionally SOUND its own
tonic triad, which is what separates a tonicisation from a key that merely fits. Measured over the
77 prelude-and-fugue openings, the symmetric alternative (require the sounded tonic for home too)
scores a HIGHER raw precision against `tKeyArea` -- 0.73 vs 0.69 -- and is nonetheless wrong: it
labels a plain I-V-V-I as a modulation to the dominant, and fires on 4 of the 46 movements whose
`tKeyArea` holds a single key area where this rule fires on 1. The precision it gains is shared
error, `tKeyArea`'s profile window drifting onto the dominant in the same bars. Pure.
"""
from __future__ import annotations

from analysis.device.decorated_read import DecoratedPiece
from analysis.device.detect_seq import DEGREE_SEMI
from analysis.device.device_bars import consecutive_runs

# MEASURED over canonical.db's 25,210 tKeyArea rows: 38.4% of key areas last exactly ONE bar
# (44.0% of the away-from-home areas across the 77 prelude-and-fugue openings), so a 1-bar
# threshold would label the passing tonicisation that is the corpus's single commonest key area.
# >= 2 bars keeps the 61.6% that are actually held -- confirming detect_pass.md S3's figure.
MODULATE_MIN_BARS: int = 2

_SEMITONES: int = 12
_FIFTH: int = 7        # semitones in a perfect fifth -- one step round the circle
_RELATIVE: int = 3     # a minor key's signature is its relative major's, 3 semitones above it
# A key's diatonic triads as (semitones above its tonic, quality), in the decorator's own
# vocabulary -- `device_labels._implied` names M, m and d and nothing else. Minor pools the
# natural and harmonic forms (both v and V, both VII and vii-dim): that is what a baroque minor
# sounds, and splitting them would read every dominant in a minor key as a modulation.
_TRIADS: dict[str, frozenset[tuple[int, str]]] = {
    "major": frozenset({(0, "M"), (2, "m"), (4, "m"), (5, "M"), (7, "M"), (9, "m"), (11, "d")}),
    "minor": frozenset({(0, "m"), (2, "d"), (3, "M"), (5, "m"), (7, "m"), (7, "M"), (8, "M"),
                        (10, "M"), (11, "d")})}
_TONIC_QUALITY: dict[str, str] = {"major": "M", "minor": "m"}


def _bar_chords(piece: DecoratedPiece, bar: int) -> tuple[tuple[int, str], ...]:
    """The bar's half-bar chords as (semitones above the HOME tonic, quality). A silent half-bar
    ('-') and any degree token the label vocabulary does not name both drop out."""
    split = [label.split(":") for label in piece.harm.get(bar, ()) if ":" in label]
    return tuple((DEGREE_SEMI[deg], quality) for deg, quality in split if deg in DEGREE_SEMI)


def _explains(chords: tuple[tuple[int, str], ...], offset: int, mode: str) -> bool:
    """Is every chord of the bar diatonic in the key `offset` semitones above home?"""
    return all(((semi - offset) % _SEMITONES, quality) in _TRIADS[mode] for semi, quality in chords)


def _tonicises(chords: tuple[tuple[int, str], ...], offset: int, mode: str) -> bool:
    """Does the bar tonicise that key -- explain it AND sound its tonic triad?"""
    return (offset, _TONIC_QUALITY[mode]) in chords and _explains(chords, offset, mode)


def _fifths_distance(offset: int, mode: str, home_mode: str) -> int:
    """Steps round the circle of fifths from home to the key `offset` semitones above it."""
    away = (_FIFTH * (offset + (_RELATIVE if mode == "minor" else 0))) % _SEMITONES
    home = (_FIFTH * (_RELATIVE if home_mode == "minor" else 0)) % _SEMITONES
    return min((away - home) % _SEMITONES, (home - away) % _SEMITONES)


def _local_key(piece: DecoratedPiece, bar: int) -> "tuple[int, str] | None":
    """The key the bar is IN, as (semitones above the home tonic, mode); None when its chords
    name none. Home wins whenever it explains the bar, so a bar carrying no chromatic evidence
    stays home; otherwise the nearest tonicised key on the circle, major before minor."""
    chords = _bar_chords(piece, bar)
    if chords and _explains(chords, 0, piece.mode):
        return (0, piece.mode)
    candidates = [(offset, mode) for mode in _TRIADS for offset in range(_SEMITONES)
                  if _tonicises(chords, offset, mode)]
    return min(candidates, default=None,
               key=lambda k: (_fifths_distance(k[0], k[1], piece.mode), k[1] != "major", k[0]))


def modulate_bars(piece: DecoratedPiece, body: list) -> list:
    """Bars lying in a run of >= MODULATE_MIN_BARS consecutive bars in ONE key other than home."""
    assert piece.mode in _TRIADS, (
        f"piece {piece.piece_id}: mode {piece.mode!r} is neither 'major' nor 'minor', so it has "
        f"no diatonic triad set to read a key area against. A decorated header's mode comes from "
        f"device_probe.piece_key, which emits only those two -- this text was not written by it.")
    local = {bar: _local_key(piece, bar) for bar in body}
    home = (0, piece.mode)
    held: set[int] = set()
    for key in sorted({k for k in local.values() if k is not None and k != home}):
        held.update(consecutive_runs([b for b in body if local[b] == key], MODULATE_MIN_BARS))
    return sorted(held)
