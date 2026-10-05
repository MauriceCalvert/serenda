"""The transform reader's pure matching logic (tools/fortspinnung/episode_transforms.py, design_fortspinnung.md S8.5.6):
a window that IS a transform of the source is found whole under that transform and not under another; a scale in equal
values is GENERIC and refused; the cell verbs keep the prefix / suffix shape the measurement relies on; the verdict
and tier rules."""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "fortspinnung"))
import bach_episodes as be  # noqa: E402
import episode_transforms as et  # noqa: E402
from common.domain import GestureCell  # noqa: E402
from planner.cell_transforms import drop_anchor, lift_rest, step_run, subdivide_cell  # noqa: E402

_WHITE = (0, 2, 4, 5, 7, 9, 11)   # C major's semitones by diatonic degree
_E, _S, _Q, _C, _M = Fraction(1, 8), Fraction(1, 16), Fraction(1, 8), Fraction(1, 4), Fraction(1, 2)
# The source: C4 G4 F4 E4 D4 E4 C4 C5 as diatonic positions, an uneven rhythm.
SRC_POS = (28, 32, 31, 30, 29, 30, 28, 35)
SRC_DUR = (_C, _Q, _Q, _S, _S, _Q, _C, _M)


def _line(pos: tuple[int, ...], durs: tuple[Fraction, ...], t0: Fraction = Fraction(3)) -> list[be.OpeningNote]:
    out, t = [], t0
    for p, d in zip(pos, durs):
        out.append(be.OpeningNote(onset=t, end=t + d, midi=12 * (p // 7 + 1) + _WHITE[p % 7], pos=p, value=d))
        t += d
    return out


def _window(notes: list[be.OpeningNote]) -> dict:
    return et.window_arrays(notes, np.ones(len(notes) - 1, dtype=bool))


def _source(pos: tuple[int, ...] = SRC_POS, durs: tuple[Fraction, ...] = SRC_DUR) -> dict:
    return {"subj": et.src_arrays(_line(pos, durs, Fraction(0)))}


def _verb_best(notes: list[be.OpeningNote], verb: str, src: dict | None = None) -> int:
    sources = src or _source()
    targets = {name: et.verb_targets(s) for name, s in sources.items()}
    return int(et.verb_lengths(_window(notes), targets)[:, et.VERBS.index(verb)].max())


def _classic_window(op: str, scale: Fraction) -> list[be.OpeningNote]:
    pos, durs = list(SRC_POS), list(SRC_DUR)
    if op in ("R", "RI"):
        pos, durs = pos[::-1], durs[::-1]
    if op in ("I", "RI"):
        pos = [2 * 33 - p for p in pos]
    return _line(tuple(pos), tuple(d * scale for d in durs))


class CheckClassicTransforms:
    def check_every_transform_is_found_whole(self) -> None:
        for ti, (op, _t, scale) in enumerate(et.TRANSFORMS):
            notes = _classic_window(op, Fraction(scale).limit_denominator(4))
            best = et.part_lengths(_window(notes), _source(), strict=True).max(axis=0)
            assert best[ti] == len(SRC_POS), (op, scale, best)

    def check_a_plain_statement_is_not_whole_under_inversion(self) -> None:
        best = et.part_lengths(_window(_classic_window("P", Fraction(1))), _source(), strict=True).max(axis=0)
        assert best[et.TRANSFORMS.index(("I", "x1", 1.0))] < len(SRC_POS)

    def check_a_scale_in_equal_values_is_generic(self) -> None:
        src = _source((28, 29, 30, 31, 32, 33), (_E,) * 6)
        best = et.part_lengths(_window(_line((40, 41, 42, 43, 44, 45), (_E,) * 6)), src, strict=True).max()
        assert best == 0


class CheckCellVerbs:
    def check_lift_rest_is_found_whole_and_plain_is_not(self) -> None:
        notes = _line((SRC_POS[0],) + tuple(p + 1 for p in SRC_POS[1:]), SRC_DUR)
        assert _verb_best(notes, "lift_rest") == len(SRC_POS)
        assert _verb_best(_line(SRC_POS, SRC_DUR), "lift_rest") < len(SRC_POS)

    def check_drop_anchor_is_found_whole(self) -> None:
        notes = _line((SRC_POS[0] - 1,) + tuple(p + 1 for p in SRC_POS[1:]), SRC_DUR)
        assert _verb_best(notes, "drop_anchor") == len(SRC_POS)

    def check_step_run_keeps_the_source_rhythm(self) -> None:
        down = tuple(40 - i for i in range(len(SRC_POS)))
        assert _verb_best(_line(down, SRC_DUR), "step_run") == len(SRC_POS)
        assert _verb_best(_line(down, (_E,) * len(SRC_POS)), "step_run") == 0   # another rhythm, and generic

    def check_subdivide_splits_the_last_note(self) -> None:
        # the cell C G F E D E C (its last note a crotchet), C split into a quaver pair with a passing D
        notes = _line(SRC_POS[:7] + (SRC_POS[6] + 1,), SRC_DUR[:6] + (_Q, _Q))
        assert _verb_best(notes, "subdivide") == len(notes)
        # a semiquaver cannot split (can_subdivide's 1/16 floor): C G F E split into 1/32s is refused
        assert _verb_best(_line(SRC_POS[:4] + (SRC_POS[3] + 1,), SRC_DUR[:3] + (Fraction(1, 32),) * 2),
                          "subdivide") == 0

    def check_the_verbs_keep_the_prefix_and_suffix_shapes_the_reader_relies_on(self) -> None:
        cell = GestureCell(intervals=(4, -1, -1, -1, 1, -2, 7), durations=SRC_DUR)
        for k in range(2, len(cell.intervals) + 1):
            head = GestureCell(intervals=cell.intervals[:k], durations=cell.durations[:k + 1])
            for verb in (lift_rest, drop_anchor):
                assert verb(cell=head).intervals == verb(cell=cell).intervals[:k]
            assert step_run(cell=head, direction=-1).intervals == step_run(cell=cell, direction=-1).intervals[:k]
        tail = GestureCell(intervals=cell.intervals[3:6], durations=cell.durations[3:7])
        whole = GestureCell(intervals=cell.intervals[:6], durations=cell.durations[:7])
        split_tail, split_whole = subdivide_cell(cell=tail, direction=1), subdivide_cell(cell=whole, direction=1)
        assert split_tail.intervals == split_whole.intervals[3:]
        assert split_tail.durations == split_whole.durations[3:]


class CheckVerdict:
    def check_beyond_needs_every_guard(self) -> None:
        assert et.verdict(0.03, 0.01, 0.01, 1.2, 2.0, 4) == "beyond"
        assert et.verdict(0.014, 0.01, 0.01, 1.2, 2.0, 4) == "at"      # E 1.4 is not clear of chance
        assert et.verdict(0.03, 0.01, 0.01, 3.5, 2.0, 4) == "at"       # chance itself reached E 3.5
        assert et.verdict(0.03, 0.01, 0.01, 1.2, 0.8, 4) == "at"       # one movement carries it
        assert et.verdict(0.03, 0.01, 0.01, 1.2, None, 4) == "at"
        assert et.verdict(0.03, 0.01, 0.01, 1.2, 2.0, 2) == "at"       # two movements are a trace

    def check_below_needs_own_under_both_nulls(self) -> None:
        assert et.verdict(0.005, 0.01, 0.02, 1.2, 0.1, 0) == "below"
        assert et.verdict(0.012, 0.01, 0.02, 1.2, 0.1, 0) == "at"      # E 0.6 but above the shuffle null
        assert et.verdict(0.0, 0.0, 0.0, 0.0, None, 0) == "at"          # no evidence either way

    def check_tiers(self) -> None:
        assert et.tier_of("P", "at")[0] == 0
        assert et.tier_of("I", "beyond")[0] == 1
        assert et.tier_of("D", "below")[0] == 2
        assert [et.tier_of(v, "beyond")[0] for v in ("R", "RI", "augmentation")] == [3, 3, 3]
        assert [et.tier_of("subdivide", m)[0] for m in ("beyond", "at", "below")] == [1, 3, 2]
