"""A1 candidacy fixtures: what sustains an excursion (S3.3).

The invention-opening regression: ONE note a semitone past the dead-band
followed by bars of middle-register hovering is ledger-line writing on the
home staff -- never a clef event. Only firmly-far notes sustain a candidate
run; a dead-band note ends candidacy unless it bridges two far notes.
"""

from fractions import Fraction

from common.testing.dto_builders import a_brief, a_grid, a_note, a_scoring, a_slot
from tests.formed_scoring import formed
from output.score_source import build_score_source
from output.staff_layout import config_for, resolve_layout

_f = Fraction


def _resolve(notes, *, total_bars=3):
    scoring = formed(a_scoring(), formation="keyboard_2")
    stream, header = build_score_source(
        notes=notes, grid=a_grid(slots=(a_slot(start=_f(0), end=_f(64)),)),
        brief=a_brief(), scoring=scoring, total_bars=total_bars, tempo_bpm=96,
    )
    config = config_for(scoring)
    return stream, resolve_layout(notes=stream, header=header, config=config, planned_homes=None).tags


class CheckExcursionCandidacy:
    def check_one_low_note_with_hovering_tail_stays_home(self) -> None:
        # The invention bar-1 shape: G3 for a sixteenth, then two bars
        # hovering around middle C. RH stays treble throughout.
        notes = [
            a_note(pitch=60, onset=_f(0), duration=_f(1, 2), voice=0, degree=1),
            a_note(pitch=55, onset=_f(3, 4), duration=_f(1, 16), voice=0, degree=5),
            a_note(pitch=57, onset=_f(13, 16), duration=_f(1, 16), voice=0, degree=6),
            a_note(pitch=59, onset=_f(7, 8), duration=_f(1, 8), voice=0, degree=7),
            a_note(pitch=60, onset=_f(1), duration=_f(1), voice=0, degree=1),
            a_note(pitch=62, onset=_f(2), duration=_f(1), voice=0, degree=2),
        ]
        stream, tags = _resolve(notes)
        v0 = [(n, t) for n, t in zip(stream, tags) if n.voice == 0]
        assert all(t.staff_index == 1 for _, t in v0), (
            "a lone dip past the dead-band must not migrate the line"
        )
        assert all(t.clef_here is None for _, t in v0), (
            "no clef event for ledger-line writing (the bar-1 REJECT)"
        )

    def check_deadband_dip_inside_a_real_excursion_bridges(self) -> None:
        # LH sustains a genuinely high run with one dead-band dip inside:
        # one excursion, the dip migrates with it.
        low = [a_note(pitch=48, onset=_f(0), duration=_f(1, 4), voice=1, degree=1)]
        highs = [
            a_note(pitch=p, onset=_f(1, 4) + _f(k, 16), duration=_f(1, 16),
                   voice=1, degree=d)
            for k, (p, d) in enumerate(zip(
                [67, 69, 71, 72, 62, 71, 69, 67, 69, 71],
                [5, 6, 7, 1, 2, 7, 6, 5, 6, 7],
            ))
        ]
        stream, tags = _resolve(low + highs, total_bars=1)
        run = [(n, t) for n, t in zip(stream, tags)
               if n.voice == 1 and not n.is_rest and n.onset >= _f(1, 4)]
        assert all(t.staff_index == 1 for _, t in run), (
            "a dead-band dip inside a sustained excursion bridges it"
        )

    def check_single_sustained_note_stays_home(self) -> None:
        # The invention bar-20 shape: ONE half-note F4 in the LH, a semitone
        # past the dead band. Duration alone is not a passage: no clef event,
        # two ledger lines on the bass staff instead.
        notes = [
            a_note(pitch=48, onset=_f(0), duration=_f(1, 2), voice=1, degree=1),
            a_note(pitch=65, onset=_f(1, 2), duration=_f(1, 2), voice=1, degree=4),
            a_note(pitch=48, onset=_f(1), duration=_f(1, 2), voice=1, degree=1),
        ]
        stream, tags = _resolve(notes)
        v1 = [(n, t) for n, t in zip(stream, tags) if n.voice == 1 and not n.is_rest]
        assert all(t.staff_index == 2 for _, t in v1)
        assert all(t.clef_here is None for _, t in v1), (
            "a clef event for ONE note is the horrible switch (REJECT)"
        )

    def check_two_short_far_visits_split_by_hovering_stay_home(self) -> None:
        # A bass-anchored voice makes two brief high visits separated by a
        # HALF NOTE in the dead band: the hover is the line settling home,
        # never a bridge -- both visits absorb to ledger lines.
        notes = [
            a_note(pitch=48, onset=_f(0), duration=_f(1), voice=1, degree=1),
            a_note(pitch=67, onset=_f(1), duration=_f(1, 4), voice=1, degree=5),
            a_note(pitch=60, onset=_f(5, 4), duration=_f(1, 2), voice=1, degree=1),
            a_note(pitch=67, onset=_f(7, 4), duration=_f(1, 4), voice=1, degree=5),
            a_note(pitch=48, onset=_f(2), duration=_f(1), voice=1, degree=1),
        ]
        stream, tags = _resolve(notes, total_bars=3)
        v1 = [(n, t) for n, t in zip(stream, tags) if n.voice == 1 and not n.is_rest]
        assert all(t.staff_index == 2 for _, t in v1), (
            "hovering between two brief visits must not weld them into a dwell"
        )
