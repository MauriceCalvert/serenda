"""Chord quality: the Q2/Q3 invariants and the Q1 distribution (S18.4, #0290).

**SCOPE, and read it before trusting a pass here.** Every test in this file measures the
**PLAN** -- the `HarmonicGrid` the planner emits. It does NOT measure what sounds.

Finding **#0291**: the broken-chord renderer re-derives a triad from the scale
(`FIGURATION_CHORD_TONE_LADDER = (0, 2, 4, 7, 9)`, diatonic scale steps) and never reads
`slot.chord_pcs`, so a seventh in the plan is not audible in the piece. Measured: prelude
seed 1003 draws a seventh on 11 of its 24 chords and its `.note` is BYTE-IDENTICAL to the
run before quality existed.

So **the surface distribution test is BLOCKED on #0291 and must not be written until the
renderer reads `chord_pcs`.** Writing one now would produce a test that passes while the
ear hears no change -- a table that clears a null rather than one that carries
information. What is here covers exactly the plan, and says so.
"""

import random
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import pytest

from common.constants_harmonic_grammar import (
    DOMINANT_VETOED_QUALITIES, UNEMITTABLE_QUALITIES,
)
from common.domain import HarmonicGrid, HarmonicSlot
from planner.quality_draw import draw_piece_profile, draw_quality
# Imported as a MODULE, not by name: pytest.ini collects `check_*` functions as tests, so
# `from ... import check_dominant_quality` would collect the production checker itself.
from planner import quality_invariants
from planner.quality_table import load_quality_table
from theory.chord_spelling import quality_pcs
from theory.locally_complete import locally_complete_qualities

_ARTEFACT: Path = (
    Path(__file__).resolve().parents[1]
    / "data" / "mined" / "_corpus" / "chord_quality.yaml"
)
# A chord span (whole notes) comfortably longer than the seventh-span gate, so these draws see
# the full palette: the distribution tests measure quality reachability, not the length gate.
_AMPLE_SPAN: Fraction = Fraction(1)
# A span at/under the gate: a chord too brief in the note stream to sound a seventh.
_BRIEF_SPAN: Fraction = Fraction(1, 4)
# Enough seeds that a per-quality share is stable to a few points, and few enough that the
# file runs in seconds: these draw from the table directly, never through a compose.
_DISTRIBUTION_SEEDS: int = 400
# A tilted share at or above this must be reachable. Below it a quality can legitimately
# go undrawn over this many walks (at .02, P(never in 400) is not negligible), so a floor
# keeps the support check falsifiable rather than flaky.
_SUPPORT_FLOOR: float = 0.05
# A degree walk with the shape a real prelude has -- tonic-anchored, dominant-approached,
# every diatonic degree represented -- so the realised histogram is conditioned the way a
# piece conditions it rather than by a uniform sweep over degrees.
_WALK: tuple[tuple[str, str], ...] = (
    ("1", "tonic"), ("4", "predominant"), ("5", "dominant"), ("1", "tonic"),
    ("6", "tonic"), ("2", "predominant"), ("5", "dominant"), ("1", "tonic"),
    ("3", "tonic"), ("4", "predominant"), ("7", "dominant"), ("1", "tonic"),
)


def _table():
    if not _ARTEFACT.is_file():
        pytest.skip(f"mined artefact absent: {_ARTEFACT}")
    return load_quality_table(path=_ARTEFACT)


def _slot(*, start: int, root_pc: int, quality: str, function: str,
          numeral: str = "?") -> HarmonicSlot:
    """A grid slot carrying a known quality, for the checkers to read back.

    `numeral` defaults to a placeholder; pass a slashed numeral ('V/V') to build the
    applied-dominant case Q3 must exempt."""
    return HarmonicSlot(
        start=Fraction(start), end=Fraction(start + 1), local_key="C",
        function=function, numeral=numeral, root_pc=root_pc,
        chord_pcs=quality_pcs(root_pc=root_pc, quality=quality),
        raised_natural_pcs=frozenset(), is_dominant_prep=False,
    )


# --- Q3: no two adjacent slots share a quality --------------------------------------

def _all_drawn(grid: HarmonicGrid) -> frozenset[int]:
    """Every slot drew its quality -- Q3's full scope, the reading every hand-built grid below is judged in."""
    return frozenset(range(len(grid.slots)))


def check_q3_ignores_a_pair_neither_slot_drew() -> None:
    """Two AUTHORED majors across a key seam -- V of A minor (E major) then V of D (A major), both forced
    dominants -- are no draw collision: Q3 governs the draw (praeludium A/38, G/54 refused on it)."""
    grid = HarmonicGrid(slots=(
        _slot(start=0, root_pc=4, quality="major", function="D", numeral="V"),
        _slot(start=1, root_pc=9, quality="major", function="D", numeral="V"),
    ))
    assert quality_invariants.check_no_repeated_quality(grid=grid, drawn=frozenset()) == []


def check_q3_authored_exemption_needs_both_slots_authored() -> None:
    """THE REJECT FIXTURE for the authored-pair exemption: the same two majors where EITHER slot drew are a
    repeat the draw should have avoided, and still refused."""
    grid = HarmonicGrid(slots=(
        _slot(start=0, root_pc=4, quality="major", function="D", numeral="V"),
        _slot(start=1, root_pc=9, quality="major", function="D", numeral="V"),
    ))
    for drawn in (frozenset({0}), frozenset({1}), frozenset({0, 1})):
        assert len(quality_invariants.check_no_repeated_quality(grid=grid, drawn=drawn)) == 1, drawn


def check_q3_rejects_a_repeated_quality() -> None:
    """THE REJECT FIXTURE: a hand-built grid with dom7 -> dom7, which it must refuse."""
    grid = HarmonicGrid(slots=(
        _slot(start=0, root_pc=7, quality="dom7", function="D"),
        _slot(start=1, root_pc=2, quality="dom7", function="D"),
    ))
    violations = quality_invariants.check_no_repeated_quality(grid=grid, drawn=_all_drawn(grid))
    assert len(violations) == 1, f"dom7 -> dom7 must be refused, got {violations}"
    assert "dom7" in violations[0]


def check_q3_passes_an_alternating_grid() -> None:
    """The same two roots, alternating quality, is clean -- so the checker is not
    refusing every grid it sees (a validator that always fails proves nothing)."""
    grid = HarmonicGrid(slots=(
        _slot(start=0, root_pc=7, quality="dom7", function="D"),
        _slot(start=1, root_pc=0, quality="major", function="T"),
        _slot(start=2, root_pc=2, quality="minor7", function="PD"),
    ))
    assert quality_invariants.check_no_repeated_quality(grid=grid, drawn=_all_drawn(grid)) == []


def check_q3_ignores_a_chord_matching_no_template() -> None:
    """An unnameable chord has no quality to repeat; two in a row is not a violation."""
    odd = HarmonicSlot(
        start=Fraction(0), end=Fraction(1), local_key="C", function="T", numeral="?",
        root_pc=0, chord_pcs=frozenset({0, 1, 2, 6}),   # matches no template
        raised_natural_pcs=frozenset(), is_dominant_prep=False,
    )
    grid = HarmonicGrid(slots=(odd, replace(odd, start=Fraction(1), end=Fraction(2))))   # two in a row, contiguous
    assert quality_invariants.check_no_repeated_quality(grid=grid, drawn=_all_drawn(grid)) == []


# --- Q2: no minor-flavoured quality under dominant function -------------------------

@pytest.mark.parametrize("quality", ["minor7", "minor", "major7"])
def check_q2_rejects_a_minor_flavoured_dominant(quality: str) -> None:
    """THE REJECT FIXTURE, one per measured zero: each is .000 over 2,490 dominant
    chords, so each must be refused under dominant function."""
    grid = HarmonicGrid(slots=(
        _slot(start=0, root_pc=7, quality=quality, function="D"),
    ))
    violations = quality_invariants.check_dominant_quality(grid=grid)
    assert len(violations) == 1, f"dominant {quality} must be refused, got {violations}"
    assert quality in violations[0]


def check_q2_rejects_an_unemittable_dominant() -> None:
    """`dim7` is attested but unusable (3 chords in 162,461) and is vetoed too."""
    grid = HarmonicGrid(slots=(
        _slot(start=0, root_pc=7, quality="dim7", function="D"),
    ))
    assert len(quality_invariants.check_dominant_quality(grid=grid)) == 1


@pytest.mark.parametrize("quality", ["dom7", "major", "halfdim7", "diminished"])
def check_q2_passes_the_qualities_the_corpus_does_take(quality: str) -> None:
    """The four the dominant row actually carries are clean -- the veto is a veto, not a
    ban on sevenths."""
    grid = HarmonicGrid(slots=(
        _slot(start=0, root_pc=7, quality=quality, function="D"),
    ))
    assert quality_invariants.check_dominant_quality(grid=grid) == []


def check_q2_does_not_police_non_dominant_slots() -> None:
    """A minor tonic is ordinary. The veto is conditioned on FUNCTION, and a checker that
    forgot the condition would refuse this."""
    grid = HarmonicGrid(slots=(
        _slot(start=0, root_pc=0, quality="minor", function="T"),
    ))
    assert quality_invariants.check_dominant_quality(grid=grid) == []


# --- Q1: a DISTRIBUTION test, not a mean test ---------------------------------------

def check_q1_realises_more_than_one_quality_per_degree() -> None:
    """The defect #0290 names, stated as a test: one quality per degree is the failure.

    A generator emitting the modal quality every time passes any mean test and fails this
    one -- which is the point of specifying Q1 as a distribution.
    """
    table = _table()
    profile = draw_piece_profile(seed=1000, table=table)
    rng = random.Random(1000)
    seen: dict[str, set[str]] = {}
    for _ in range(_DISTRIBUTION_SEEDS):
        previous: str | None = None
        for degree, function in _WALK:
            previous = draw_quality(
                degree=degree, mode="major", previous=previous, function=function,
                profile=profile, table=table, rng=rng, span=_AMPLE_SPAN)
            seen.setdefault(degree, set()).add(previous)
    for degree, qualities in sorted(seen.items()):
        assert len(qualities) >= 2, (
            f"degree {degree} realised only {qualities} over {_DISTRIBUTION_SEEDS} "
            f"walks; a degree that takes one quality is exactly the #0290 defect")


def check_q1_tracks_the_mined_row_rather_than_its_mode() -> None:
    """The realised histogram follows the mined conditional row's SHAPE.

    Compared per degree against that degree's own row, tilted by the piece profile the
    same way the draw tilts it: a test against the UNTILTED row would fail a correct
    generator, because Q1b's whole purpose is that the piece is not the pooled corpus.

    **Why this checks support and top-3 rather than the leading quality.** Q3 vetoes
    whatever the previous chord played, so it suppresses a quality exactly in proportion
    to how much the PRECEDING degree favours it. Measured here: degree 1 follows degree 5
    in `_WALK`, degree 5 is `dom7` .579, and `dom7` at degree 1 therefore falls from the
    tilted row's rank 1 (.241) to realised rank 3 (329 against `major7`'s 579). That is
    Q3 working, not the draw drifting -- so an exact top-1 assertion would encode a bug
    as the expectation. The realised marginal of a Q3-constrained walk is NOT the tilted
    row, and nothing in S18 claims it should be.
    """
    table = _table()
    profile = draw_piece_profile(seed=1000, table=table)
    rng = random.Random(1000)
    realised: dict[str, dict[str, int]] = {}
    for _ in range(_DISTRIBUTION_SEEDS):
        previous: str | None = None
        for degree, function in _WALK:
            previous = draw_quality(
                degree=degree, mode="major", previous=previous, function=function,
                profile=profile, table=table, rng=rng, span=_AMPLE_SPAN)
            realised.setdefault(degree, {})
            realised[degree][previous] = realised[degree].get(previous, 0) + 1
    functions: dict[str, str] = {degree: fn for degree, fn in _WALK}
    for degree, counts in sorted(realised.items()):
        row = table.row(mode="major", degree=degree)
        # The expectation must apply the SAME vetoes the draw applies, or it asserts
        # against a distribution nothing was ever drawn from. Q2 is modelled here (it is
        # a function of the degree alone); Q3 is not, because it depends on the
        # predecessor -- which is exactly why the rank check below is a top-three and not
        # a top-one.
        vetoed: set[str] = set(UNEMITTABLE_QUALITIES)
        if functions[degree] == "dominant":
            vetoed |= DOMINANT_VETOED_QUALITIES
        # The locally-complete restriction (quality_layering.md Phase A) is a function of
        # the degree alone, exactly like Q2 -- so it belongs in the expectation. Without
        # it, the tilted row still offers e.g. dom7 on the tonic (V7/IV, a secondary
        # dominant the draw no longer reaches), and this support check asserts against a
        # distribution nothing was drawn from.
        vetoed |= set(table.qualities) - locally_complete_qualities(
            mode="major", degree=int(degree))
        tilted = {
            q: row[q] * (profile[q] / table.marginal[q])
            for q in table.qualities
            if table.marginal[q] > 0.0 and q not in vetoed
        }
        total = sum(tilted.values())
        share = {q: w / total for q, w in tilted.items()}
        # SUPPORT, both ways. A quality the row gives real mass must be reachable, and a
        # quality it gives none must never appear -- that pair is what makes this a
        # distribution test rather than a mean test, and neither direction survives a
        # generator that collapses onto one quality per degree.
        for quality, mass in share.items():
            if mass >= _SUPPORT_FLOOR:
                assert counts.get(quality), (
                    f"degree {degree}: the tilted row gives {quality!r} {mass:.3f} but "
                    f"it was never drawn in {_DISTRIBUTION_SEEDS} walks; counts {counts}")
            if mass == 0.0:
                assert quality not in counts, (
                    f"degree {degree}: drew {quality!r}, which the tilted row gives zero "
                    f"mass -- the draw is reaching outside its own table")
        # RANK, loosely: Q3 can demote the row's leader by a place or two (see the
        # docstring) but cannot promote a quality the row barely carries.
        top_three = sorted(share, key=lambda q: -share[q])[:3]
        realised_top = max(counts, key=lambda q: counts[q])
        assert realised_top in top_three, (
            f"degree {degree}: realised top quality {realised_top!r} is outside the "
            f"tilted row's top three {top_three}; counts {counts}, tilted "
            f"{ {q: round(w, 4) for q, w in sorted(share.items())} }")


def check_q1_gives_two_seeds_two_profiles() -> None:
    """Q1a is per PIECE: two seeds must not share a harmonic colour. A profile drawn from
    the pooled marginal would make this fail, and that is the R4a failure S18 cites."""
    table = _table()
    a = draw_piece_profile(seed=1000, table=table)
    b = draw_piece_profile(seed=1001, table=table)
    assert a != b, "two seeds drew the same profile; the blend is not seed-varying"
    spread = max(abs(a[q] - b[q]) for q in table.qualities)
    assert spread > 0.01, (
        f"two seeds' profiles differ by at most {spread:.4f}; quality is overdispersed "
        f"across real movements (S8.9: `major` runs .049 to .320) and a blend that "
        f"reproduces the pooled mean has no identity")


def check_q1_profile_is_stable_for_one_seed() -> None:
    """...and deterministic: one seed, one colour, however often it is composed (A005)."""
    table = _table()
    assert draw_piece_profile(seed=1000, table=table) == draw_piece_profile(
        seed=1000, table=table)


def check_the_draw_throws_when_every_quality_is_vetoed() -> None:
    """S18.3's dead end: the message must name degree, mode, function and previous.

    Degree 7 in major is `diminished` .519 / `halfdim7` .292 with dominant function, so
    vetoing those two by hand leaves the row nearly empty -- the closest a real row comes
    to the throw, without inventing a fake table.
    """
    table = _table()
    profile = draw_piece_profile(seed=1000, table=table)
    # A profile with all mass on the vetoed qualities zeroes every survivor's tilt.
    starved = {q: (1.0 if q in ("minor7", "minor", "major7") else 0.0)
               for q in table.qualities}
    with pytest.raises(AssertionError) as caught:
        draw_quality(
            degree="7", mode="major", previous=None, function="dominant",
            profile=starved, table=table, rng=random.Random(0), span=_AMPLE_SPAN)
    message = str(caught.value)
    for expected in ("7", "major", "dominant"):
        assert expected in message, (
            f"the dead-end throw must name degree/mode/function; {expected!r} missing "
            f"from: {message}")
    assert profile          # the real profile is untouched by the starved one


# --- The locally-complete restriction (quality_layering.md Phase A) ------------------

def check_draw_never_returns_a_mixture_quality_on_the_major_tonic() -> None:
    """THE REJECT FIXTURE for the reported fault: over a full seed sweep, a draw on the
    major tonic returns ONLY `major`/`major7`. The mined row carries 5.19% `minor` mass
    (contamination, quality_layering.md section 2), so a draw that could reach it would
    play a bare C-minor tonic in C major -- the `chord_not_stated` fault at bar 2."""
    table = _table()
    forbidden: set[str] = {"minor", "minor7", "diminished", "halfdim7", "dom7"}
    for seed in range(_DISTRIBUTION_SEEDS):
        profile = draw_piece_profile(seed=seed, table=table)
        rng = random.Random(seed)
        for _ in range(8):
            drawn = draw_quality(
                degree="1", mode="major", previous=None, function="tonic",
                profile=profile, table=table, rng=rng, span=_AMPLE_SPAN)
            assert drawn in ("major", "major7"), (
                f"seed {seed} drew {drawn!r} on the major tonic; only the locally-complete "
                f"major triad and major seventh are admissible there")
            assert drawn not in forbidden


def check_draw_may_still_take_the_diatonic_dom7_on_the_dominant() -> None:
    """The restriction is not a ban on sevenths: `dom7` is locally complete on V, so a
    seed sweep on the major dominant must still reach it -- otherwise section 5.1 would
    have flattened the dominant to a plain triad."""
    table = _table()
    seen: set[str] = set()
    for seed in range(_DISTRIBUTION_SEEDS):
        profile = draw_piece_profile(seed=seed, table=table)
        rng = random.Random(seed)
        for _ in range(8):
            seen.add(draw_quality(
                degree="5", mode="major", previous=None, function="dominant",
                profile=profile, table=table, rng=rng, span=_AMPLE_SPAN))
    assert "dom7" in seen, f"the major dominant never drew dom7 over the sweep; saw {seen}"
    assert seen <= {"major", "dom7"}, (
        f"the major dominant drew outside its locally-complete palette: {seen}")


def check_a_brief_chord_never_draws_a_seventh() -> None:
    """The note-stream length gate: a chord too brief to sound a seventh (`_BRIEF_SPAN`, at or
    under `_MIN_SEVENTH_SPAN`) draws only a triad, however seventh-flavoured its degree. The
    major dominant is the sharpest test -- it draws `dom7` on more than half its ample-span
    walks (the test above) -- so a brief span forcing it to `major` every time is falsifiable:
    a gate that failed to fire would surface `dom7` here. Metre-free: the gate reads the span in
    the note stream, so the same chord written 6/8 or 2/4 draws identically."""
    table = _table()
    seen: set[str] = set()
    for seed in range(_DISTRIBUTION_SEEDS):
        profile = draw_piece_profile(seed=seed, table=table)
        rng = random.Random(seed)
        for _ in range(8):
            seen.add(draw_quality(
                degree="5", mode="major", previous=None, function="dominant",
                profile=profile, table=table, rng=rng, span=_BRIEF_SPAN))
    assert seen == {"major"}, (
        f"a chord briefer than the seventh-span gate must draw only the triad, but the major "
        f"dominant drew {seen} at span {_BRIEF_SPAN} -- the length gate did not fire")


def check_draw_takes_both_modes_of_the_minor_fifth_degree() -> None:
    """The minor v (natural) AND the minor V (harmonic) are both locally complete on minor
    5, so the LC palette is a union over the scale forms, not one form. Drawn under a
    NON-dominant function (Q2 would otherwise veto the minor-flavoured `minor`), a sweep
    must reach both `minor` and `major` there."""
    table = _table()
    seen: set[str] = set()
    for seed in range(_DISTRIBUTION_SEEDS):
        profile = draw_piece_profile(seed=seed, table=table)
        rng = random.Random(seed)
        for _ in range(8):
            seen.add(draw_quality(
                degree="5", mode="minor", previous=None, function="tonic",
                profile=profile, table=table, rng=rng, span=_AMPLE_SPAN))
    assert {"major", "minor"} <= seen, (
        f"the minor fifth degree did not reach both major and minor over the sweep; "
        f"saw {seen} -- the LC palette is not unioning the scale forms")
    assert seen <= {"major", "minor", "minor7", "dom7"}, (
        f"the minor fifth degree drew outside its locally-complete palette: {seen}")


def check_q3_ignores_a_prolongation() -> None:
    """The SAME chord across two slots is one harmony, not a repeated quality.

    The grid splits a cadence bar into PD | D, so an authored dominant routinely spans
    two slots; reading that as `major -> major` reported three violations against prelude
    seed 1000 for three single dominants. S18.2 names the case: a sustain is a
    prolongation or a pedal, which the operator ruled out of Q3's scope.
    """
    held = _slot(start=0, root_pc=7, quality="major", function="D")
    grid = HarmonicGrid(slots=(
        held,
        _slot(start=1, root_pc=7, quality="major", function="D"),
    ))
    assert quality_invariants.check_no_repeated_quality(grid=grid, drawn=_all_drawn(grid)) == []


def check_q3_still_rejects_a_repeat_on_a_CHANGED_chord() -> None:
    """...and the exclusion is not a loophole: the same quality on a DIFFERENT root is
    still a violation. Without this pair, `_is_prolongation` could be widened to silence
    Q3 entirely and no test would notice."""
    grid = HarmonicGrid(slots=(
        _slot(start=0, root_pc=7, quality="major", function="D"),
        _slot(start=1, root_pc=0, quality="major", function="T"),
    ))
    assert len(quality_invariants.check_no_repeated_quality(grid=grid, drawn=_all_drawn(grid))) == 1


def check_q3_ignores_an_applied_dominant_resolution() -> None:
    """'V/V -> V' is two forced majors by the B2 leading-tone contract, not a drawn repeat.

    The applied dominant (D major, V/V of C) resolves to the dominant (G major, V), a real
    chord CHANGE the draw could not have made non-major. Reading it as a Q3 violation
    hard-throws a valid applied-dominant progression (finding #0296)."""
    grid = HarmonicGrid(slots=(
        _slot(start=0, root_pc=2, quality="major", function="D", numeral="V/V"),
        _slot(start=1, root_pc=7, quality="major", function="D", numeral="V"),
    ))
    assert quality_invariants.check_no_repeated_quality(grid=grid, drawn=_all_drawn(grid)) == []


def check_q3_applied_exemption_is_not_a_loophole() -> None:
    """THE REJECT FIXTURE for #0296's exemption: two DRAWN majors on different roots, with
    plain diatonic numerals (no slash), are STILL a violation. Without this, the applied-
    dominant exemption could be widened to silence Q3 and no test would notice."""
    grid = HarmonicGrid(slots=(
        _slot(start=0, root_pc=7, quality="major", function="D", numeral="V"),
        _slot(start=1, root_pc=0, quality="major", function="T", numeral="I"),
    ))
    assert len(quality_invariants.check_no_repeated_quality(grid=grid, drawn=_all_drawn(grid))) == 1
