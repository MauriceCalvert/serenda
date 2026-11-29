# lawcheck: M008 analysis tool: one function per statistic, and both sides of the comparison must be computed by the same code or the numbers are not comparable
"""Where does a long HOLD start against the voice weaving beside it -- Bach against ours? (#0411)

    .venv/Scripts/python.exe tools/research/probe_hold_sides.py --db <canonical.db> [--note a.note b.note ...]

Bob, blind, on a woven sinfonia: the lead meets the held inner voice on LITERAL UNISON, and *"a
frozen line is not a support, it is an obstacle."* The dwell law (`weave_dwell.dwell_lane`) bounded
a hold by the weaving pair's ATTACKS and let it sit ON them. This measures, for every holder
(treble, inner, bass), where Bach starts a hold against each other voice, and ours the same way.

A HOLD is `mine_sinfonia_dwell`'s: a note of at least MIN whole notes (default a dotted crotchet,
the length every woven dwell takes) while BOTH other voices attack strictly inside it, not a
keyboard chord. For each hold and each other voice, the gap ON THE OTHER VOICE'S OWN SIDE (the
voice above minus the hold, or the hold minus the voice below): at the hold's ONSET (its first
sixteenth), and its MINIMUM over the hold. A gap <= 0 is a unison or a crossing.

Ours is read from `.note` files, track 0 the top voice, 1 the middle, 2 the bass -- body bars only
(the appended close is not woven).
"""
from __future__ import annotations

import argparse
from fractions import Fraction

from analysis.io.corpus_reader import open_ro
from mine_sinfonia_dwell import is_chord_tone, samples
from mine_sinfonia_weave import ROLES, SIXTEENTH, load_sinfonia, pitch_at, sinfonia_ids

_EPS: float = 1e-6
_CLOSE_BARS: int = 2          # the appended close, which the weave does not lay
_TRACKS: dict[int, str] = {0: "treble", 1: "inner", 2: "bass"}


def _gap(holder: str, other: str, hold: int, sounding: int) -> int:
    """The other voice's distance from the hold, positive on its own side."""
    return sounding - hold if ROLES.index(other) < ROLES.index(holder) else hold - sounding


def _record(tally: dict, holder: str, other: str, at_onset: int | None, least: int | None) -> None:
    t = tally.setdefault((holder, other), {"n": 0, "onset_n": 0, "onset<3": 0, "onset<=0": 0,
                                           "over<=0": 0, "onset_min": None})
    t["n"] += 1
    if at_onset is not None:
        t["onset_n"] += 1
        t["onset<3"] += at_onset < 3
        t["onset<=0"] += at_onset <= 0
        t["onset_min"] = at_onset if t["onset_min"] is None else min(t["onset_min"], at_onset)
    if least is not None:
        t["over<=0"] += least <= 0


def bach(db: str, minimum: float) -> dict:
    conn = open_ro(db)
    tally: dict = {}
    for mid in sinfonia_ids(conn, db):
        voices = load_sinfonia(conn, mid).voices
        for holder in ROLES:
            others = [r for r in ROLES if r != holder]
            line = voices[holder]
            for i, note in enumerate(line):
                t0, t1 = note.offset, note.offset + note.duration
                if note.duration < minimum - _EPS or is_chord_tone(line, i):
                    continue
                if not all(any(t0 + _EPS < r.offset < t1 - _EPS for r in voices[o]) for o in others):
                    continue
                for o in others:
                    first = pitch_at(voices[o], t0 + SIXTEENTH / 2)
                    over = [p for p in (pitch_at(voices[o], t) for t in samples(t0, t1)) if p is not None]
                    _record(tally, holder, o,
                            None if first is None else _gap(holder, o, note.midi, first),
                            min(_gap(holder, o, note.midi, p) for p in over) if over else None)
    return tally


def _load_note(path: str) -> dict[str, list[tuple[Fraction, int, Fraction, int]]]:
    rows = open(path, encoding="utf-8").read().splitlines()
    assert rows and rows[0].startswith("offset,midi,duration,track,bar"), f"{path}: not a .note"
    voices: dict[str, list] = {r: [] for r in ROLES}
    for row in rows[1:]:
        f = row.split(",")
        voices[_TRACKS[int(f[3])]].append((Fraction(f[0]), int(f[1]), Fraction(f[2]), int(f[4])))
    return {r: sorted(v) for r, v in voices.items()}


def _at(line: list, t: Fraction) -> int | None:
    return next((p for o, p, d, _ in line if o <= t < o + d), None)


def ours(paths: list[str], minimum: float) -> dict:
    tally: dict = {}
    s16 = Fraction(1, 16)
    for path in paths:
        voices = _load_note(path)
        body = max(b for *_, b in voices["treble"]) - _CLOSE_BARS
        for holder in ROLES:
            others = [r for r in ROLES if r != holder]
            for o0, pitch, d, bar in voices[holder]:
                if d < Fraction(minimum) or bar > body:
                    continue
                if not all(any(o0 < x[0] < o0 + d for x in voices[o]) for o in others):
                    continue
                for o in others:
                    first = _at(voices[o], o0 + s16 / 2)
                    over = [p for p in (_at(voices[o], o0 + s16 / 2 + k * s16)
                                        for k in range(int(d / s16))) if p is not None]
                    _record(tally, holder, o, None if first is None else _gap(holder, o, pitch, first),
                            min(_gap(holder, o, pitch, p) for p in over) if over else None)
    return tally


def _print(label: str, tally: dict) -> None:
    print(label)
    for (holder, other), t in sorted(tally.items()):
        print(f"  {holder:>6} hold vs {other:>6}: n={t['n']:4}  sounding at the onset {t['onset_n']:4}  "
              f"onset min {t['onset_min']}  onset < a minor third {t['onset<3']}  "
              f"onset unison/crossed {t['onset<=0']}  met/crossed during the hold {t['over<=0']}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--db", required=True, help="the main checkout's corpus/canonical.db")
    parser.add_argument("--min", type=float, default=0.375, help="shortest hold, whole notes")
    parser.add_argument("--note", nargs="*", default=[], help="our .note files")
    args = parser.parse_args()
    _print(f"BACH, the 15 Sinfonias, holds >= {args.min}", bach(args.db, args.min))
    if args.note:
        _print(f"OURS, {len(args.note)} pieces, body bars", ours(args.note, args.min))


if __name__ == "__main__":
    main()
