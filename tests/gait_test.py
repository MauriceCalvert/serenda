"""Tests for the periodic gait surface (the minuet's tune + accompaniment,
M2 Probe 2b). See src/gait/gait_renderer.py and
docs/Tier3_Design/periodic_probe.md (design doc retired at 6d27e2b8)."""

from fractions import Fraction

import pytest

from common.constants_texture import OWNER_SELECTOR_FOUNDATION
from common.seat_targets_load import load_seat_target_table
from driver import compose
from gait.gait_parts import SEAT_TARGETS
from gait.gait_renderer import (
    GaitBassBeat,
    _attacks_all_strong_beats,
    _gait_bass_candidates,
    _gait_bass_line,
    _gait_motif,
    _strong_beat_offsets,
)
from register.skeleton import key_pos_midi

# The gait bass's SEAT target (concert MIDI): the foundation's entry in the gait's shipped seat-target file, read
# by owner selector and never restated here (nvoice_parts.md S10.6 items 134-135; the K4 tests' precedent). It is
# every fixture beat's `target_midi`, the first beat's search target when no previous bass sounds.
_FOUNDATION_SEAT: int = dict(load_seat_target_table(name=SEAT_TARGETS).targets)[OWNER_SELECTOR_FOUNDATION]


def _beat(**over: object) -> GaitBassBeat:
    """A gait bass slot fixture, on the identity pos->midi frame unless *over*
    names another, its search target the foundation's shipped seat; *over*
    replaces any field."""
    fields: dict[str, object] = dict(
        onset=Fraction(0), duration=Fraction(1, 2), prev_mel_midi=None, mel_midi=60,
        bass_base_pos=60, target_midi=_FOUNDATION_SEAT, inst_low=40, inst_high=80, seam_mel_midi=None,
        pos_midi=lambda pos: pos, require_root=False,
    )
    fields.update(over)
    return GaitBassBeat(**fields)


def _minuet(seed: int = 3331, home_key: str = "C"):
    return compose(
        brief_dict={"genre": "minuet", "seed": seed, "home_key": home_key},
        output_dir=None,
        trace=False,
        humanise_profile=None,  # the .note is mechanical; humanisation is render-only
    )


def _melody_signature(result) -> list[tuple]:
    """The upper (melody) voice as (onset, pitch, duration) -- the perceptible
    tune, independent of the bass."""
    mel: int = min(n.voice for n in result.notes)
    return [
        (n.onset, n.pitch, n.duration)
        for n in sorted(result.notes, key=lambda n: (n.onset, n.voice))
        if n.voice == mel
    ]


def check_minuet_gait_renders_fault_clean() -> None:
    """The gait produces a hard-fault-free minuet. This also validates the
    consonance invariant: before the bass was made to pick a consonant tone
    below the melody, strong-beat fourths/tritones were logged as
    unprepared_dissonance faults (7 of them on this very seed).

    `chord_not_stated` AND `unrooted_arrival` are both warnings (operator ruling
    2026-08-26, "perfection is not reachable"), so neither gates: a two-voice gait cannot
    always voice a full triad or root every structural arrival. Filtering to error-severity
    faults leaves the list clean. (The old xfail here tracked the bar-16 `unrooted_arrival`
    as an error, findings 0315/0310 -- both now closed wontfix; the demotion made it pass.)"""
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
    """The gait is the dance's identity proper -- triple time (Probe 2)."""
    from brief.brief_resolver import resolve
    from driver import AFFECTS_DIR, GENRES_DIR

    brief = resolve(
        genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
        brief={"genre": "minuet", "seed": 3331, "home_key": "C"},
    )
    assert brief.metre == (3, 4)


def check_minuet_melody_varies_by_seed() -> None:
    """Seed-driven melodic variety (M2 follow-up): the same key under different
    seeds yields different tunes -- the minuet is no longer one fixed melody per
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


def check_minuet_gait_clean_across_seeds() -> None:
    """Every seed-drawn variant maps onto legal cells: across a seed sweep the
    gait stays hard-fault clean and consonant. This is the guarantee behind the
    'no illegal variant' claim -- the rank indexes modulo the candidate count, so
    there is no draw that produces an unrenderable tune.

    `chord_not_stated` and `unrooted_arrival` are both warnings (operator ruling 2026-08-26):
    a two-voice gait cannot always voice a full triad or root every arrival, and neither
    gates. The error-severity filter leaves the list clean across the sweep."""
    for seed in (1, 7, 13, 42, 99, 256, 3331):
        r = _minuet(seed=seed)
        errors = [f for f in r.faults
                  if f.severity == "error" and f.kind != "chord_not_stated"]
        assert errors == [], f"minuet seed {seed} must be hard-fault clean, got {errors}"


def check_gait_motif_rank_selects_distinct_cells() -> None:
    """The motif rank picks among the ranked candidate cells: rank 0 is the
    canonical (most-varied) statement cell, and at least one other rank selects a
    different cell -- the rhythmic lever behind the per-seed variety. Falsifiable:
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
    from gait.gait_renderer import _phrase_rhythm, _statement_candidates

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


def check_gait_motif_attacks_every_beat_of_the_bar() -> None:
    """Both motif cells strike every BEAT, so the dance pulse is felt and each beat carries a
    freshly-struck chord tone (no passing tone sustains across it to clash with the bass).

    The PULSE, not the metrical accent. A 3/4 bar accents its downbeat alone
    (`is_strong_beat_onset`); a dance steps on all three beats. The gait used to read the accent
    and get [1, 3] -- the pulse it wanted, but only because the accent was computed with a `% 2`
    alternation that wrongly marked beat 3 of a triple bar. Correcting the accent loosened the
    gait's melody until its bass had lines it could not harmonise, which is how the conflation
    surfaced. Falsifiable: a cell that skips a beat fails below."""
    metre = (3, 4)
    bar_length = Fraction(3, 4)
    statement, cadence = _gait_motif(bar_length=bar_length, metre=metre)
    strong = _strong_beat_offsets(bar_length=bar_length, metre=metre)
    assert strong == [Fraction(0), Fraction(1, 4), Fraction(1, 2)]  # all three beats of 3/4
    assert _attacks_all_strong_beats(statement, strong)
    assert _attacks_all_strong_beats(cadence, strong)
    # The falsifier: a cell that attacks only the downbeat must be rejected.
    assert not _attacks_all_strong_beats([bar_length], strong)


# --- No-fallback hard-stops (L021, #0278 model): a degrade-free bass raises
# rather than emitting a parallel/dissonant/non-chord-tone bass. Each fixture is
# one the OLD fallback silently accepted and the raise must now reject. ---

def check_gait_bass_raises_when_no_consonant_tone_fits() -> None:
    """When the instrument floor sits at or above the melody, no chord tone can
    sound consonantly below it, so no bass line exists. The former
    `_gait_bass_fallback` degraded here; the fix hard-stops. Falsifiable: a
    surviving fallback would return a line."""
    with pytest.raises(AssertionError):
        _gait_bass_line(beats=[_beat(
            prev_mel_midi=60, mel_midi=60, bass_base_pos=60,
            inst_low=61, inst_high=80,      # floor above the melody: nothing fits
        )])



def check_a_moving_bass_never_strikes_a_second_under_a_melody_note_that_leaps_on() -> None:
    """scarlatti_two_tunes.md S14 (C/1 bars 32 and 39): off the downbeat a moving bass may sound a dissonance under a
    melody note that steps on; under one that LEAPS on (a two-tune zigzag) a literal 2nd is the checker's
    unresolved_struck_second, an ERROR -- refused. Falsifiable: the 2nd C4 under D4 is offered while the melody steps."""
    weak: dict[str, object] = dict(mel_midi=62, bass_base_pos=60, prefer_motion=True, downbeat=False)
    assert 60 in _gait_bass_candidates(beat=_beat(**weak), prev_pos=None, prev_bass_midi=None)
    leaps: list[int] = _gait_bass_candidates(beat=_beat(**weak, mel_leaps_on=True), prev_pos=None, prev_bass_midi=None)
    assert leaps and not any(1 <= 62 - m <= 2 for m in leaps), leaps

# --- Structural-opening rooting (finding 0315): the piece's first sonority must
# plant the ROOT, not an imperfect inversion. `require_root` narrows the opening
# bass to the root and raises rather than seating a third/fifth. ---

def check_opening_bass_requires_the_root() -> None:
    """require_root narrows the opening bass to the chord ROOT (offset 0). Here
    two consonant roots sit below the melody (positions 44, 51); the nearest to
    the bass's seat target (`_FOUNDATION_SEAT`, the shipped foundation seat) is
    returned, and it is a root (offset 0 from the chord base). Falsifiable: a
    third/fifth (non-zero offset) would fail the check."""
    got: int = _gait_bass_line(beats=[_beat(
        mel_midi=71, bass_base_pos=65, inst_low=40, inst_high=80, require_root=True,
    )])[0]
    assert (got - 65) % 7 == 0, (  # a root position: offset 0 from the chord base
        f"the opening bass must be the chord root; got position {got} "
        f"(offset {(got - 65) % 7} from the chord base)"
    )


def check_the_first_bass_is_seated_nearest_the_beats_own_target() -> None:
    """The bass search reads its first-beat target off the BEAT (`GaitBassBeat.target_midi`: the bass part's seat
    from the gait's seat-target file, nvoice_parts.md S10.6 item 135), not a constant. The two consonant roots of
    the fixture above sit below the melody (positions 44, 51 under 71): the shipped seat takes the one nearest it,
    and a target an octave lower takes the other. Falsifiable: a search that ignored `target_midi` returns the same
    root for both."""
    roots: tuple[int, int] = (44, 51)
    slot: dict[str, object] = dict(mel_midi=71, bass_base_pos=65, inst_low=40, inst_high=80, require_root=True)
    wants: list[int] = []
    for target in (_FOUNDATION_SEAT, _FOUNDATION_SEAT - 12):
        got: int = _gait_bass_line(beats=[_beat(**slot, target_midi=target)])[0]
        want: int = min(roots, key=lambda p: abs(p - target))
        assert got == want, f"target {target}: the first bass must be the root nearest it, {want}; got {got}"
        wants.append(want)
    assert wants[0] != wants[1], "the fixture must put the two targets nearest DIFFERENT roots, or it proves nothing"


def check_opening_bass_raises_when_only_a_non_root_tone_fits() -> None:
    """The falsifier: in a narrow register the only chord tone below the melody is
    a third (position 67, a major third under mel 71); the root (position 65) is a
    tritone and dissonant. Off the opening the renderer would seat that third; at
    the opening `require_root` must instead HARD-STOP (finding 0315: an inverted
    first sonority is the very fault to prevent), never degrade to an inversion."""
    with pytest.raises(AssertionError, match=r"a ROOTED beat \(the piece's first sonority.*must plant the root"):
        _gait_bass_line(beats=[_beat(
            mel_midi=71, bass_base_pos=65,
            inst_low=60, inst_high=70,   # only the third (67) fits; the root (65) is a tritone
            require_root=True,
        )])
    # ...and WITHOUT require_root the same slot seats a NON-root chord tone (no
    # raise): the rooting is the ONLY thing that rejects it, so the two paths
    # genuinely differ (here the consonant fifth at position 62 is returned).
    got: int = _gait_bass_line(beats=[_beat(
        mel_midi=71, bass_base_pos=65, inst_low=60, inst_high=70,
    )])[0]
    assert (got - 65) % 7 != 0, (  # a non-root inversion the opening must NOT seat
        f"without require_root a non-root tone is seated; got root-position {got}"
    )


# --- One bass LINE per span (finding 0362): the preference-first legal line with a
# complete lookahead, so no strong beat takes a bass that strands a later one. ---

_C_MAJOR = key_pos_midi(key="C")
# Diatonic positions in the C-major frame (position 14 = C2 = MIDI 36).
_C_ROOT_BASE: int = 21   # the I chord's root base, C3
_G_ROOT_BASE: int = 25   # the V chord's root base, G3
_G1: int = 11            # MIDI 31
_C2: int = 14            # MIDI 36
_E2: int = 16            # MIDI 40
_C3: int = 21            # MIDI 48
_HARPSICHORD_FLOOR: int = 29   # F1: E1 (28) is off the compass


def _dead_end_span(*, seam: int | None) -> list[GaitBassBeat]:
    """The #0362 shape. V under D5 with the bass compass capped so only the G1 root
    (and inversions) fit, then I under C5, then I under E5 whose bar closes on the
    seam note *seam*. From G1 the preferred bass under C5 is C2 (root, nearest);
    with the seam C5 set, beat 3 then has no admissible bass -- C is perfect under
    the seam, E rises in octaves with the melody (E1 is off the compass), G is a
    fourth under the seam -- while C3 on beat 2 leaves E2 legal on beat 3."""
    return [
        _beat(onset=Fraction(0), mel_midi=74, bass_base_pos=_G_ROOT_BASE,
              inst_low=_HARPSICHORD_FLOOR, inst_high=40, pos_midi=_C_MAJOR),
        _beat(onset=Fraction(1, 2), prev_mel_midi=74, mel_midi=72, bass_base_pos=_C_ROOT_BASE,
              inst_low=_HARPSICHORD_FLOOR, inst_high=65, pos_midi=_C_MAJOR),
        _beat(onset=Fraction(1), prev_mel_midi=72, mel_midi=76, bass_base_pos=_C_ROOT_BASE,
              inst_low=_HARPSICHORD_FLOOR, inst_high=65, seam_mel_midi=seam, pos_midi=_C_MAJOR),
    ]


def _one_beat_chain(beats: list[GaitBassBeat]) -> list[int] | None:
    """The per-beat choice threaded forward (each beat's first candidate after the
    previous choice) -- the search the line replaced; None where it dead-ends."""
    chain: list[int] = []
    for k, beat in enumerate(beats):
        prev: int | None = chain[-1] if chain else None
        prev_midi: int | None = None if prev is None else beats[k - 1].pos_midi(prev)
        cands: list[int] = _gait_bass_candidates(beat=beat, prev_pos=prev, prev_bass_midi=prev_midi)
        if not cands:
            return None
        chain.append(cands[0])
    return chain


def check_gait_bass_line_finds_the_line_a_one_beat_choice_strands() -> None:
    """Positive (#0362): the one-beat choice takes C2 under C5 and then has no bass
    for E5 over the C5 seam (the bourree C/2003, 2008, 2016 abort). A legal line
    exists -- C3, then E2 in contrary motion -- and the line search returns it.
    Falsifiable: the greedy per-beat search dead-ends on this very span."""
    beats: list[GaitBassBeat] = _dead_end_span(seam=72)
    assert _one_beat_chain(beats) is None, "the fixture must reproduce the one-beat dead end"
    assert _gait_bass_line(beats=beats) == [_G1, _C3, _E2]


def check_gait_bass_line_is_the_one_beat_choice_whenever_that_completes() -> None:
    """The blast-radius contract: when the per-beat choice completes, the line IS
    that choice, beat for beat, so only a span that used to abort changes. Here the
    same span without the seam lets C2 repeat under E5, and the line keeps it.
    Falsifiable: a line search ranking by any other criterion (total leap,
    register) would leave G1-C2-C2 for a different line on some such span."""
    beats: list[GaitBassBeat] = _dead_end_span(seam=None)
    chain: list[int] | None = _one_beat_chain(beats)
    assert chain == [_G1, _C2, _C2]
    assert _gait_bass_line(beats=beats) == chain


def check_gait_bass_line_raises_when_no_line_exists() -> None:
    """Must-reject: with the compass capped at 39, C2 is the only legal bass under C5,
    and from C2 the seam beat under E5 has none, so NO legal line exists. The search
    raises -- never a parallel, dissonant or perfect-at-the-seam bass -- and names
    the onset where every line dies and the bass that reached it (the cause, #0362)."""
    beats: list[GaitBassBeat] = [
        _beat(onset=Fraction(0), mel_midi=72, bass_base_pos=_C_ROOT_BASE,
              inst_low=_HARPSICHORD_FLOOR, inst_high=39, pos_midi=_C_MAJOR),
        _beat(onset=Fraction(1, 2), prev_mel_midi=72, mel_midi=76, bass_base_pos=_C_ROOT_BASE,
              inst_low=_HARPSICHORD_FLOOR, inst_high=39, seam_mel_midi=72, pos_midi=_C_MAJOR),
    ]
    with pytest.raises(AssertionError, match=r"dies at onset 1/2.*after previous bass \[36\]"):
        _gait_bass_line(beats=beats)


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
