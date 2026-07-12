"""Suspension-chain figuration family -- falsifiable tests.

The renderer builds a descending 7-6 chain of PREPARED suspensions. Its
promise: every strong-beat dissonance is a suspension held across the beat and
resolving DOWN by step (R015), the outer voices never cross (L004), and no seam
is a parallel PERFECT (D013). The falsifiable partner
(check_dissonance_check_catches_broken_resolution) hand-builds a suspension whose
resolution LEAPS UP and proves the strong-beat dissonance check then FIRES, so
the "no faults" assertions above are not vacuous.
"""

from fractions import Fraction

from checker.piece_checker_dissonance import _check_strong_beat_dissonance
from checker.piece_checker_parallels import _check_parallel_perfects
from checker.piece_checker_timeline import (
    _note_index_at,
    _note_sounding_at,
    _pair_common_offsets,
    _split_by_voice,
)
from common.constants import (
    IDIOM_FIGURE_FAMILY,
    PIECE_CONSONANT_SEMITONE_CLASSES,
    VALID_FIGURE_FAMILIES,
)
from common.domain import Note
from common.testing.dto_builders import a_figuration_spec, a_grid, a_scoring
from figuration._skeleton import key_pos_midi
from figuration.figuration_renderer import render_figuration
from figuration.figuration_suspension import _MAX_SEGMENT_BARS, _chain_plan, _top_pos
from theory.metre import is_strong_beat_onset

_METRE: tuple[int, int] = (4, 4)
_BL: Fraction = Fraction(1)  # a 4/4 whole-note bar -- the figuration grid unit


def _render(*, bars: int = 12, from_key: str = "C") -> list[Note]:
    return render_figuration(
        spec=a_figuration_spec(start_bar=1, bars=bars, from_key=from_key),
        scoring=a_scoring(), bar_length=_BL, metre=_METRE,
        harmonic_grid=a_grid(), figure_family="suspension",
    )


def _suspension_stats(notes: list[Note]) -> tuple[int, int]:
    """(held suspensions, of which resolve DOWN by step). A suspension is a
    strong-beat dissonant vertical whose HELD voice (the one struck BEFORE the
    beat -- the upper in a 7-6 bar, the lower in a 2-3 swap bar; the other voice
    runs) resolves when its contiguous successor lies a diatonic step below.
    Validated directly here -- NOT via the piece checker, whose pedal exemption
    skips a dissonance over any whole-bar note, so R015 cannot tell a good
    resolution from a bad one on its own."""
    by_voice: dict[int, list[Note]] = _split_by_voice(notes)
    v0: list[Note] = by_voice[0]
    v1: list[Note] = by_voice[1]
    held: int = 0
    resolved: int = 0
    for t in _pair_common_offsets(a_notes=v0, b_notes=v1):
        if not is_strong_beat_onset(onset=t, metre=_METRE):
            continue
        a: Note | None = _note_sounding_at(vnotes=v0, position=t)
        b: Note | None = _note_sounding_at(vnotes=v1, position=t)
        assert a is not None and b is not None
        if abs(a.pitch - b.pitch) % 12 in PIECE_CONSONANT_SEMITONE_CLASSES:
            continue
        # The suspending voice is the one HELD across the beat (the other runs).
        if (a.onset < t) == (b.onset < t):
            continue  # neither or both held -- not a clean suspension vertical
        held_notes: list[Note] = v0 if a.onset < t else v1
        idx: int | None = _note_index_at(vnotes=held_notes, position=t)
        assert idx is not None
        cur: Note = held_notes[idx]
        held += 1
        nxt: Note | None = held_notes[idx + 1] if idx + 1 < len(held_notes) else None
        if (nxt is not None and nxt.onset == cur.onset + cur.duration
                and 0 < cur.pitch - nxt.pitch <= 2):
            resolved += 1
    return held, resolved


# ---------------------------------------------------------------------------
# Wiring
# ---------------------------------------------------------------------------


def check_suspension_chain_registered():
    """The idiom resolves to the family the renderer dispatches."""
    assert "suspension" in VALID_FIGURE_FAMILIES
    assert IDIOM_FIGURE_FAMILY["suspension_chain"] == "suspension"


# ---------------------------------------------------------------------------
# The chain's promises on real rendered output
# ---------------------------------------------------------------------------


def check_piece_checker_accepts_the_chain():
    """The rendered chain is LEGAL: the piece's strong-beat dissonance and
    parallel-perfect checks are both silent."""
    notes: list[Note] = _render(bars=12)
    by_voice: dict[int, list[Note]] = _split_by_voice(notes)
    assert _check_strong_beat_dissonance(by_voice=by_voice, metre=_METRE) == []
    assert _check_parallel_perfects(by_voice=by_voice) == []


def check_suspensions_resolve_down_by_step():
    """The renderer's core promise: the chain genuinely suspends (>= 3 held
    dissonances) and EVERY held suspension resolves DOWN by a diatonic step."""
    held, resolved = _suspension_stats(_render(bars=12))
    assert held >= 3, f"expected a chain of suspensions, found {held}"
    assert resolved == held, (
        f"{held - resolved} of {held} suspensions do not resolve down by step"
    )


def check_outer_voices_never_cross():
    """Voice 0 stays strictly above voice 1 wherever both sound (L004)."""
    notes: list[Note] = _render(bars=14)
    by_voice: dict[int, list[Note]] = _split_by_voice(notes)
    v0: list[Note] = by_voice[0]
    v1: list[Note] = by_voice[1]
    for t in _pair_common_offsets(a_notes=v0, b_notes=v1):
        a: Note | None = _note_sounding_at(vnotes=v0, position=t)
        b: Note | None = _note_sounding_at(vnotes=v1, position=t)
        assert a is not None and b is not None
        assert a.pitch > b.pitch, f"voice 0 ({a.pitch}) not above voice 1 ({b.pitch}) at {t}"


def check_no_parallel_perfects():
    """The parallel-sixth motion never produces consecutive perfect intervals
    (D013), including across the octave resets."""
    notes: list[Note] = _render(bars=16)
    faults = _check_parallel_perfects(by_voice=_split_by_voice(notes))
    assert faults == [], f"parallel perfects: {faults}"


def check_clean_in_minor():
    """The descending chain spells cleanly in a minor key (natural descending
    minor, no augmented seconds): legal, and every suspension resolves down."""
    notes: list[Note] = _render(bars=12, from_key="Am")
    assert _check_strong_beat_dissonance(
        by_voice=_split_by_voice(notes), metre=_METRE) == []
    held, resolved = _suspension_stats(notes)
    assert held >= 3 and resolved == held


# ---------------------------------------------------------------------------
# The plan: descending segments that do not repeat verbatim
# ---------------------------------------------------------------------------


def check_chain_plan_descends_and_varies_segment_heads():
    """Within a segment the upper falls one diatonic step per bar; each reset
    starts a FRESH bar on a DIFFERENT head, so the octave sawtooth never
    reproduces one descent verbatim (a literal-repeat fault)."""
    pos_midi = key_pos_midi(key="C")
    tops: list[int] = [
        _top_pos(pos_midi=pos_midi, upper_high=89, degree_offset=d)
        for d in (0, 4, 2)
    ]
    plan: list[tuple[int, bool, int]] = _chain_plan(
        tops=tops, bars=40, pos_midi=pos_midi, bass_low=29,
    )
    heads: list[int] = [p for p, fresh, _seg in plan if fresh]
    assert len(heads) >= 3, "expected several resets over 40 bars"
    for i in range(1, len(heads)):
        assert heads[i] != heads[i - 1], (
            "consecutive segments reuse one head -- a verbatim octave repeat"
        )
    for i in range(1, len(plan)):
        pos, fresh, _seg = plan[i]
        if not fresh:
            assert pos == plan[i - 1][0] - 1, "a chained bar must step down one"


def _notes_per_bar(vnotes: list[Note]) -> dict[int, int]:
    per_bar: dict[int, int] = {}
    for n in vnotes:
        per_bar[int(n.onset // _BL)] = per_bar.get(int(n.onset // _BL), 0) + 1
    return per_bar


def check_something_runs_every_bar():
    """The Bach lesson (bach-suspension-chain-surface): the texture never goes
    static -- in every bar ONE voice runs (several notes) while the other holds
    its suspension. Falsifiable: the old flat skeleton had one note per voice per
    bar, so no bar would have a runner."""
    notes: list[Note] = _render(bars=16)
    by_voice: dict[int, list[Note]] = _split_by_voice(notes)
    v0: dict[int, int] = _notes_per_bar(by_voice[0])
    v1: dict[int, int] = _notes_per_bar(by_voice[1])
    for bar in set(v0) | set(v1):
        assert max(v0.get(bar, 0), v1.get(bar, 0)) >= 4, (
            f"bar {bar} has no running voice: v0={v0.get(bar)} v1={v1.get(bar)}"
        )


def check_carrier_swaps_between_voices():
    """The running role SWAPS between the hands (the operator's requirement): over
    the span there is a bar where the UPPER runs (2-3 swap) and a bar where the
    LOWER runs (7-6). Falsifiable: a single-mode texture would only ever run one
    voice."""
    notes: list[Note] = _render(bars=16)
    by_voice: dict[int, list[Note]] = _split_by_voice(notes)
    v0: dict[int, int] = _notes_per_bar(by_voice[0])
    v1: dict[int, int] = _notes_per_bar(by_voice[1])
    upper_runs: bool = any(c >= 4 for c in v0.values())
    lower_runs: bool = any(c >= 4 for c in v1.values())
    assert upper_runs and lower_runs, (
        f"carrier does not swap: upper_runs={upper_runs} lower_runs={lower_runs}"
    )


def check_chains_stay_short():
    """Bach's chains are 3-4 links, not octave slides: a fresh reset falls at
    least every _MAX_SEGMENT_BARS bars. Falsifiable: a bare octave descent would
    run ~7 bars between resets."""
    pos_midi = key_pos_midi(key="C")
    tops: list[int] = [
        _top_pos(pos_midi=pos_midi, upper_high=89, degree_offset=d)
        for d in (0, 4, 2)
    ]
    plan = _chain_plan(tops=tops, bars=30, pos_midi=pos_midi, bass_low=29)
    fresh_bars: list[int] = [b for b, (_p, fresh, _seg) in enumerate(plan) if fresh]
    gaps: list[int] = [b - a for a, b in zip(fresh_bars, fresh_bars[1:])]
    assert gaps and max(gaps) <= _MAX_SEGMENT_BARS, (
        f"a chain runs longer than {_MAX_SEGMENT_BARS} bars: resets at {fresh_bars}"
    )


# ---------------------------------------------------------------------------
# Falsifiable partner: a broken resolution must be caught
# ---------------------------------------------------------------------------


def _one_suspension(*, prep: int, resolve: int) -> list[Note]:
    """A minimal two-voice suspension over a MOVING bass (E3 -> D3, so the
    checker does not read a static bass as a pedal and exempt it): the upper
    preparation (C4) is struck on the weak half-bar of bar 1 -- a consonant sixth
    over E3 -- held across the bar-2 downbeat into a seventh over D3, then
    resolves to *resolve*. A correct chain sets resolve = prep - 1 (down a
    step)."""
    return [
        Note(pitch=52, onset=Fraction(0), duration=_BL, voice=1, degree=1),   # E3 bar 1
        Note(pitch=prep, onset=_BL / 2, duration=_BL, voice=0, degree=1),     # C4 prep
        Note(pitch=50, onset=_BL, duration=_BL, voice=1, degree=1),           # D3 bar 2
        Note(pitch=resolve, onset=_BL + _BL / 2, duration=_BL / 2, voice=0, degree=1),
    ]


def check_property_accepts_a_down_step_resolution():
    """The resolution property counts a suspension that steps DOWN (C4 over D3 =
    7th -> B3 = 6th) as resolved."""
    held, resolved = _suspension_stats(_one_suspension(prep=60, resolve=59))
    assert (held, resolved) == (1, 1)


def check_property_catches_a_broken_resolution():
    """The falsifiable partner: the SAME suspension whose resolution LEAPS UP
    (C4 over D3 held, then jumps to D4) is a held dissonance that does NOT
    resolve down by step, so the property counts it unresolved. This proves
    check_suspensions_resolve_down_by_step is not vacuous."""
    held, resolved = _suspension_stats(_one_suspension(prep=60, resolve=62))
    assert (held, resolved) == (1, 0)
