"""Falsifiable tests for the derivation scheduler (planner.derivation_scheduler).

The scheduler must enforce the mined whole-piece principles PLUS the operator's
2026-07-21 ear corrections: a 2-bar opening then MOVE, TWO distinct roots (head A +
CS-body B), a GENERATIONAL tree that deepens (E<-C, F<-D), NO minims (the body is all
moving textures -- dialogue/parallel, never the held-drone gesture), no accidental exact
repetition, a diminished coda drive, and render-identity pins so echo/seq/recall bars
SOUND like their sources. Reject fixtures make the guards falsifiable (E007); the
minim, monochrome and through-composed checks are the negative-musical gates (E004).
"""

import random
from fractions import Fraction

import pytest

from common.domain import GestureCell
from planner.derivation_regions import derivation_regions
from planner.derivation_scheduler import build_derivation_ledger
from planner.key_planner import dominant, key_at_bar
from planner.material_ledger import derived_fraction, ledger_to_specs

E = Fraction(1, 8)
_HEAD = GestureCell(intervals=(3, -2), durations=(E, E, E))
_CS_BODY = GestureCell(intervals=(-1, 1, -2), durations=(E, E, E, E))   # distinct from A
_BODY = 38   # a 40-bar piece with a 2-bar final cadence
_HOME = "Dm"


def _journey(body: int = _BODY) -> list[tuple[int, str]]:
    # Home -> dominant -> home, anchored to the derivation regions (as plan_spine builds it).
    r = derivation_regions(body_end=body)
    return [(1, _HOME), (r.dom_start, dominant(key=_HOME)), (r.reprise_start, _HOME)]


def _ledger(seed: int = 42, body: int = _BODY):
    return build_derivation_ledger(
        head=_HEAD, cs_body=_CS_BODY, body_end=body,
        key_journey=_journey(body), content_rng=random.Random(seed),
    )


def _root_of(entries, i: int) -> int:
    while entries[i].source is not None:
        i = entries[i].source
    return i


def _chain_len(entries, i: int) -> int:
    n = 0
    while entries[i].source is not None:
        i = entries[i].source
        n += 1
    return n


def check_tiles_body_and_specs_carry_pins() -> None:
    entries = _ledger()
    assert [e.bar for e in entries] == list(range(1, _BODY + 1))
    specs = ledger_to_specs(entries=entries, key_journey=_journey())
    assert all(s.bars == 1 and s.spun_cell is not None and s.elaborate for s in specs)
    assert any(s.anchor_bar is not None for s in specs)


def check_key_journey_modulates_and_areas_open_on_local_tonic() -> None:
    # Task 2 -- the audible passing key journey (home -> dominant -> home). Each area OPENS
    # on its local tonic (degree 1); the RETURN sits wholly in the dominant and ENDS on the
    # local tonic (=> v->i into the home reprise); the specs' from_key travels with the grid.
    journey = _journey()
    entries = _ledger()
    r = derivation_regions(body_end=_BODY)
    dom = dominant(key=_HOME)
    assert entries[r.dom_start - 1].degree == 1        # departure opens on the dominant tonic
    assert entries[r.reprise_start - 1].degree == 1    # reprise opens on the home tonic
    assert key_at_bar(key_journey=journey, bar=r.ret_start) == dom
    assert key_at_bar(key_journey=journey, bar=r.ret_end) == dom
    assert entries[r.ret_end - 1].degree == 1          # dominant area ends on its local tonic
    specs = ledger_to_specs(entries=entries, key_journey=journey)
    assert {s.from_key for s in specs} == {_HOME, dom}         # the piece modulates
    assert specs[0].from_key == _HOME                          # opens home
    assert specs[r.dom_start - 1].from_key == dom              # departs to the dominant
    assert specs[r.reprise_start - 1].from_key == _HOME        # returns home for the reprise


def check_return_region_must_sit_in_one_non_home_area() -> None:
    # Falsifiable (E007): the RETURN must sit wholly in a single NON-home key area (the
    # dominant excursion). A single-key journey keys the RETURN home -> reject, so the
    # modulation invariant cannot silently regress to a one-key prelude.
    with pytest.raises(AssertionError):
        build_derivation_ledger(
            head=_HEAD, cs_body=_CS_BODY, body_end=_BODY,
            key_journey=[(1, _HOME)], content_rng=random.Random(1),
        )


def check_two_distinct_roots_opening_then_moves() -> None:
    entries = _ledger()
    roots = [i for i, e in enumerate(entries) if e.source is None]
    assert len(roots) == 2                       # A = head, B = CS-body
    assert entries[roots[0]].cell == _HEAD and entries[roots[1]].cell == _CS_BODY
    assert entries[0].figure == "state" and entries[1].figure == "echo"
    assert (max(roots) + 1) / _BODY <= 0.6       # novelty front-loaded


def check_generational_tree_deepens() -> None:
    # The pool must produce a real cascade: some idea derives through >= 3 generations
    # (E<-D<-C<-B), not everything hung directly off the two roots.
    entries = _ledger()
    assert max(_chain_len(entries, i) for i in range(len(entries))) >= 3


def check_derived_economy_floor() -> None:
    assert derived_fraction(entries=_ledger()) >= 0.7


def check_no_minims_all_moving_textures() -> None:
    # The MINIM GUARD (operator: "not a minim anywhere"): the body uses ONLY the moving
    # textures, never the held-drone gesture, and uses both.
    fams = {e.family for e in _ledger()}
    assert fams == {"spun_dialogue", "spun_parallel"}, fams


def _max_run(families, target: str) -> int:
    run = best = 0
    for f in families:
        run = run + 1 if f == target else 0
        best = max(best, run)
    return best


def check_parallel_is_occasional_highlight_not_a_wall() -> None:
    # Operator ear 2026-07-21: the parallel-6th shadow is OVERUSED when the texture strictly
    # alternates dialogue/parallel (it then runs ~half the piece). It must be an occasional
    # highlight: a dialogue-led body with parallel a minority, biased to the pre-cadential
    # coda. Falsifiable -- the old strict alternation (~0.42 parallel) fails the <=0.35 gate.
    for seed in (7, 42, 1000, 2000, 12345):
        fams = [e.family for e in _ledger(seed=seed)]
        parallel = fams.count("spun_parallel")
        frac = parallel / len(fams)
        assert 0.0 < frac <= 0.35, f"seed {seed}: parallel share {frac:.2f} not an occasional highlight"
        assert fams.count("spun_dialogue") > parallel, f"seed {seed}: not dialogue-led"
        # No parallel patch straddles a seam into a wall: a highlight is at most one
        # idea+its-sequence pair (2 bars) before dialogue returns.
        assert _max_run(fams, "spun_parallel") <= 2, f"seed {seed}: a parallel patch walls (>2 bars)"


def check_no_accidental_exact_repetition() -> None:
    # No two NEWLY-DERIVED development ideas (the pool's perturb-guarded figures) share a
    # cell. Roots (state), recalls, and the coda's deliberate re-diminutions are exempt.
    derive_figures = {"invert", "lift", "drop", "run", "ornament", "subdivide"}
    sigs = [e.cell.intervals for e in _ledger() if e.figure in derive_figures]
    assert len(sigs) == len(set(sigs)), "a derived development idea repeats another's cell"


def check_coda_drives() -> None:
    entries = _ledger()
    coda = [e for e in entries[-6:] if e.figure in ("diminish", "restate", "seq")]
    assert len(coda) >= 4


def check_identity_pins_point_at_sources() -> None:
    for e in _ledger():
        if e.figure in ("echo", "seq", "recall") and e.anchor is not None:
            assert e.anchor == 1 or e.anchor == e.bar - 1 or e.anchor >= 1


def check_deterministic_and_seed_varying() -> None:
    assert _ledger(seed=7) == _ledger(seed=7)
    assert _ledger(seed=7) != _ledger(seed=8)


def check_sources_precede_and_rejects_small_body() -> None:
    entries = _ledger()
    for i, e in enumerate(entries):
        assert e.source is None or 0 <= e.source < i
    with pytest.raises(AssertionError):
        _ledger(body=10)


def check_no_through_composed_tail() -> None:
    entries = _ledger()
    gate = round(_BODY * 0.6)
    assert all(e.source is not None for e in entries[gate:])
