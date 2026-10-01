"""figure_memory_f2_bars -- F2's per-bar statistics, pure over one movement (figure_memory.md sec 2.1 F2).

A STATEMENT here is the runner's bar line (the probe's L_b, `figure_memory_f2_root.bar_lines`): Bach has no cell, and
the engine's statement never crosses a barline (`spun_cell.py:115-127`), so the bar is the unit. Per bar b:

  * the OPENING MEMBER (statistic 10, `understand/corpus.md` sec 2.4): L_b[0] classed root / third / fifth /
    seventh / other against the NON-CIRCULAR root of the tHarmony window holding it (`figure_memory_f2_root`),
    `withheld` where M3 withholds that root and `no_window` where no window covers the note. A fifth is any fifth
    of the window's quality; `fifth_perfect` counts the perfect ones (M1p's `perfect_fifth` token);
  * conditioned on the previous statement: of the openings with a called chord, the share that is a chord member
    NEAREST (in pitch class) the previous statement's LAST note -- Chaz's fix direction measured -- and, as a
    reading, nearest its previous OPENING; the control is the last note CONTROL_BARS bars back (the probe's b+4).
    The member-to-member transitions of consecutive openings are counted beside it;
  * the OPENING OVER THE BASS (the probe's (7), `corpus_carry_probe.py:183-191`): (L_b[0] - the lowest pitch another
    actuator strikes on bar b's downbeat) mod 12, third / sixth / fifth_or_octave / other, `skipped` where no other
    actuator strikes the downbeat;
  * statistic 11: over consecutive classed bars, P(a perfect (fifth_or_octave) over the bass is followed by a perfect
    in SIMILAR motion), the runner's opening and the downbeat bass both moving, the same way.
"""
from __future__ import annotations

from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Sequence

from common.constants import (PIECE_CONSONANT_SEMITONE_CLASSES, PIECE_PERFECT_SEMITONE_CLASSES,
                              PIECE_THIRD_SEMITONE_CLASSES)
from corpus.tools.canonical.interpret_chords import chord_pcs

from figure_memory_corpus import FmMovement, FmNote
from figure_memory_f2_root import bar_lines, locator, runner, upper_roots
from mine_register_harmony import chord_member
from nvoice_chord_window import ChordWindow
from nvoice_settings import EPS, PITCH_CLASSES

SIXTHS = PIECE_CONSONANT_SEMITONE_CLASSES - PIECE_THIRD_SEMITONE_CLASSES - PIECE_PERFECT_SEMITONE_CLASSES
OVER_BASS = (("third", PIECE_THIRD_SEMITONE_CLASSES), ("sixth", SIXTHS),
             ("fifth_or_octave", PIECE_PERFECT_SEMITONE_CLASSES))
PERFECT = "fifth_or_octave"
MEMBERS = ("root", "third", "fifth", "seventh", "other")    # chord_member's classes
CONTROL_BARS = 4        # the probe's control distance, (b, b+4) (corpus_carry_probe.py:31)
_PERFECT_FIFTH = 7      # semitones from a root to its perfect fifth


@dataclass(frozen=True)
class Opening:
    first: FmNote               # L_b[0]
    last: FmNote                # L_b[-1]
    root: int | None            # the opening window's non-circular root; None withheld or no window
    chord: frozenset[int]       # that root under tHarmony's quality; empty where there is no root
    member: str                 # one of MEMBERS, `withheld` or `no_window`
    over_bass: str              # an OVER_BASS name, `other` or `skipped`
    bass_midi: int | None       # the lowest downbeat note another actuator strikes


def _over_bass(first: FmNote, down: Sequence[int]) -> str:
    if not down:
        return "skipped"
    iv = (first.midi - min(down)) % PITCH_CLASSES
    return next((name for name, ivs in OVER_BASS if iv in ivs), "other")


def openings(m: FmMovement, windows: Sequence[ChordWindow]) -> dict[int, Opening]:
    """Every bar the runner strikes, read (module docstring)."""
    run, roots, at = runner(m), upper_roots(m, windows), locator(windows)
    downs: dict[int, list[int]] = defaultdict(list)
    for n in (n for n in m.notes if n.actuator != run.ordinal and abs(n.in_bar) < EPS):
        downs[n.bar].append(n.midi)
    out: dict[int, Opening] = {}
    for bar, line in bar_lines(run).items():
        i = at(line[0].offset)
        root = None if i is None else roots[i]
        quality = None if i is None else windows[i].quality
        member = ("no_window" if i is None else "withheld" if root is None
                  else chord_member(root, quality, line[0].midi % PITCH_CLASSES))
        out[bar] = Opening(first=line[0], last=line[-1], root=root, member=member,
                           chord=frozenset() if root is None else chord_pcs(root, quality),
                           over_bass=_over_bass(line[0], downs[bar]), bass_midi=min(downs[bar], default=None))
    return out


def nearest(chord: frozenset[int], ref: FmNote) -> frozenset[int]:
    """The chord's pitch classes nearest `ref` (every one at the least distance)."""
    dist = {c: min((c - ref.midi) % PITCH_CLASSES, (ref.midi - c) % PITCH_CLASSES) for c in chord}
    return frozenset(c for c, d in dist.items() if d == min(dist.values()))


def _near(c: Counter[str], name: str, o: Opening, ref: Opening | None, *, last: bool) -> None:
    if not o.chord or ref is None:
        return
    c[f"{name}_n"] += 1
    c[f"{name}_hit"] += int(o.first.midi % PITCH_CLASSES in nearest(o.chord, ref.last if last else ref.first))


def _perfect(c: Counter[str], prev: Opening | None, o: Opening) -> None:
    if prev is None or prev.bass_midi is None or o.bass_midi is None:
        return
    similar = (o.first.midi - prev.first.midi) * (o.bass_midi - prev.bass_midi) > 0
    was, now = prev.over_bass == PERFECT, o.over_bass == PERFECT
    c.update({"bass_pairs": 1, "bass_pairs_perfect_similar": int(now and similar), "perfect_prev": int(was),
              "perfect_prev_perfect": int(was and now), "perfect_prev_perfect_similar": int(was and now and similar)})


def bar_counts(m: FmMovement, windows: Sequence[ChordWindow]) -> Counter[str]:
    """One movement's F2 counts, flat; `after:<prev>:<this>` keys are the member transitions."""
    ops, c = openings(m, windows), Counter()
    for bar, o in ops.items():
        fifth = o.member == "fifth" and (o.first.midi - o.root) % PITCH_CLASSES == _PERFECT_FIFTH
        c.update({"bars": 1, f"member_{o.member}": 1, "fifth_perfect": int(fifth), f"bass_{o.over_bass}": 1})
        prev = ops.get(bar - 1)
        _near(c, "near_last", o, prev, last=True)
        _near(c, "near_opening", o, prev, last=False)
        _near(c, "control_b4_last", o, ops.get(bar - CONTROL_BARS), last=True)
        c["pairs"] += int(prev is not None)
        if prev is not None and prev.member in MEMBERS and o.member in MEMBERS:
            c[f"after:{prev.member}:{o.member}"] += 1
        _perfect(c, prev, o)
    return c
