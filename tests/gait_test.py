"""Tests for the periodic gait surface (the minuet's tune + accompaniment,
M2 Probe 2b). See src/gait/renderer.py and
docs/Tier3_Design/periodic_probe.md."""

from fractions import Fraction

import pytest

from driver import compose
from gait.renderer import (
    _attacks_all_strong_beats,
    _gait_bass_pos,
    _gait_motif,
    _seam_bass_position,
    _strong_beat_offsets,
)


def _minuet(seed: int = 3331, home_key: str = "C"):
    return compose(
        brief_dict={"genre": "minuet", "seed": seed, "home_key": home_key},
        output_dir=None,
        trace=False,
        humanise_profile=None,  # the .note is mechanical; humanisation is render-only
    )


def _melody_signature(result) -> list[tuple]:
    """The upper (melody) voice as (onset, pitch, duration) — the perceptible
    tune, independent of the bass."""
    mel: int = min(n.voice for n in result.notes)
    return [
        (n.onset, n.pitch, n.duration)
        for n in sorted(result.notes, key=lambda n: (n.onset, n.voice))
        if n.voice == mel
    ]


@pytest.mark.xfail(
    reason="the OPENING tonic is now rooted (finding 0315 landed). The residual is the "
           "bar-16 final V: the cadence STAMP resolves V->I a half-bar before the grid's "
           "V slot -- the cadence grid/template misalignment, finding 0310. Remove this "
           "xfail when 0310 lands. chord_not_stated is separately excepted below.",
    strict=True,
)
def check_minuet_gait_renders_fault_clean() -> None:
    """The gait produces a hard-fault-free minuet. This also validates the
    consonance invariant: before the bass was made to pick a consonant tone
    below the melody, strong-beat fourths/tritones were logged as
    unprepared_dissonance faults (7 of them on this very seed).

    `chord_not_stated` is EXCEPTED (operator ruling 2026-08-23, exactly as
    canon_invariant_test already does): a two-voice gait cannot voice a full triad, so a
    planned third/fifth that never sounds is idiomatic, not a fault -- the harmonic-fabric
    fault the operator ruled must not be driven to zero. The residual is `unrooted_arrival`
    (finding 0315), which the xfail above tracks."""
    r = _minuet()
    errors = [f for f in r.faults
              if f.severity == "error" and f.kind != "chord_not_stated"]
    assert errors == [], f"minuet gait must be hard-fault clean, got {errors}"
    dissonances = [f for f in r.faults if f.kind == "unprepared_dissonance"]
    assert dissonances == [], (
        f"the gait bass must stay consonant below the melody on strong beats; "
        f"got {dissonances}"
    )
    assert len(r.notes) > 0


def check_minuet_gait_is_deterministic() -> None:
    """A005: the engraved gait is byte-reproducible (no realisation RNG)."""
    a = _minuet()
    b = _minuet()
    assert [(n.onset, n.pitch, n.duration, n.voice) for n in a.notes] == [
        (n.onset, n.pitch, n.duration, n.voice) for n in b.notes
    ]


def check_minuet_is_triple_metre() -> None:
    """The gait is the dance's identity proper — triple time (Probe 2)."""
    from brief.brief_resolver import resolve
    from driver import AFFECTS_DIR, GENRES_DIR

    brief = resolve(
        genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
        brief={"genre": "minuet", "seed": 3331, "home_key": "C"},
    )
    assert brief.metre == (3, 4)


def check_minuet_melody_varies_by_seed() -> None:
    """Seed-driven melodic variety (M2 follow-up): the same key under different
    seeds yields different tunes — the minuet is no longer one fixed melody per
    key. Falsifiable: when the gait was deterministic-from-context these
    signatures were identical."""
    sigs = {s: tuple(_melody_signature(_minuet(seed=s))) for s in (13, 42, 3331)}
    assert len(set(sigs.values())) == len(sigs), (
        "minuets on different seeds must differ; got duplicate melodies "
        f"across seeds {list(sigs)}"
    )


def check_minuet_harmony_varies_by_seed() -> None:
    """Harmonic-variety lever: the per-phrase root-degree progression is drawn
    from GAIT_PROGRESSION_CYCLES by seed, so two minuets in the same key differ
    in HARMONY, not only in the melodic surface (the operator's 'same harmonic
    model' verdict). Falsifiable: when the progression was the fixed descending
    fifths these were identical across seeds."""
    progs = {
        s: tuple(tuple(fg.progression) for fg in
                 sorted(_minuet(seed=s).plan.figurations, key=lambda f: f.start_bar))
        for s in (1, 5, 10)
    }
    assert len(set(progs.values())) > 1, (
        f"minuet harmony must vary by seed; got one progression across "
        f"seeds {list(progs)}"
    )


def check_minuet_melody_is_seed_stable() -> None:
    """A005: the variety is planner-drawn and replayed, so the SAME seed always
    yields the SAME tune (a different render of the same piece is not a
    different composition)."""
    assert _melody_signature(_minuet(seed=42)) == _melody_signature(_minuet(seed=42))


@pytest.mark.xfail(
    reason="the OPENING tonic is now rooted (finding 0315 landed). The residual across "
           "seeds is the bar-16 final V cadence grid/template half-bar misalignment "
           "(finding 0310). Remove this xfail when 0310 lands. chord_not_stated is "
           "separately excepted below.",
    strict=True,
)
def check_minuet_gait_clean_across_seeds() -> None:
    """Every seed-drawn variant maps onto legal cells: across a seed sweep the
    gait stays hard-fault clean and consonant. This is the guarantee behind the
    'no illegal variant' claim — the rank indexes modulo the candidate count, so
    there is no draw that produces an unrenderable tune.

    `chord_not_stated` EXCEPTED (operator ruling 2026-08-23, as canon does): two-voice gait
    cannot voice a full triad. The residual is `unrooted_arrival` (finding 0315, xfail above)."""
    for seed in (1, 7, 13, 42, 99, 256, 3331):
        r = _minuet(seed=seed)
        errors = [f for f in r.faults
                  if f.severity == "error" and f.kind != "chord_not_stated"]
        assert errors == [], f"minuet seed {seed} must be hard-fault clean, got {errors}"


def check_gait_motif_rank_selects_distinct_cells() -> None:
    """The motif rank picks among the ranked candidate cells: rank 0 is the
    canonical (most-varied) statement cell, and at least one other rank selects a
    different cell — the rhythmic lever behind the per-seed variety. Falsifiable:
    if _gait_motif ignored the rank, every rank would return the same cell."""
    metre = (3, 4)
    bar_length = Fraction(3, 4)
    cells = {
        r: tuple(_gait_motif(bar_length=bar_length, metre=metre, motif_rank=r)[0])
        for r in range(6)
    }
    assert len(set(cells.values())) > 1, (
        "the motif rank must reach more than one statement cell; got a single "
        f"cell across ranks: {set(cells.values())}"
    )


def check_minuet_phrase_rhythm_has_internal_contrast() -> None:
    """Rhythmic-architecture lever: a contrasting rhythm plan arranges a primary
    and a secondary cell across the phrase, so the bars are not one repeated
    rhythm. Falsifiable: the all-primary plan (rank 0) yields one bar rhythm
    (plus the cadence cell); a contrasting plan yields more."""
    from common.domain import GaitVariant
    from gait.renderer import _phrase_rhythm, _statement_candidates

    bl = Fraction(3, 4)
    metre = (3, 4)
    assert len(_statement_candidates(bl, metre)) >= 2  # variety needs alternatives

    def distinct_nonfinal(plan_rank: int) -> int:
        v = GaitVariant(
            motif_rank=0, secondary_rank=1, rhythm_plan_rank=plan_rank,
            cadence_rank=0, peak_fraction=Fraction(1, 2), peak_steps=4,
        )
        rows = _phrase_rhythm(bl, metre, v, 6)
        return len({tuple(r) for r in rows[:-1]})  # exclude the cadence bar

    assert distinct_nonfinal(0) == 1, "the all-primary plan must repeat one cell"
    assert distinct_nonfinal(2) > 1, "an ABAB plan must give bar-to-bar contrast"


def check_gait_motif_attacks_every_strong_beat() -> None:
    """Both motif cells strike every strong beat, so the dance pulse is felt
    and each strong beat carries a freshly-struck chord tone (no passing tone
    sustains across a strong beat to clash with the bass). Falsifiable: a cell
    that skipped a strong beat fails the check below."""
    metre = (3, 4)
    bar_length = Fraction(3, 4)
    statement, cadence = _gait_motif(bar_length=bar_length, metre=metre)
    strong = _strong_beat_offsets(bar_length=bar_length, metre=metre)
    assert strong == [Fraction(0), Fraction(1, 2)]  # beats 1 and 3 of a 3/4 bar
    assert _attacks_all_strong_beats(statement, strong)
    assert _attacks_all_strong_beats(cadence, strong)
    # The falsifier: a cell that attacks only the downbeat must be rejected.
    assert not _attacks_all_strong_beats([bar_length], strong)


# --- No-fallback hard-stops (L021, #0278 model): a degrade-free bass raises
# rather than emitting a parallel/dissonant/non-chord-tone bass. Each fixture is
# one the OLD fallback silently accepted and the raise must now reject. ---

def check_gait_bass_raises_when_no_consonant_tone_fits() -> None:
    """When the instrument floor sits at or above the melody, no chord tone can
    sound consonantly below it. The former `_gait_bass_fallback` degraded here;
    the fix hard-stops. Falsifiable: a surviving fallback would return an int."""
    with pytest.raises(AssertionError):
        _gait_bass_pos(
            prev_pos=40, prev_bass_midi=40, prev_mel_midi=60,
            mel_midi=60, bass_base_pos=60,
            inst_low=61, inst_high=80,      # floor above the melody: nothing fits
            seam_mel_midi=None, pos_midi=lambda pos: pos,
        )


def check_seam_bass_raises_when_only_perfect_tone_fits() -> None:
    """The only chord tone below the seam melody is a perfect octave (root-only
    chord, one octave down). The former code returned it (a parallel-perfect
    hazard into the cadence); the fix hard-stops. Falsifiable: a surviving
    fallback would return position 0."""
    with pytest.raises(AssertionError):
        _seam_bass_position(
            mel_pos=7, chord_degrees=frozenset({1}),  # only degree 1 -> only p=0, an octave
            near=0, pl_low=0, pl_high=7,
        )


def check_seam_bass_returns_the_imperfect_tone_when_one_fits() -> None:
    """The positive case: with a full triad an imperfect chord tone (a sixth)
    sits below the seam melody and is returned, no raise."""
    got: int = _seam_bass_position(
        mel_pos=7, chord_degrees=frozenset({1, 3, 5}),
        near=2, pl_low=0, pl_high=7,
    )
    assert got == 2 and (7 - got) % 7 == 5  # a sixth below the melody


# --- Structural-opening rooting (finding 0315): the piece's first sonority must
# plant the ROOT, not an imperfect inversion. `require_root` narrows the opening
# bass to the root and raises rather than seating a third/fifth. ---

def check_opening_bass_requires_the_root() -> None:
    """require_root narrows the opening bass to the chord ROOT (offset 0). Here
    two consonant roots sit below the melody (positions 44, 51); the nearest to
    the bass target (52) is returned, and it is a root (offset 0 from the chord
    base). Falsifiable: a third/fifth (non-zero offset) would fail the check."""
    got: int = _gait_bass_pos(
        prev_pos=None, prev_bass_midi=None, prev_mel_midi=None,
        mel_midi=71, bass_base_pos=65,
        inst_low=40, inst_high=80,
        seam_mel_midi=None, pos_midi=lambda pos: pos,
        require_root=True,
    )
    assert (got - 65) % 7 == 0, (  # a root position: offset 0 from the chord base
        f"the opening bass must be the chord root; got position {got} "
        f"(offset {(got - 65) % 7} from the chord base)"
    )


def check_opening_bass_raises_when_only_a_non_root_tone_fits() -> None:
    """The falsifier: in a narrow register the only chord tone below the melody is
    a third (position 67, a major third under mel 71); the root (position 65) is a
    tritone and dissonant. Off the opening the renderer would seat that third; at
    the opening `require_root` must instead HARD-STOP (finding 0315: an inverted
    first sonority is the very fault to prevent), never degrade to an inversion."""
    with pytest.raises(AssertionError):
        _gait_bass_pos(
            prev_pos=None, prev_bass_midi=None, prev_mel_midi=None,
            mel_midi=71, bass_base_pos=65,
            inst_low=60, inst_high=70,   # only the third (67) fits; the root (65) is a tritone
            seam_mel_midi=None, pos_midi=lambda pos: pos,
            require_root=True,
        )
    # ...and WITHOUT require_root the same call seats a NON-root chord tone (no
    # raise): the rooting is the ONLY thing that rejects it, so the two paths
    # genuinely differ (here the consonant fifth at position 62 is returned).
    got: int = _gait_bass_pos(
        prev_pos=None, prev_bass_midi=None, prev_mel_midi=None,
        mel_midi=71, bass_base_pos=65,
        inst_low=60, inst_high=70,
        seam_mel_midi=None, pos_midi=lambda pos: pos,
    )
    assert (got - 65) % 7 != 0, (  # a non-root inversion the opening must NOT seat
        f"without require_root a non-root tone is seated; got root-position {got}"
    )


def check_gait_opening_plants_the_root() -> None:
    """End-to-end (finding 0315): the piece's first sonority is a structural
    arrival and plants the chord ROOT in the bass. Before the fix the gait forced
    the opening vertical imperfect -- a seam-parallel dodge that does not apply at
    the true opening (no preceding stamp) -- seating the third/fifth and firing an
    `unrooted_arrival` at bar 1. Falsifiable: the pre-fix opening was inverted
    (seed 3331 opened C5 over an E3 bass). Scoped to onset 0, so it isolates the
    opening from the separate bar-16 cadence-grid residual."""
    r = _minuet(seed=3331, home_key="C")
    at_onset = [n for n in r.notes if n.onset == 0]
    assert at_onset, "the minuet must sound something at onset 0"
    low = min(at_onset, key=lambda n: n.pitch)
    assert low.pitch % 12 == 0, (  # C major tonic root pitch-class = 0
        f"the opening bass must plant the tonic root C (pc 0); got pc {low.pitch % 12}"
    )
    opening_unrooted = [
        f for f in r.faults if f.kind == "unrooted_arrival" and f.onset == 0
    ]
    assert opening_unrooted == [], (
        f"the opening must be a rooted arrival; got {opening_unrooted}"
    )
