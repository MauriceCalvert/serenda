"""Melody core (stages 0-1) -- falsifiable tests (CLAUDE.md / E004 matrix).

Stage 0 (scaffolding, technical only):
  * the OFF path draws no head and stays byte-identical to the committed golden;
  * flipping PERIODIC_USE_MELODY_CORE flips the render path.

Stage 1 (the 8-bar head-seeded core), the E004 four-test matrix:
  * positive technical -- the generated line has all degrees in 1..7, chord tones
    on every strong beat, every note in compass, and is deterministic per seed;
  * negative technical -- an exhausted gesture pool is REJECTED (assert), never
    silently filled (L021);
  * positive musical -- the line arches (an interior peak) and lands on a
    cadential chord tone at the cadence bar;
  * negative musical -- a flat/drone skeleton and a palindromic line are REJECTED
    by the arch and D006 asymmetry checks.

Every validator ships a fixture it must reject (E007): a checker that never fails
proves nothing. The audition scale is total_bars=20 -- the binary whose half-span
is a full 8 bars (decision C5: a single 8-bar binary half).
"""

from fractions import Fraction
from pathlib import Path

import pytest

import composition_model.periodic as periodic
from brief.brief_resolver import resolve
from driver import AFFECTS_DIR, GENRES_DIR, compose, harpsichord_scoring
from figuration.melody_core import melody_head
from figuration.melody_core.melody_core import render_melody_core
from figuration.melody_core.melody_fill import (
    RawNote,
    assert_asymmetric,
    fill_line,
    is_palindrome,
)
from figuration.melody_core.melody_head import choose_head
from figuration.melody_core.melody_rhythm import rhythm_plane
from figuration.melody_core.melody_skeleton import (
    GoalNote,
    arch_peak_bar,
    build_frame,
    goal_skeleton,
)
from planner.harmonic_planner import slot_at
from subject_generator.gestures import GestureSeed
from subject_generator.metre import is_strong_beat_onset

_HALF_BARS: int = 20  # a binary whose half-span is a full 8 bars (decision C5)
_GOLDEN: Path = (
    Path(__file__).resolve().parent / "golden" / "byte_identity" / "minuet_C_42.note"
)


def _minuet(*, seed: int = 42, key: str = "C", total_bars: int | None = _HALF_BARS):
    return compose(
        brief_dict={"genre": "minuet", "affect": "Full", "home_key": key,
                    "seed": seed},
        output_dir=None, total_bars=total_bars, trace=False,
        humanise_profile=None,
    )


def _first_span_core_notes(result):
    """Render the first figuration span through the melody core in isolation, so
    the test sees the core's own output (not the cadence stamps around it)."""
    span = sorted(result.plan.figurations, key=lambda f: f.start_bar)[0]
    scoring = harpsichord_scoring(voice_count=2)
    notes = render_melody_core(
        spec=span, scoring=scoring, bar_length=Fraction(3, 4), metre=(3, 4),
        harmonic_grid=result.plan.harmonic_grid,
    )
    mel_voice = min(n.voice for n in notes)
    return span, scoring, [n for n in notes if n.voice == mel_voice]


# ---------------------------------------------------------------------------
# Stage 0 -- scaffolding (technical only)
# ---------------------------------------------------------------------------


def check_off_path_draws_no_head() -> None:
    """With the constant OFF (the default) the periodic planner draws NO head and
    renders the legacy gait. Falsifiable: the ON path sets head_name."""
    assert not periodic.PERIODIC_USE_MELODY_CORE, (
        "the test environment must default the constant OFF"
    )
    r = _minuet()
    assert all(
        fg.gait_variant.head_name == "" for fg in r.plan.figurations
    ), "the OFF path must not draw a melody-core head"


def check_off_path_is_byte_identical_to_golden(tmp_path: Path) -> None:
    """Stage-0 byte-identity: with the constant OFF, the exact guard input
    minuet_C_42 re-renders byte-for-byte to the committed golden -- the scaffolding
    changed no music. Falsifiable: a single drifted byte fails this (the guard's
    own self-test proves the comparison bites)."""
    assert not periodic.PERIODIC_USE_MELODY_CORE
    r = compose(
        brief_dict={"genre": "minuet", "affect": "Full", "home_key": "C",
                    "tension_curve": "arch", "seed": 42},
        output_dir=tmp_path, total_bars=None, trace=False, humanise_profile=None,
    )
    assert r.note_path.read_bytes() == _GOLDEN.read_bytes(), (
        "the OFF-path minuet_C_42 .note drifted from the committed golden -- the "
        "stage-0 scaffolding must keep the corpus byte-identical"
    )


def check_constant_flips_the_render_path(monkeypatch) -> None:
    """Flipping PERIODIC_USE_MELODY_CORE flips the path: the planner draws a head
    and the engraved melody changes. Falsifiable: if the branch were dead, the ON
    and OFF tunes would be identical and head_name would stay empty."""
    off = _minuet()
    off_mel = [(n.onset, n.pitch) for n in off.notes if n.voice == min(x.voice for x in off.notes)]
    monkeypatch.setattr(periodic, "PERIODIC_USE_MELODY_CORE", True)
    on = _minuet()
    assert any(fg.gait_variant.head_name for fg in on.plan.figurations), (
        "the ON path must draw a head onto the variant"
    )
    on_mel = [(n.onset, n.pitch) for n in on.notes if n.voice == min(x.voice for x in on.notes)]
    assert on_mel != off_mel, "the ON path must change the engraved melody"


# ---------------------------------------------------------------------------
# Stage 1 -- the E004 matrix
# ---------------------------------------------------------------------------


def check_positive_technical(monkeypatch) -> None:
    """Degrees in 1..7, a chord tone on every strong beat, every note in compass,
    and deterministic per seed -- the core's hard guarantees."""
    monkeypatch.setattr(periodic, "PERIODIC_USE_MELODY_CORE", True)
    r = _minuet()
    span, scoring, mel = _first_span_core_notes(r)
    lo, hi = scoring.assignments[0].sounding_low, scoring.assignments[0].sounding_high

    assert mel, "the core produced no melody notes"
    assert all(1 <= n.degree <= 7 for n in mel), "every degree must be in 1..7"
    assert all(lo <= n.pitch <= hi for n in mel), (
        f"every note must sit in the melody compass [{lo}, {hi}]"
    )
    for n in mel:
        if is_strong_beat_onset(onset=n.onset, metre=(3, 4)):
            slot = slot_at(grid=r.plan.harmonic_grid, onset=n.onset)
            assert n.pitch % 12 in slot.chord_pcs, (
                f"strong-beat melody note {n.pitch} at {n.onset} is not a chord "
                f"tone of {sorted(slot.chord_pcs)} -- the bass consonance relies "
                f"on it"
            )
    # Deterministic per seed: the core is pure, two renders are identical.
    again = render_melody_core(
        spec=span, scoring=scoring, bar_length=Fraction(3, 4), metre=(3, 4),
        harmonic_grid=r.plan.harmonic_grid,
    )
    assert [(n.onset, n.pitch, n.duration, n.voice) for n in again] == [
        (n.onset, n.pitch, n.duration, n.voice)
        for n in render_melody_core(
            spec=span, scoring=scoring, bar_length=Fraction(3, 4), metre=(3, 4),
            harmonic_grid=r.plan.harmonic_grid,
        )
    ]


def check_melody_varies_by_seed(monkeypatch) -> None:
    """Seed-sensitivity (the complement of reproducibility): different seeds draw
    different heads/arches, so the engraved tune differs. Falsifiable: a core that
    ignored the seed-drawn head would render identical melodies across seeds."""
    monkeypatch.setattr(periodic, "PERIODIC_USE_MELODY_CORE", True)
    sigs = {}
    for seed in (1, 13, 42):
        r = _minuet(seed=seed)
        mv = min(n.voice for n in r.notes)
        sigs[seed] = tuple(
            (n.onset, n.pitch) for n in r.notes if n.voice == mv
        )
    assert len(set(sigs.values())) == len(sigs), (
        "ON-path minuets on different seeds must differ; got duplicate tunes "
        f"across seeds {list(sigs)}"
    )


def check_head_pervades_inner_bars(monkeypatch) -> None:
    """The head idiom must reach the INNER bars, not only bar 0: swapping the head
    for a contrasting shape changes notes across the phrase, not just the opening
    two. Falsifiable -- this is the rejecting fixture for the bar-0-only fill the
    operator heard as "identical to the pre-gesture tune": when the inner bars were
    a head-independent walk, two different heads rendered byte-identical inner bars
    (this test asserted >= 2 differing inner notes and would FAIL)."""
    monkeypatch.setattr(periodic, "PERIODIC_USE_MELODY_CORE", True)
    r = _minuet()
    span = sorted(r.plan.figurations, key=lambda f: f.start_bar)[0]
    assert span.bars >= 3, "need a multi-bar span to test inner-bar pervasion"
    scoring = harpsichord_scoring(voice_count=2)
    bl = Fraction(3, 4)
    frame = build_frame(
        spec=span, scoring=scoring, bar_length=bl, metre=(3, 4),
        harmonic_grid=r.plan.harmonic_grid,
    )
    goals = goal_skeleton(
        grid=r.plan.harmonic_grid, span=span, variant=span.gait_variant,
        bl=bl, frame=frame,
    )
    rhythm = rhythm_plane(span=span, variant=span.gait_variant, metre=(3, 4), bl=bl)

    def line(intervals: tuple[int, ...]) -> list[RawNote]:
        head = GestureSeed(
            name="probe", intervals=intervals,
            durations=(Fraction(1, 4),) * (len(intervals) + 1),
        )
        return fill_line(
            head=head, goals=goals, rhythm=rhythm,
            grid=r.plan.harmonic_grid, span=span, frame=frame,
        )

    up = line((2, 2, 1))      # a rising head (skips snap to chord tones)
    down = line((-1, -2, -1))  # a contrasting falling head
    first_start: Fraction = (span.start_bar - 1) * bl
    last_start: Fraction = (span.start_bar - 1 + span.bars - 1) * bl

    def inner(raw: list[RawNote]) -> list[tuple[Fraction, int]]:
        # Notes strictly after bar 0 and before the settling last bar.
        return [(n.onset, n.midi) for n in raw
                if first_start + bl <= n.onset < last_start]

    iu, idn = inner(up), inner(down)
    assert [o for o, _ in iu] == [o for o, _ in idn], (
        "same rhythm plane must give the same inner onsets"
    )
    diffs: int = sum(1 for a, b in zip(iu, idn) if a[1] != b[1])
    assert diffs >= 2, (
        f"the head must pervade the inner bars -- two contrasting heads changed "
        f"only {diffs} inner-bar note(s); the head is not generating the line"
    )


def check_range_assert_rejects_out_of_compass() -> None:
    """The single-exit born-in-compass guard (operator law 2026-06-29) REJECTS a
    note outside its voice instrument's range and PASSES an in-range note. The E007
    rejecting fixture for assert_in_range -- a guard that never fires proves nothing
    (this is the falsifiable replacement for the deleted octave fold)."""
    from common.domain import Note
    from common.range_guard import assert_in_range

    scoring = harpsichord_scoring(voice_count=2)
    hi: int = scoring.assignments[0].sounding_high
    good = [Note(pitch=hi, onset=Fraction(0), duration=Fraction(1, 4), voice=0, degree=1)]
    assert_in_range(notes=good, scoring=scoring, where="test")  # in range -> no raise
    bad = [Note(pitch=hi + 1, onset=Fraction(0), duration=Fraction(1, 4), voice=0, degree=1)]
    with pytest.raises(AssertionError, match="OUT OF its instrument range"):
        assert_in_range(notes=bad, scoring=scoring, where="test")


def check_melody_core_is_born_in_compass(monkeypatch) -> None:
    """Every melody-core note sounds within its voice instrument's hard range, by
    REGISTER construction (no post-hoc fold) -- across several seeds and both
    composers. Falsifiable: the deleted octave fold's job is now the register
    seating in build_frame; if it regresses, a note escapes [low, high] and this
    (and the single-exit assert) fire."""
    monkeypatch.setattr(periodic, "PERIODIC_USE_MELODY_CORE", True)
    scoring = harpsichord_scoring(voice_count=2)
    for seed in (13, 42, 3331):
        r = _minuet(seed=seed)
        for n in r.notes:
            inst = scoring.assignments[n.voice]
            assert inst.in_range(pitch=n.pitch), (
                f"seed {seed}: voice {n.voice} note {n.pitch} at {n.onset} escaped "
                f"the {inst.name} compass [{inst.sounding_low}, "
                f"{inst.sounding_high}] -- born-in-compass regressed"
            )


def check_negative_technical_empty_pool_is_rejected(monkeypatch) -> None:
    """An exhausted curated-head pool is REJECTED at source, never silently
    filled (L021: a degrading fallback is a sin). Falsifiable: this is the
    rejecting fixture for choose_head's non-empty assert."""
    import random

    brief = resolve(
        genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
        brief={"genre": "minuet", "affect": "Full", "home_key": "C", "seed": 42},
    )
    monkeypatch.setattr(melody_head, "_load_pool", lambda composers: [])
    with pytest.raises(AssertionError, match="head pool empty"):
        choose_head(
            brief=brief, span_bars=8, bl=Fraction(3, 4), rng=random.Random(0),
        )


def check_positive_musical(monkeypatch) -> None:
    """The ARCH contour arches (an interior peak, not bar 0 and not the cadence
    bar) and lands on a cadential chord tone at the cadence bar. Contour is now
    seed-drawn, so this pins the arch case (the other contours have their own
    shape, checked in check_contour_varies)."""
    monkeypatch.setattr(periodic, "PERIODIC_USE_MELODY_CORE", True)
    monkeypatch.setattr(periodic, "GAIT_CONTOURS", ("arch",))
    r = _minuet()
    # The contour is now GLOBAL: the planner lays a whole-piece register trajectory,
    # so the arch peaks in the interior of the PIECE (a span sees only a portion).
    traj = r.plan.figurations[0].gait_variant.register_targets
    assert traj, "the planner must lay down a global register trajectory"
    peak = max(range(len(traj)), key=lambda i: traj[i])
    assert 0 < peak < len(traj) - 1, (
        f"the ARCH trajectory must peak in the piece interior; got peak bar {peak} "
        f"of {len(traj)} ({traj})"
    )
    _, _, mel = _first_span_core_notes(r)
    last = max(mel, key=lambda n: n.onset)
    slot = slot_at(grid=r.plan.harmonic_grid, onset=last.onset)
    assert last.pitch % 12 in slot.chord_pcs, (
        "the span's final melody note must be a chord tone at the cadence bar"
    )


def check_negative_musical_flat_and_palindrome_are_rejected() -> None:
    """A flat/drone skeleton has no arch (its peak is bar 0) and a palindromic
    line fails the D006 asymmetry assert. The rejecting fixtures for the arch and
    asymmetry checks (E007)."""
    flat = [GoalNote(bar=i, pos=0, midi=60) for i in range(6)]
    assert arch_peak_bar(goals=flat) == 0, (
        "a flat skeleton must peak at bar 0 (no interior arch) -- the arch check "
        "rejects it"
    )
    # The peak is the GLOBAL maximum; pin the exact bar so a local-vs-global
    # regression (peaking on any interior bar) is caught, not just interiority.
    real = [GoalNote(bar=i, pos=0, midi=m) for i, m in enumerate([60, 64, 67, 64, 60])]
    assert arch_peak_bar(goals=real) == 2, "the arch peaks at its global maximum bar"

    def _note(p: int) -> RawNote:
        return RawNote(onset=Fraction(0), duration=Fraction(1, 4), midi=p, degree=1)

    palindrome = [_note(p) for p in (60, 64, 67, 64, 60)]
    assert is_palindrome(raw=palindrome)
    with pytest.raises(AssertionError, match="palindrome"):
        assert_asymmetric(raw=palindrome)
    # A directed line is accepted (the check is not vacuously strict).
    assert_asymmetric(raw=[_note(p) for p in (60, 62, 64, 67, 72)])


def check_contour_varies(monkeypatch) -> None:
    """Seed-drawn contour makes a REAL difference: a 'rising' phrase nets upward, a
    'falling' phrase nets downward, an 'arch' peaks in the interior. Falsifiable --
    if the contour draw were inert (all the same shape), the net directions would
    not separate (this is the architecture-variety check for the contour axis)."""
    monkeypatch.setattr(periodic, "PERIODIC_USE_MELODY_CORE", True)
    traj: dict[str, tuple[int, ...]] = {}
    for shape in ("rising", "falling", "arch", "valley"):
        monkeypatch.setattr(periodic, "GAIT_CONTOURS", (shape,))
        r = _minuet(seed=13)
        traj[shape] = r.plan.figurations[0].gait_variant.register_targets
    net = {s: t[-1] - t[0] for s, t in traj.items()}
    assert net["rising"] > 0 > net["falling"], (
        f"a rising piece must net upward and a falling piece downward; got {net}"
    )
    n: int = len(traj["arch"])
    peak: int = max(range(n), key=lambda i: traj["arch"][i])
    trough: int = min(range(n), key=lambda i: traj["valley"][i])
    assert 0 < peak < n - 1, f"arch must peak in the piece interior; {traj['arch']}"
    assert 0 < trough < n - 1, f"valley must trough in the interior; {traj['valley']}"


def check_register_varies(monkeypatch) -> None:
    """Seed-drawn register makes a REAL difference: with the contour held, a low
    register_offset places the whole piece lower than a high one. Falsifiable: if
    register were inert (octave-absorbed, the reverted target-offset attempt), the
    trajectory means would not separate."""
    monkeypatch.setattr(periodic, "PERIODIC_USE_MELODY_CORE", True)
    monkeypatch.setattr(periodic, "GAIT_CONTOURS", ("arch",))
    means: dict[int, float] = {}
    for off in (min(periodic.GAIT_REGISTER_OFFSETS), max(periodic.GAIT_REGISTER_OFFSETS)):
        monkeypatch.setattr(periodic, "GAIT_REGISTER_OFFSETS", (off,))
        r = _minuet(seed=13)
        traj = r.plan.figurations[0].gait_variant.register_targets
        means[off] = sum(traj) / len(traj)
    lo_off, hi_off = min(means), max(means)
    assert means[hi_off] > means[lo_off], (
        f"a higher register_offset must place the piece higher; got {means}"
    )


def check_harmony_varies(monkeypatch) -> None:
    """Seed-drawn harmony makes a REAL difference: different seeds draw different
    progression cycles, so the root-degree progression differs. Falsifiable: a
    single-cycle harmony would give identical progressions across seeds."""
    monkeypatch.setattr(periodic, "PERIODIC_USE_MELODY_CORE", True)
    progs: set[tuple[int, ...]] = set()
    for seed in (1, 13, 42, 3331):
        r = _minuet(seed=seed)
        progs.add(tuple(r.plan.figurations[0].progression))
    assert len(progs) >= 2, (
        f"different seeds must draw different harmonic progressions; got {progs}"
    )


def check_density_varies(monkeypatch) -> None:
    """Seed-drawn density makes a REAL difference: a sparse draw yields markedly
    fewer melody notes than a busy draw. Falsifiable: a fixed cell count would give
    the same note total whatever the draw."""
    monkeypatch.setattr(periodic, "PERIODIC_USE_MELODY_CORE", True)
    counts: dict[int, int] = {}
    for d in (2, 6):
        monkeypatch.setattr(periodic, "GAIT_DENSITY_CHOICES", (d,))
        r = _minuet(seed=13)
        mv = min(n.voice for n in r.notes)
        counts[d] = sum(1 for n in r.notes if n.voice == mv)
    assert counts[6] > counts[2] * 1.3, (
        f"a busy density must yield markedly more melody notes than a sparse one; "
        f"got {counts}"
    )


def check_cadence_varies(monkeypatch) -> None:
    """Seed-drawn cadences make a REAL difference: across seeds the medial cadence's
    (type, suspension, tells) varies. Falsifiable: an all-PAC table would give one
    fixed medial cadence for every seed."""
    monkeypatch.setattr(periodic, "PERIODIC_USE_MELODY_CORE", True)
    medials: set[tuple] = set()
    for seed in (1, 13, 42, 3331, 7):
        r = _minuet(seed=seed)
        med = min(r.plan.cadences, key=lambda c: c.bar)
        medials.add((med.cadence_type, med.suspension, med.tells))
    assert len(medials) >= 2, (
        f"the medial cadence must vary across seeds; got {medials}"
    )


def check_development_half_differs_from_opening(monkeypatch) -> None:
    """Stage 2: the binary's second half is a DEVELOPMENT -- it opens its head on
    the dominant and climaxes higher, so it is not a verbatim repeat of the
    opening half (the operator's 'same tune repeated, no key transposition').
    Falsifiable: before the develop flag the two halves rendered identical."""
    monkeypatch.setattr(periodic, "PERIODIC_USE_MELODY_CORE", True)
    r = _minuet()  # total_bars=20 -> two 8-bar half-spans
    spans = sorted(r.plan.figurations, key=lambda f: f.start_bar)
    assert len(spans) >= 2, "the full binary must have at least two figuration spans"
    assert [s.melody_develops for s in spans] == [False] + [True] * (len(spans) - 1), (
        "only the opening span is not a development; every later span develops"
    )
    mv = min(n.voice for n in r.notes)

    def half(sp) -> tuple:
        lo = (sp.start_bar - 1) * Fraction(3, 4)
        return tuple(
            n.pitch for n in sorted(r.notes, key=lambda n: n.onset)
            if n.voice == mv and lo <= n.onset < lo + sp.bars * Fraction(3, 4)
        )

    assert half(spans[0]) != half(spans[1]), (
        "the development half must differ from the opening half (it did not -- "
        "the verbatim-repeat regression is back)"
    )


def check_on_path_audition_piece_is_fault_clean(monkeypatch) -> None:
    """Mirror of check_minuet_gait_renders_fault_clean: the ON-path audition piece
    (seed 42, the 8-bar-half scale) has no hard faults -- the melody core's line
    plus the inherited bass stay clean."""
    monkeypatch.setattr(periodic, "PERIODIC_USE_MELODY_CORE", True)
    r = _minuet()
    errors = [f for f in r.faults if f.severity == "error"]
    assert errors == [], (
        f"the ON-path audition minuet must be hard-fault clean, got "
        f"{[(f.kind, getattr(f, 'detail', None)) for f in errors]}"
    )
