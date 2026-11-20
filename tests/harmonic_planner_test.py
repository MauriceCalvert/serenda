"""HarmonicGrid planner checks (v1_2_plan Phase H item 1).

Scenarios are hand-built plans satisfying the ownership invariant the
formal planner guarantees (every bar owned by exactly one span)."""

from dataclasses import replace
from fractions import Fraction

from common.constants_figuration import FIGURE_FAMILY_PEDAL
from common.domain import (
    FigurationSpec,
    CadenceSpec,
    EntrySpec,
    EpisodeSpec,
    GeneratedSubjectPair,
    HarmonicGrid,
    HarmonicSlot,
    PairedSkeleton,
    SubjectZones,
)
from common.testing.dto_builders import a_pair
from planner.harmonic_planner import plan_harmonic_grid
from planner.harmonic_planner_lines import _entry_bar_proto, _figuration_bar_proto
from planner.harmonic_planner_proto import Proto
from planner.harmonic_planner_resolve import resolve_protos
from planner.harmonic_planner_seam_grade import stamp_episode_seam
from planner.harmonic_planner_sounding import SoundingNote
from planner.seam_grade_draw import SeamGrade
from theory.harmony import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi, parse_key
from theory.leading_tone import leading_tone_alterations
from theory.grid_harmony import (
    chord_degrees_in_frame,
    dominant_triad_pcs,
    natural_scale_pcs,
    alterations_from_chord,
    slot_at,
    spell_line,
    spell_lines,
    triad_pcs,
)

METRE: tuple[int, int] = (4, 4)
BL: Fraction = Fraction(1)


def _pair(home_key: str = "C") -> GeneratedSubjectPair:
    """Two-bar subject in crotchets: bar 1 outlines I (1-3-5-1),
    bar 2 outlines V (2-7-2-5) -- strong-beat degrees 1/5 then 2/2."""
    subject_degrees: list[int] = [1, 3, 5, 1, 2, 7, 2, 5]
    q: Fraction = Fraction(1, 4)
    return GeneratedSubjectPair(
        subject_degrees=subject_degrees,
        subject_durations=[q] * 8,
        answer_degrees=list(subject_degrees),
        answer_durations=[q] * 8,
        answer_type="octave",
        cs1_degrees=[3, 5, 3, 6, 7, 5, 7, 3],
        cs1_durations=[q] * 8,
        cs2_degrees=None,
        cs2_durations=None,
        subject_pitch_levels=[0, 2, 4, 7, 1, -1, 1, 4],
        cs1_pitch_levels=[0, 2, 0, 3, 4, 2, 4, 0],
        cs2_pitch_levels=None,
        zones=SubjectZones(
            kopfmotiv_end=4, fortspinnung_end=6, kadenz_end=8,
            codetta_end=None,
        ),
        home_key=home_key,
        metre=METRE,
    )


def _skeleton() -> PairedSkeleton:
    return PairedSkeleton(
        upper_degrees=(1, 2),
        upper_durations=(Fraction(1, 4), Fraction(1, 4)),
        upper_pitch_levels=(0, 1),
        lower_degrees=(1, 7),
        lower_durations=(Fraction(1, 4), Fraction(1, 4)),
        lower_pitch_levels=(0, -1),
        total_duration=Fraction(1, 2),
        source="kopfmotiv",
        lower_onset_offset=Fraction(0),
    )


def _entry(bar: int, key: str) -> EntrySpec:
    return EntrySpec(
        bar=bar, local_key=key, lead_voice=0, treatment="statement",
        register={0: (60, 84), 1: (40, 64)}, delay=None, entry_bars=2,
        octaves={0: [], 1: []},
    )


def check_entry_bar_proto_forces_tonic_at_a_key_arrival() -> None:
    """The WOVEN sinfonia's whole-bar entry harmony (its surface is laid after planning, #0462). A key arrival establishes its key, so its entry bar is the tonic (root
    position). Off an arrival, the best-fit heuristic still governs -- here a
    subject whose beat-3 degree is 4 makes IV cover both strong beats, so an
    interior bar is IV while the arrival is forced to I."""
    # 1-bar subject: beat 1 = degree 1, beat 3 = degree 4.
    pair: GeneratedSubjectPair = a_pair(
        subject_degrees=[1, 4],
        subject_durations=[Fraction(1, 2), Fraction(1, 2)],
        subject_pitch_levels=[0, 3],
    )
    entry: EntrySpec = EntrySpec(
        bar=1, local_key="C", lead_voice=0, treatment="statement",
        register={0: (60, 84)}, delay=None, entry_bars=1, octaves={0: []},
    )
    interior = _entry_bar_proto(
        bar=1, entry=entry, key="C", bl=BL, pair=pair, is_key_arrival=False,
    )
    assert interior.root_degree == 4, "best-fit should still label an interior bar IV"
    arrival = _entry_bar_proto(
        bar=1, entry=entry, key="C", bl=BL, pair=pair, is_key_arrival=True,
    )
    assert arrival.root_degree == 1, "a key arrival must be the tonic (root position)"


def _sounding(pair: GeneratedSubjectPair, entry: EntrySpec) -> tuple[SoundingNote, ...]:
    """The entry's lead line as the renderer sounds it (diatonic pitch plus its leading tones), from bar
    `entry.bar`; an inversion mirrors the subject about its first degree, as the renderer does."""
    degrees: list[int] = list(pair.subject_degrees)
    levels: list[int] = list(pair.subject_pitch_levels)
    if entry.treatment == "inversion":
        degrees = [((2 * degrees[0] - d - 1) % 7) + 1 for d in degrees]
        levels = [-level for level in levels]
    root_pc, mode = parse_key(key=entry.local_key)
    scale = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    raises: list[int] = leading_tone_alterations(degrees, levels, entry.local_key)
    notes: list[SoundingNote] = []
    onset: Fraction = (entry.bar - 1) * BL
    for degree, level, dur, raise_ in zip(degrees, levels, pair.subject_durations, raises):
        pos: int = 35 + level + (degrees[0] - 1)
        assert (pos % 7) + 1 == degree
        notes.append(SoundingNote(voice=entry.lead_voice, onset=onset, duration=dur,
                                  pitch=diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale) + raise_))
        onset += dur
    return tuple(notes)


def _episode(
    start_bar: int, bars: int, key: str, reps: int,
    harmonic_progression: tuple[int, ...] | None = None,
) -> EpisodeSpec:
    # One root DEGREE per half-bar (2 per bar): a moving-bass progression, the shape
    # plan_episode_progression draws for real. A non-repeating cycle stands in so the grid
    # slots are predictable in the tests; every episode bar therefore splits into two
    # differing half-bar slots (no held whole-bar chord for the figure to tile).
    prog: tuple[int, ...] = (
        harmonic_progression if harmonic_progression is not None
        else tuple((1, 4, 5, 2)[i % 4] for i in range(2 * bars))
    )
    return EpisodeSpec(
        start_bar=start_bar, bars=bars, from_key=key, to_key=key,
        lead_voice=0, follower_voice=1, skeleton=_skeleton(), transposition_interval=-1,
        repetition_count=reps,
        fragmentation_schedule=tuple([2] * reps),
        transform_schedule=tuple(["original"] * reps),
        follower_transform_schedule=tuple(["original"] * reps),
        register={0: (60, 84), 1: (40, 64)},
        opening_octave={0: 5, 1: 4},
        harmonic_progression=prog,
    )


def _cadence(bar: int, ctype: str, key: str, bars: int) -> CadenceSpec:
    return CadenceSpec(
        bar=bar, cadence_type=ctype, local_key=key, suspension=None,
        bars=bars, octaves={0: [], 1: []}, template=None,
    )


def _major_plan_grid() -> HarmonicGrid:
    """12 bars C major: entry 1-2, episode 3-10, final PAC 11-12."""
    return plan_harmonic_grid(
        key_journey=[(1, "C")],
        cadences=[_cadence(bar=12, ctype="PAC", key="C", bars=2)],
        entries=[_entry(bar=1, key="C")],
        episodes=[_episode(start_bar=3, bars=8, key="C", reps=4)],
        total_bars=12,
        metre=METRE,
        sounding=tuple(n for e in [_entry(bar=1, key="C")] for n in _sounding(pair=_pair(), entry=e)),
    )


def check_grid_is_contiguous_and_covers_the_piece() -> None:
    grid: HarmonicGrid = _major_plan_grid()
    assert grid.slots[0].start == Fraction(0)
    assert grid.slots[-1].end == 12 * BL
    for a, b in zip(grid.slots, grid.slots[1:]):
        assert a.end == b.start


def check_entry_bars_are_tonic_then_dominant() -> None:
    grid: HarmonicGrid = _major_plan_grid()
    bar1: HarmonicSlot = slot_at(grid=grid, onset=Fraction(0))
    bar2: HarmonicSlot = slot_at(grid=grid, onset=BL)
    assert bar1.numeral == "I" and bar1.function == "T"
    assert bar2.function == "D"
    # Entry dominant resolving into the episode's tonic opening is a
    # functioning dominant -> true V.
    assert bar2.numeral == "V"


def check_cadence_approach_bar_splits_pd_then_d() -> None:
    grid: HarmonicGrid = _major_plan_grid()
    approach_first: HarmonicSlot = slot_at(grid=grid, onset=10 * BL)
    approach_second: HarmonicSlot = slot_at(grid=grid, onset=10 * BL + BL / 2)
    # The resolution bar splits too: the dominant is held across the
    # barline (cadenza_composta resolves on beat 3), so the first half is
    # still the dominant and the tonic arrives in the second half (#0045).
    resolution_first: HarmonicSlot = slot_at(grid=grid, onset=11 * BL)
    resolution_second: HarmonicSlot = slot_at(grid=grid, onset=11 * BL + BL / 2)
    assert approach_first.numeral == "IV" and approach_first.function == "PD"
    assert approach_second.numeral == "V" and approach_second.function == "D"
    assert resolution_first.numeral == "V" and resolution_first.function == "D"
    assert resolution_second.numeral == "I" and resolution_second.function == "T"
    assert approach_first.end == approach_second.start
    # The two D half-slots across the barline are contiguous: one held
    # dominant from approach-beat-3 through resolution-beat-2.
    assert approach_second.end == resolution_first.start


def check_final_pac_gets_two_bar_prep_with_secondary_dominant() -> None:
    grid: HarmonicGrid = _major_plan_grid()
    vv: HarmonicSlot = slot_at(grid=grid, onset=8 * BL)   # bar 9
    v: HarmonicSlot = slot_at(grid=grid, onset=9 * BL)    # bar 10
    assert vv.numeral == "V/V" and vv.is_dominant_prep
    assert v.numeral == "V" and v.is_dominant_prep
    # V/V in C is the D major triad: F# is the raised natural F (pc 5).
    assert vv.raised_natural_pcs == frozenset({5})
    assert v.raised_natural_pcs == frozenset()


def check_final_prep_collapsed_to_one_bar_still_carries_vv() -> None:
    """#0049: when an entry owns the bar that would be the V/V (the
    FIRST of the two final-prep bars), the prep zone collapses to one
    bar. That single bar must still carry the V/V -- the piece's only
    chromatic colour -- not default to a plain V. Falsifiable: the
    pre-#0049 rule `is_vv = len(zone) == 2` makes this slot plain V and
    this test fails (numeral 'V', raised_natural_pcs empty).

    Layout (12 bars, C major): entry 1-2, episode 3-8, a one-bar
    peroration entry at bar 9 (occupies the would-be V/V slot), a
    one-bar episode at bar 10 (the surviving prep bar), final PAC 11-12.
    """
    peroration: EntrySpec = EntrySpec(
        bar=9, local_key="C", lead_voice=0, treatment="statement",
        register={0: (60, 84), 1: (40, 64)}, delay=None, entry_bars=1,
        octaves={0: [], 1: []},
    )
    grid: HarmonicGrid = plan_harmonic_grid(
        key_journey=[(1, "C")],
        cadences=[_cadence(bar=12, ctype="PAC", key="C", bars=2)],
        entries=[_entry(bar=1, key="C"), peroration],
        episodes=[
            _episode(start_bar=3, bars=6, key="C", reps=4),
            _episode(start_bar=10, bars=1, key="C", reps=1),
        ],
        total_bars=12,
        metre=METRE,
        sounding=tuple(n for e in [_entry(bar=1, key="C"), peroration] for n in _sounding(pair=_pair(), entry=e)),
    )
    vv: HarmonicSlot = slot_at(grid=grid, onset=9 * BL)   # bar 10, sole prep
    assert vv.numeral == "V/V" and vv.is_dominant_prep, (
        f"collapsed final prep must carry V/V, got {vv.numeral!r}"
    )
    # V/V in C is the D major triad: F# is the raised natural F (pc 5).
    assert vv.raised_natural_pcs == frozenset({5})
    # The cadence approach bar's dominant (bar 11 beat 3) follows; the
    # V/V resolves into it (V/V -> [IV] V -> I, #0048 wontfix: the
    # cadence keeps its own pre-dominant half).
    approach_d: HarmonicSlot = slot_at(grid=grid, onset=10 * BL + BL / 2)
    assert approach_d.numeral == "V" and approach_d.function == "D"


def _final_pac_grid_with_template(template: str) -> HarmonicGrid:
    """12-bar C-major plan, final PAC at bar 12 realised by *template*,
    episode 3-10 (prep zone bars 9-10)."""
    return plan_harmonic_grid(
        key_journey=[(1, "C")],
        cadences=[CadenceSpec(
            bar=12, cadence_type="PAC", local_key="C", suspension=None,
            bars=2, octaves={0: [], 1: []}, template=template,
        )],
        entries=[_entry(bar=1, key="C")],
        episodes=[_episode(start_bar=3, bars=8, key="C", reps=4)],
        total_bars=12,
        metre=METRE,
        sounding=tuple(n for e in [_entry(bar=1, key="C")] for n in _sounding(pair=_pair(), entry=e)),
    )


def check_self_prepared_cadence_skips_dominant_prep() -> None:
    """#0053: a cadence whose template opens on its own pre-dominant
    (cadenza_composta, cadenza_doppia) must NOT get a dominant prep
    stamped in front -- that would deflate V/V -> IV. The would-be prep
    bars stay episode harmony (not is_dominant_prep). Falsifiable: drop
    the self-prepared guard and bar 9/10 become V/V/V prep."""
    for template in ("cadenza_composta", "cadenza_doppia"):
        grid: HarmonicGrid = _final_pac_grid_with_template(template=template)
        vv_bar: HarmonicSlot = slot_at(grid=grid, onset=8 * BL)   # bar 9
        v_bar: HarmonicSlot = slot_at(grid=grid, onset=9 * BL)    # bar 10
        assert not vv_bar.is_dominant_prep, (
            f"{template}: bar 9 wrongly stamped as prep ({vv_bar.numeral})"
        )
        assert not v_bar.is_dominant_prep, (
            f"{template}: bar 10 wrongly stamped as prep ({v_bar.numeral})"
        )
        assert "V/" not in vv_bar.numeral, (
            f"{template}: V/V stamped in front of a self-prepared cadence"
        )


def check_non_self_prepared_cadence_keeps_the_prep() -> None:
    """#0053 companion: the guard must NOT over-fire. cadenza_trillata
    opens on the tonic then holds the dominant (not self-prepared), so
    its two-bar final prep (V/V -> V) is still stamped."""
    grid: HarmonicGrid = _final_pac_grid_with_template(template="cadenza_trillata")
    vv_bar: HarmonicSlot = slot_at(grid=grid, onset=8 * BL)   # bar 9
    v_bar: HarmonicSlot = slot_at(grid=grid, onset=9 * BL)    # bar 10
    assert vv_bar.numeral == "V/V" and vv_bar.is_dominant_prep, (
        f"trillata prep V/V was dropped: {vv_bar.numeral}"
    )
    assert v_bar.numeral == "V" and v_bar.is_dominant_prep, (
        f"trillata prep V was dropped: {v_bar.numeral}"
    )


def check_minor_hc_resolution_carries_the_leading_tone() -> None:
    grid: HarmonicGrid = plan_harmonic_grid(
        key_journey=[(1, "Am")],
        cadences=[
            _cadence(bar=12, ctype="HC", key="Am", bars=1),
        ],
        entries=[_entry(bar=1, key="Am")],
        episodes=[_episode(start_bar=3, bars=9, key="Am", reps=4)],
        total_bars=12,
        metre=METRE,
        sounding=tuple(n for e in [_entry(bar=1, key="Am")] for n in _sounding(pair=_pair(), entry=e)),
    )
    # The half close arrives on the dominant FROM the tonic (I -> V across its bar, harmonic_planner_cadence, phrase
    # plan P1): its downbeat is the tonic, its last beat the dominant.
    assert slot_at(grid=grid, onset=11 * BL).numeral == "i"
    hc: HarmonicSlot = slot_at(grid=grid, onset=12 * BL - BL / 4)
    assert hc.numeral == "V" and hc.function == "D"
    # G natural (pc 7) is raised to G# under the functioning dominant.
    assert hc.raised_natural_pcs == frozenset({7})


def check_minor_full_cadence_resolution_warrants_leading_tone() -> None:
    """#0045: the cantizans leading tone sounds over the dominant held
    into the resolution bar (cadenza_composta resolves on beat 3). The
    resolution bar's first half must therefore be a true dominant whose
    raised_natural_pcs warrants the raise; otherwise spell_lines leaves
    the leading tone natural (hollow aeolian cadence) and, if forced, the
    checker rejects it as unwarranted_chromatic. Falsifiable: collapse
    the resolution bar back to a whole tonic slot and this fails."""
    grid: HarmonicGrid = plan_harmonic_grid(
        key_journey=[(1, "Am")],
        cadences=[_cadence(bar=12, ctype="PAC", key="Am", bars=2)],
        entries=[_entry(bar=1, key="Am")],
        episodes=[_episode(start_bar=3, bars=9, key="Am", reps=4)],
        total_bars=12,
        metre=METRE,
        sounding=tuple(n for e in [_entry(bar=1, key="Am")] for n in _sounding(pair=_pair(), entry=e)),
    )
    # Resolution bar = bar 12 (onset 11*BL): held dominant | tonic.
    held_dominant: HarmonicSlot = slot_at(grid=grid, onset=11 * BL)
    tonic: HarmonicSlot = slot_at(grid=grid, onset=11 * BL + BL / 2)
    assert held_dominant.numeral == "V" and held_dominant.function == "D"
    assert held_dominant.raised_natural_pcs == frozenset({7}), (
        "the held dominant must warrant the leading tone (G#, raising "
        "natural pc 7)"
    )
    assert tonic.numeral == "i" and tonic.function == "T"


def check_deceptive_resolution_lands_on_the_submediant() -> None:
    grid: HarmonicGrid = plan_harmonic_grid(
        key_journey=[(1, "C")],
        cadences=[
            _cadence(bar=11, ctype="DC", key="C", bars=2),
            _cadence(bar=16, ctype="PAC", key="C", bars=2),
        ],
        entries=[_entry(bar=1, key="C")],
        episodes=[
            _episode(start_bar=3, bars=7, key="C", reps=3),
            _episode(start_bar=12, bars=3, key="C", reps=2),
        ],
        total_bars=16,
        metre=METRE,
        sounding=tuple(n for e in [_entry(bar=1, key="C")] for n in _sounding(pair=_pair(), entry=e)),
    )
    # Resolution bar (bar 11) splits: the held dominant occupies the
    # first half (the cantizans leading tone sounds here), the deceptive
    # submediant arrives in the second half (#0045).
    dc_held_dominant: HarmonicSlot = slot_at(grid=grid, onset=10 * BL)
    dc_resolution: HarmonicSlot = slot_at(grid=grid, onset=10 * BL + BL / 2)
    assert dc_held_dominant.numeral == "V" and dc_held_dominant.function == "D"
    assert dc_resolution.numeral == "vi" and dc_resolution.function == "T"
    # Intermediate full cadence: one bar of V prep (bar 9).
    prep: HarmonicSlot = slot_at(grid=grid, onset=8 * BL)
    assert prep.numeral == "V" and prep.is_dominant_prep


def check_episode_bars_split_into_two_moving_half_bar_slots() -> None:
    # The episode harmony MOVES every half-bar (its harmonic_progression), replacing the
    # former single held transposition-root triad that let the chord-tone figure tile one
    # chord across the bar (operator ruling 2026-08-21). _major_plan_grid's episode carries
    # the (1,4,5,2)-cycle progression, so bar 3 (episode index 0) is I | IV and bar 4 is V | ii.
    grid: HarmonicGrid = _major_plan_grid()
    bar3_h1: HarmonicSlot = slot_at(grid=grid, onset=2 * BL)
    bar3_h2: HarmonicSlot = slot_at(grid=grid, onset=2 * BL + BL / 2)
    bar4_h1: HarmonicSlot = slot_at(grid=grid, onset=3 * BL)
    bar4_h2: HarmonicSlot = slot_at(grid=grid, onset=3 * BL + BL / 2)
    assert bar3_h1.numeral == "I" and bar3_h2.numeral == "IV"
    assert bar4_h1.numeral == "V" and bar4_h2.numeral == "ii"
    # The anti-tile property: no episode bar holds one chord across the whole bar.
    assert bar3_h1.root_pc != bar3_h2.root_pc
    assert bar4_h1.root_pc != bar4_h2.root_pc


def check_episode_progression_never_repeats_a_root_adjacently() -> None:
    # The moving-bass contract (max_root_run=1): a held root is a re-stated chord, which the
    # tiling figure renders as a repeated bar -- so the walk forbids ANY two adjacent half-bars
    # on one root. Falsifiable: a walker that admitted `same` would repeat a degree here.
    import random as _random

    from planner.progression_planner import plan_episode_progression

    for seed in range(20):
        prog: tuple[int, ...] = plan_episode_progression(
            bars=4, key="C", rng=_random.Random(seed), voice_count=2,
        )
        assert len(prog) == 8, prog
        assert all(a != b for a, b in zip(prog, prog[1:])), (
            f"seed {seed}: adjacent half-bars share a root {prog} -- the figure would tile it"
        )
        # A two-voice episode withholds the diminished-triad degree (vii in C major): a
        # root-position diminished triad has no omissible tone, so two voices cannot state
        # it. Falsifiable: a walk that admitted degree 7 would sound a chord it never spells.
        assert 7 not in prog, (
            f"seed {seed}: two-voice episode walk emitted the diminished vii (degree 7) "
            f"{prog} -- two voices cannot state it (chord_not_stated)"
        )


def check_episode_bar_proto_rejects_a_missing_progression() -> None:
    # No held-chord fallback (L021): a bare episode spec that never went through the imitative
    # populate step is a construction bug, asserted -- never silently defaulted to a static root.
    from planner.harmonic_planner_lines import _episode_bar_protos

    bare: EpisodeSpec = replace(
        _episode(start_bar=3, bars=2, key="C", reps=2), harmonic_progression=(),
    )
    try:  # lawcheck: L001 asserting the falsifiable rejection of a spec with no progression
        _episode_bar_protos(bar=3, episode=bare, key="C", bl=BL)
        raised = False
    except AssertionError:
        raised = True
    assert raised, "a missing harmonic_progression must be rejected, not defaulted"


def _minor_v_slot() -> HarmonicSlot:
    return HarmonicSlot(
        start=Fraction(0), end=Fraction(4), local_key="Am",
        function="D", numeral="V", root_pc=4,
        chord_pcs=frozenset({4, 8, 11}),
        raised_natural_pcs=frozenset({7}),
        is_dominant_prep=False,
    )


def _minor_tonic_slot() -> HarmonicSlot:
    """A minor tonic (i) slot: no dominant warrant, degree 7 stays natural."""
    return HarmonicSlot(
        start=Fraction(0), end=Fraction(4), local_key="Am",
        function="T", numeral="i", root_pc=9,
        chord_pcs=frozenset({9, 0, 4}),
        raised_natural_pcs=frozenset(),
        is_dominant_prep=False,
    )


def check_spell_lines_raises_the_dominant_follower_leading_tone() -> None:
    """#0055: the dominant leading tone (degree 7, G in Am) carried by the
    FOLLOWER/pedal line must be spelled raised (G#) under a functioning
    dominant -- it is the chord-required leading tone, honoured for any
    voice, not only the leading one. Here the leader sounds chord tones
    with no competing natural-7, so spell_lines must raise the follower's
    re-struck pedal G to G#."""
    grid: HarmonicGrid = HarmonicGrid(slots=(_minor_v_slot(),))
    spelled: list[list[int]] = spell_lines(
        lines=[
            ([64, 71], [Fraction(0), Fraction(1, 2)]),   # leader E4, B4
            ([55, 55], [Fraction(0), Fraction(1, 2)]),   # follower G3 pedal
        ],
        grid=grid,
    )
    assert spelled[1] == [56, 56], (
        f"dominant follower leading tone not raised: {spelled[1]}"
    )


def check_spell_lines_keeps_degree7_natural_off_the_dominant() -> None:
    """#0055 companion (D012): degree 7 must NOT be raised where the
    dominant does not function. The same follower pedal under a minor
    TONIC slot (no raised_natural_pcs) stays natural -- the raise must
    not leak outside dominant function."""
    grid: HarmonicGrid = HarmonicGrid(slots=(_minor_tonic_slot(),))
    spelled: list[list[int]] = spell_lines(
        lines=[
            ([64, 69], [Fraction(0), Fraction(1, 2)]),   # leader E4, A4
            ([55, 55], [Fraction(0), Fraction(1, 2)]),   # follower G3 pedal
        ],
        grid=grid,
    )
    assert spelled[1] == [55, 55], (
        f"degree 7 raised off the dominant: {spelled[1]}"
    )


def check_spell_line_raises_the_ascending_leading_tone() -> None:
    grid: HarmonicGrid = HarmonicGrid(slots=(_minor_v_slot(),))
    # G4 -> A4 ascending under V of Am: G# (the leading tone).
    spelled: list[int] = spell_line(
        midis=[67, 69], onsets=[Fraction(0), Fraction(1, 4)], grid=grid,
    )
    assert spelled == [68, 69]


def check_spell_line_lets_the_HARMONY_win_over_the_descent() -> None:
    """The stepwise-descent exception yields where the raised form is a CHORD TONE (#0360).

    This used to assert [69, 67, 65] -- A -> G -> F kept natural, "natural minor descent, no
    G#" -- and that was wrong against the harmony it sits on. The slot is V of A minor, E
    major {4, 8, 11}: pitch class 8 IS the chord's third, so a G natural in the same slot is a
    false relation against the chord, not a melodic-minor inflection.

    The exception survives for a raise the harmony does NOT ask for; under the current
    producers there is no such raise, because `raised_natural_pcs` is derived from
    `chord_pcs`. What forced the change was the reverse case: a G-minor slot planning the
    melodic `vi` had its own ROOT deleted by this exception and reported `chord_not_stated`.
    """
    grid: HarmonicGrid = HarmonicGrid(slots=(_minor_v_slot(),))
    spelled: list[int] = spell_line(
        midis=[69, 67, 65],
        onsets=[Fraction(0), Fraction(1, 4), Fraction(1, 2)],
        grid=grid,
    )
    assert spelled == [69, 68, 65], (
        "over V of A minor the chord's own third (G#) must sound, whichever way the line moves"
    )


def check_spell_line_raises_the_sixth_ascending_into_the_seventh() -> None:
    grid: HarmonicGrid = HarmonicGrid(slots=(_minor_v_slot(),))
    # F -> G -> A: chord raise makes G#, melodic rule lifts F to F#
    # (no augmented second in the ascent).
    spelled: list[int] = spell_line(
        midis=[65, 67, 69],
        onsets=[Fraction(0), Fraction(1, 4), Fraction(1, 2)],
        grid=grid,
    )
    assert spelled == [66, 68, 69]


def check_spell_line_leaves_major_sixth_to_tonic_alone() -> None:
    """In a major-key slot the raised-7th pc equals the tonic pc; an
    ascending 6 -> 1 minor third (A -> C in C) must NOT trigger the
    augmented-second repair (the M4 smoke-run false positive)."""
    slot: HarmonicSlot = HarmonicSlot(
        start=Fraction(0), end=Fraction(4), local_key="C",
        function="T", numeral="I", root_pc=0,
        chord_pcs=frozenset({0, 4, 7}),
        raised_natural_pcs=frozenset(),
        is_dominant_prep=False,
    )
    grid: HarmonicGrid = HarmonicGrid(slots=(slot,))
    spelled: list[int] = spell_line(
        midis=[69, 72], onsets=[Fraction(0), Fraction(1, 4)], grid=grid,
    )
    assert spelled == [69, 72]


def check_chord_degrees_convert_between_key_frames() -> None:
    slot: HarmonicSlot = _minor_v_slot()
    assert chord_degrees_in_frame(slot=slot, frame_key="Am") == frozenset(
        {5, 7, 2}
    )
    # Same chord read in the C major frame: E, G(#), B.
    assert chord_degrees_in_frame(slot=slot, frame_key="C") == frozenset(
        {3, 5, 7}
    )


def check_pc_helpers() -> None:
    assert natural_scale_pcs(key="C") == (0, 2, 4, 5, 7, 9, 11)
    assert natural_scale_pcs(key="Am") == (9, 11, 0, 2, 4, 5, 7)
    assert triad_pcs(key="C", root_degree=5) == frozenset({7, 11, 2})
    # True dominant of A minor: E major = E, G#, B.
    assert dominant_triad_pcs(key="Am") == frozenset({4, 8, 11})
    # ONE set, the raised side: there is no flat channel (#0360). E major in A minor
    # raises G to G-sharp.
    assert alterations_from_chord(
        chord_pcs=frozenset({4, 8, 11}), local_key="Am",
    ) == frozenset({7})



# ---------------------------------------------------------------------------
# v1.3 item 4: coordinated spelling (OD-3: suppress) + item 5 entry slots
# ---------------------------------------------------------------------------


def check_spell_lines_suppresses_raise_against_a_sounding_natural() -> None:
    """The bar-4 howler shape (#0014): one voice ascends F-G-A (would raise to F#-G#)
    while the other holds F natural in the same slot. OD-3: the SIXTH's raise yields.

    **The seventh's does not, since 2026-09-22 (#0411), and that is not a relaxation of
    #0014.** That finding is a CROSS-RELATION finding -- its own repro is *"the subject's
    F#5 (ascending melodic minor) sounding for half a bar against the counter-line's held
    F natural"*, a raised and a natural form of ONE pitch class together. That fault is
    still fixed here: the F# yields to the F, exactly as it did. What used to happen NEXT
    was a cascade -- with the 6th back to natural the F-G# span is an augmented second, so
    `_revert_augmented_seconds` dropped the G# as well -- and the G# is the V of A minor's
    own THIRD. No G natural sounds against it anywhere in this fixture, so no cross-relation
    was ever at stake in that second step; the cascade was deleting a chord tone, which is
    the same fault pass 1's descent exception was fixed for. Bob on the music it produced:
    *"the stretch is modal and unled."* The augmented second that remains is one Bach writes
    in 8.7% of his own ascents from the 6th degree to the raised 7th."""
    grid: HarmonicGrid = HarmonicGrid(slots=(_minor_v_slot(),))
    spelled: list[list[int]] = spell_lines(
        lines=[
            ([65, 67, 69], [Fraction(0), Fraction(1, 4), Fraction(1, 2)]),
            ([53], [Fraction(0)]),     # F3 held: the natural form
        ],
        grid=grid,
    )
    assert spelled[0][0] == 65, f"the SIXTH's raise must yield to the natural F: {spelled[0]}"
    assert spelled[0][2] == 69, spelled[0]
    assert spelled[0][1] == 68, (
        f"the V's own third must survive the cascade (#0411): {spelled[0]}"
    )
    assert spelled[1] == [53]


def check_the_cascade_still_reverts_a_raise_that_is_not_a_chord_tone() -> None:
    """The reject half of the chord-tone exception (#0411): the cascade is not deleted, it is
    kept from reaching a HARMONIC member. A slot no producer builds -- the 7th listed as raised
    while G# is NOT in the chord -- makes the raise melodic, and then the old behaviour must
    stand: the 6th yields to the sounding F natural, the augmented second F-G# reappears, and
    the G# reverts with it."""
    slot: HarmonicSlot = HarmonicSlot(
        start=Fraction(0), end=Fraction(4), local_key="Am",
        function="D", numeral="V", root_pc=4,
        chord_pcs=frozenset({4, 11}),           # E and B only: G# is no member
        raised_natural_pcs=frozenset({7}),
        is_dominant_prep=False,
    )
    spelled: list[list[int]] = spell_lines(
        lines=[
            ([65, 67, 69], [Fraction(0), Fraction(1, 4), Fraction(1, 2)]),
            ([53], [Fraction(0)]),
        ],
        grid=HarmonicGrid(slots=(slot,)),
    )
    assert spelled[0] == [65, 67, 69], (
        f"a raise that is no chord tone must still revert with the suppressed 6th: {spelled[0]}"
    )


def check_the_cascade_keeps_a_raised_chord_root_after_a_natural_second() -> None:
    """`duetto G/1005` bar 36 (#0411): in E minor's `V/bIII` (D-F#-A) the soprano steps B4 to
    C#5, which the slot raises to D5 -- the chord's ROOT. B4 -> D5 spans three semitones over
    a natural second, so the cascade used to put the C# back, minting a natural AFTER the
    cross-voice check had run, against a bass raised D in the same slot: the `cross_relation`
    the checker says generation prevents. The root must stay."""
    slot: HarmonicSlot = HarmonicSlot(
        start=Fraction(0), end=Fraction(1, 2), local_key="Em",
        function="D", numeral="V/bIII", root_pc=2,
        chord_pcs=frozenset({2, 6, 9}),
        raised_natural_pcs=frozenset({1}),
        is_dominant_prep=False,
    )
    spelled: list[list[int]] = spell_lines(
        lines=[
            ([71, 73], [Fraction(0), Fraction(1, 8)]),     # B4 -> C#5, raised to D5
            ([61], [Fraction(1, 16)]),                      # C#4, raised to D4
        ],
        grid=HarmonicGrid(slots=(slot,)),
    )
    assert spelled[0] == [71, 74], f"the chord's root must survive the cascade: {spelled[0]}"
    assert spelled[1] == [62], spelled[1]


def check_a_chromatic_root_that_falls_back_keeps_its_raise() -> None:
    """The line the leading-tone clause must NOT reach (#0411): `duetto G/1005` bar 36's soprano,
    B4 -> C#5 -> B4 in E major's V/bIII (D-F#-A), where the slot raises C# to D. Its D is the chord's
    ROOT -- a lowered 7th in the sharp-only encoding -- so B-D-B is a minor third out and back, not an
    augmented second, and reverting it silenced the planned chord's root (`chord_not_stated`)."""
    slot: HarmonicSlot = HarmonicSlot(
        start=Fraction(0), end=Fraction(1, 2), local_key="E",
        function="D", numeral="V/bIII", root_pc=2,
        chord_pcs=frozenset({2, 6, 9}),
        raised_natural_pcs=frozenset({1}),
        is_dominant_prep=False,
    )
    spelled: list[list[int]] = spell_lines(
        lines=[([71, 73, 71], [Fraction(0), Fraction(1, 8), Fraction(1, 4)])],
        grid=HarmonicGrid(slots=(slot,)),
    )
    assert spelled[0] == [71, 74, 71], f"the chord's root must keep its raise: {spelled[0]}"


def check_a_leading_tone_that_never_leads_is_natural() -> None:
    """REJECT (#0411): the same F -> G# rise as the #0014 fixture, against the same sounding F, but the
    line STOPS on the G#. The melodic minor raises the 7th to reach the 8th; a line that never gets
    there -- `sinfonia Am/1000` bar 16's C5 -> D#5 at the end of its span, Bob's *"points at E and is
    then dropped"* -- reverts, where F -> G# -> A keeps it."""
    grid: HarmonicGrid = HarmonicGrid(slots=(_minor_v_slot(),))
    spelled: list[list[int]] = spell_lines(
        lines=[
            ([65, 67], [Fraction(0), Fraction(1, 4)]),
            ([53], [Fraction(0)]),
        ],
        grid=grid,
    )
    assert spelled[0] == [65, 67], f"a leading tone that never leads must revert: {spelled[0]}"


def check_a_leading_tone_that_falls_by_augmented_second_is_natural() -> None:
    """REJECT the exception's other half (#0411, L007 *"natural 6/7 in descent -- never an augmented
    second"*): in A minor's V the line G -> F would sound G# -> F, a leading tone leaving by a FALLING
    augmented second. It does not lead, so it reverts, chord tone or not -- the shape Bob refused in
    `sinfonia Am/1000` bar 16 (*"the D# points at E and is then dropped"*)."""
    spelled: list[list[int]] = spell_lines(
        lines=[([67, 65], [Fraction(0), Fraction(1, 4)])],
        grid=HarmonicGrid(slots=(_minor_v_slot(),)),
    )
    assert spelled[0] == [67, 65], f"a falling augmented second must revert: {spelled[0]}"


def check_a_revert_never_mints_a_natural_against_another_voice() -> None:
    """The FIXPOINT (#0411): D major's V/vi (F#-A#-C#). The bass falls A# -> G, so its A# reverts to A
    natural -- a natural that did not exist when the soprano's rising A# (G -> A# -> B, kept by the
    ascent's exception) was checked against the slot. One pass left A against A# in one slot, the
    false relation OD-3 prevents; the fixpoint re-reads the slot and the soprano yields too."""
    slot: HarmonicSlot = HarmonicSlot(
        start=Fraction(0), end=Fraction(1, 2), local_key="D",
        function="D", numeral="V/vi", root_pc=6,
        chord_pcs=frozenset({6, 10, 1}),
        raised_natural_pcs=frozenset({9}),
        is_dominant_prep=False,
    )
    spelled: list[list[int]] = spell_lines(
        lines=[
            ([67, 69, 71], [Fraction(0), Fraction(1, 8), Fraction(1, 4)]),   # G4 A4 B4
            ([57, 55], [Fraction(1, 16), Fraction(3, 16)]),                   # A3 G3
        ],
        grid=HarmonicGrid(slots=(slot,)),
    )
    assert spelled[1] == [57, 55], f"the bass's falling A# must revert: {spelled[1]}"
    assert spelled[0][1] == 69, f"the soprano's A# must yield to the bass's A natural: {spelled[0]}"


def check_spell_lines_keeps_raises_when_voices_agree() -> None:
    """No natural form anywhere in the slot: the ascent keeps its
    melodic-minor spelling."""
    grid: HarmonicGrid = HarmonicGrid(slots=(_minor_v_slot(),))
    spelled: list[list[int]] = spell_lines(
        lines=[
            ([65, 67, 69], [Fraction(0), Fraction(1, 4), Fraction(1, 2)]),
            ([64, 71], [Fraction(0), Fraction(1, 2)]),  # E, B: chord tones
        ],
        grid=grid,
    )
    assert spelled[0] == [66, 68, 69]
    assert spelled[1] == [64, 71]


def check_entry_slots_follow_the_sounding_line() -> None:
    """Item 5: an INVERSION entry's INTERIOR bars take the chord its mirrored
    line actually outlines, not the I|V guess. Test pair inverted around 1:
    degrees [1,6,4,1,7,2,7,4] -> bar 2 strong degrees 7/7 -> the dominant.
    Bar 1 is the piece start (a key arrival), so its first half is the tonic that
    establishes the key -- the arrival rule (harmonic_planner_windows, #0462)."""
    entry: EntrySpec = EntrySpec(
        bar=1, local_key="C", lead_voice=0, treatment="inversion",
        register={0: (60, 84), 1: (40, 64)}, delay=None, entry_bars=2,
        octaves={0: [], 1: []},
    )
    grid: HarmonicGrid = plan_harmonic_grid(
        key_journey=[(1, "C")],
        cadences=[_cadence(bar=12, ctype="PAC", key="C", bars=2)],
        entries=[entry],
        episodes=[_episode(start_bar=3, bars=8, key="C", reps=4)],
        total_bars=12,
        metre=METRE,
        sounding=tuple(n for e in [entry] for n in _sounding(pair=_pair(), entry=e)),
    )
    bar1: HarmonicSlot = slot_at(grid=grid, onset=Fraction(0))
    bar2: HarmonicSlot = slot_at(grid=grid, onset=BL)
    # Bar 1 = the arrival, forced tonic (root C) though the line outlines IV;
    # bar 2 is interior and follows the line: strong beats 7/7 -> the dominant FAMILY.
    # V (G B D) and vii (B D F) both cover the B and D this window sounds and nothing else,
    # a cover TIE, and the bass plays B -- so the window takes vii, the chord rooted in the
    # note the bass is actually playing (#0467, operator ruling 2026-09-21). Before that
    # ruling the fixed candidate order took V, whose root G this line never plays at all.
    assert bar1.numeral == "I" and bar1.root_pc == 0
    assert bar2.function == "D" and bar2.root_pc == 11  # B root, in the bass, dominant-family


# ---------------------------------------------------------------------------
# The W3 seam grade through the resolve pass: which leading tone each half warrants
# ---------------------------------------------------------------------------


def _seam_protos(*, from_key: str = "C", incoming: str = "G") -> list[Proto]:
    """Bar 1 is the episode bar before an arrival (two halves in *from_key*, I then IV), bar 2 the
    arrival in *incoming*."""
    half: Fraction = BL / 2
    plain = dict(force_dominant=False, secondary_target=None, numeral_override=None, is_dominant_prep=False)
    return [Proto(start=Fraction(0), end=half, local_key=from_key, root_degree=1, **plain),
            Proto(start=half, end=BL, local_key=from_key, root_degree=4, **plain),
            Proto(start=BL, end=2 * BL, local_key=incoming, root_degree=1, **plain)]


def _stamped_slots(grade: str, *, from_key: str = "C", incoming: str = "G") -> list[HarmonicSlot]:
    protos = _seam_protos(from_key=from_key, incoming=incoming)
    seam = SeamGrade(arrival_bar=2, from_key=from_key, incoming=incoming, station="middle", grade=grade)
    stamped = stamp_episode_seam(first=protos[0], second=protos[1], seam=seam)
    assert stamped is not None
    return resolve_protos(protos=[*stamped, protos[2]])


def check_an_approach_seam_warrants_each_halfs_own_leading_tone() -> None:
    """C -> G approach: V/II (A C# E) raises C, then V/V (D F# A) raises F -- both dominant
    function, both carrying the grade. The first half ALSO declares the F# of the chord it moves
    into (L010 as amended 2026-09-23, charter S5.1 item 17), so a support voice under V/II spells D
    major, not D minor. The assertions are exact, so a swapped stamp fails them."""
    first, second, arrival = _stamped_slots("approach")
    assert (first.numeral, first.function, first.raised_natural_pcs, first.seam_grade) == (
        "V/II", "D", frozenset({0, 5}), "approach")
    assert first.chord_pcs == frozenset({9, 1, 4}) and first.local_key == "C"
    assert (second.numeral, second.function, second.raised_natural_pcs, second.seam_grade) == (
        "V/V", "D", frozenset({5}), "approach")
    assert second.chord_pcs == frozenset({2, 6, 9}) and second.local_key == "C"
    assert arrival.seam_grade == "" and not arrival.is_dominant_prep


def check_an_approach_first_half_never_respells_its_own_chord_tone() -> None:
    """Must reject a forward raise that would re-spell a tone the first half SOUNDS. Dm -> Em:
    V/Bm (F# A# C#) raises F and C in D minor; V/Em (B D# F#) raises B-flat, D and F, but B-flat
    (pc 10) IS V/Bm's A#, sharp-only -- declaring it would sound B natural in place of the chord's
    third. The first half declares D and F ahead, and not pc 10; the second half raises all three."""
    first, second, _arrival = _stamped_slots("approach", from_key="Dm", incoming="Em")
    assert first.chord_pcs == frozenset({6, 10, 1}) and first.numeral == "V/vi"
    assert first.raised_natural_pcs == frozenset({0, 2, 5})
    assert 10 not in first.raised_natural_pcs
    assert second.chord_pcs == frozenset({11, 3, 6}) and second.raised_natural_pcs == frozenset({10, 2, 5})


def check_a_light_seam_leaves_the_first_half_and_raises_the_last() -> None:
    first, second, _arrival = _stamped_slots("light")
    plain = resolve_protos(protos=_seam_protos())
    assert first == plain[0], "light leaves the first half exactly as planned"
    assert first.raised_natural_pcs == frozenset() and first.seam_grade == ""
    assert (second.numeral, second.function, second.raised_natural_pcs, second.seam_grade) == (
        "V/V", "D", frozenset({5}), "light")


def check_only_off_root_fixed_pedal_authors_a_triad() -> None:
    span = FigurationSpec(start_bar=1, bars=2, from_key="C", progression=(1, 5),
                          figure_family=FIGURE_FAMILY_PEDAL, pedal_degree=5)
    off_root, on_root = (_figuration_bar_proto(bar, span, "C", BL) for bar in (1, 2))
    assert off_root.pedal_triad and not on_root.pedal_triad
