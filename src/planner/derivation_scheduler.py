"""Compose a piece's derivation ledger -- whole-piece-aware planning (ruling 2026-07-21).

The schedule is COMPOSED per seed, never copied from an exemplar. Mined ground (five
little preludes) fixes the region structure and the constraints; the choices are
content_rng draws. Two operator rulings shape it beyond the mined maps:

- TWO distinct roots, not one reworked subject: A = the subject HEAD, B = the
  countersubject BODY (a melodically independent line, deployed as figuration NOT an
  imitative answer -- a prelude is not imitative). Both rhythmically distinct (the CS
  is scored sparser + dovetailing).
- A GENERATIONAL TREE, not everything hung off the roots: derived ideas enter a live
  material POOL and PARENT later ones -- C<-A, D<-B, then E<-C, F<-D -- in swapping
  voices, so the material deepens instead of repeating. No idea squats (<= ~4 bars),
  the texture churns (dialogue/parallel give the follower motion), no held-drone
  minims in the body, and no accidental exact repetition (a would-be duplicate is
  perturbed). Rhythm enrichment is corpus-idiomatic 16th subdivision, never dotted.

Regions (`derivation_regions`): OPENING (state+echo), DEVELOPMENT (grow the tree over a fifths
walk), RETURN (recall the pool over the dominant), REPRISE (home), CODA (diminished drive), one
phase function each over the ledger under construction (`derivation_pool.LedgerDraft`; split for
M008 at S1.0 C6b, the content_rng draws in their one order). Identity figures (echo/seq/recall) carry a render pin
to their source bar (the trace is what the music plays). The prelude_derivation Form that read
it was deleted at T1; vm_migration.md S5.6 records the genre line that restores it.
"""
from dataclasses import replace

from common.constants import FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_PARALLEL
from common.domain import GestureCell
from planner.cell_transforms import can_diminish, diminish_cell
from planner.derivation_pool import LedgerDraft, Pool, churn_family, new_idea_cell
from planner.derivation_regions import DerivationRegions, assert_return_in_one_away_key, derivation_regions
from planner.material_ledger import LedgerEntry, derived_fraction
from rng import RngSource

_DEV_END_NOVELTY_FRAC: float = 0.6   # no new ROOT idea after this (mined max 0.60)
_DERIVED_FLOOR: float = 0.7          # mined derived-fraction minimum (BWV 941 = 0.71)
_NOVELTY_EPSILON: float = 1e-9       # the novelty gate's float comparison slack
_TONIC: int = 1
_DOMINANT: int = 5
_FIFTH_DOWN: int = 3                 # a diatonic fifth down, mod 7
_DEGREES: int = 7
_MIN_GENERATIONS: int = 2            # the tree must deepen: E<-C / F<-D
# The body/coda use only MOVING textures (no held-drone gesture -> no minims). The
# opening states A over the dialogue peer (BWV 926 opens figure + moving bass, never a
# drone). The coda alternates the two moving textures under the diminished drive.
_CODA_FAMILIES: tuple[str, ...] = (FIGURE_FAMILY_PARALLEL, FIGURE_FAMILY_DIALOGUE)


def _wrap(degree: int) -> int:
    return ((degree - 1) % _DEGREES) + 1


def build_derivation_ledger(
    *, head: GestureCell, cs_body: GestureCell, body_end: int,
    key_journey: list[tuple[int, str]], content_rng: "RngSource",
) -> list[LedgerEntry]:
    """The whole body's derivation chain, one entry per bar (the final cadence owns the
    bars past ``body_end``). Deterministic per seed (A005). The ``key_journey`` (home ->
    dominant -> home, anchored by ``plan_spine`` to these same regions) is threaded so each
    key area OPENS on its LOCAL tonic (the departure + reprise bars are reset to degree 1)
    and the RETURN prolongs the dominant, resolving v->i into the home reprise. The degree
    is a scale degree of the bar's LOCAL key (the grid keys each bar by ``key_at_bar``), so
    a bar's harmony travels with the journey while its derivation (figure/source/cell) does not."""
    regions: DerivationRegions = derivation_regions(body_end=body_end)
    assert_return_in_one_away_key(regions=regions, key_journey=key_journey)
    led = LedgerDraft()
    a_idx, b_idx = _opening(led=led, head=head, cs_body=cs_body)
    prev_family: str = _develop(led=led, dev_end=regions.dev_end, rng=content_rng)
    _recall(led=led, ret_end=regions.ret_end, prev_family=prev_family, rng=content_rng)
    reprise: int = led.put(figure="recall", source=a_idx, cell=head, degree=_TONIC, anchor=1)
    led.put(figure="echo", source=reprise, cell=head, degree=_TONIC, anchor=1)
    _coda(led=led, body_end=body_end, sources=(b_idx, a_idx))
    # Open each key area on its LOCAL tonic: force the departure + reprise bars to degree 1
    # so the modulation is heard arriving. Only the harmonic root changes -- the derivation
    # (figure/source/cell) is untouched, so the tree and the trace stay intact.
    for area_start, _key in key_journey:
        if area_start > 1:
            led.entries[area_start - 1] = replace(led.entries[area_start - 1], degree=_TONIC)
    _assert_mined(entries=led.entries, body_end=body_end, pool=led.pool)
    return led.entries


def _opening(*, led: LedgerDraft, head: GestureCell, cs_body: GestureCell) -> tuple[int, int]:
    """State A and echo it audibly (pinned); introduce B (the CS body) early over the moving dialogue peer,
    then move it. B is a distinct figuration idea (NOT an imitative answer, ruling 2026-07-21); the figure
    stays in voice 0 and the follower moves as the dialogue counter-line. The two roots' indices."""
    a_idx: int = led.pool.add(led.put(figure="state", source=None, cell=head, degree=_TONIC), gen=0)
    led.put(figure="echo", source=a_idx, cell=head, degree=_TONIC, anchor=1)
    b_idx: int = led.pool.add(led.put(figure="state", source=None, cell=cs_body, degree=_DOMINANT), gen=0)
    led.put(figure="seq", source=b_idx, cell=cs_body, degree=_wrap(_DOMINANT - 1), anchor=led.entries[b_idx].bar)
    return a_idx, b_idx


def _develop(*, led: LedgerDraft, dev_end: int, rng: "RngSource") -> str:
    """Grow the tree: derive a NEW idea from a pool parent (deepening), deploy it, develop it in the next
    bar; texture + hand churn each pair. The last pair's texture."""
    degree: int = _wrap(_DOMINANT - 1)
    prev_family: str = FIGURE_FAMILY_DIALOGUE
    while len(led.entries) < dev_end:                    # bounded: put() grows entries
        parent: int = led.pool.draw_parent(rng=rng)
        figure, cell = new_idea_cell(parent=led.entries[parent].cell, rng=rng)
        cell = led.pool.perturb(cell=cell, rng=rng)      # no accidental exact repeat
        family: str = churn_family(prev=prev_family, rng=rng)
        degree = _wrap(degree + _FIFTH_DOWN)
        c: int = led.pool.add(led.put(figure=figure, source=parent, cell=cell, family=family, degree=degree),
                              gen=led.pool.gen_of(parent) + 1)
        if len(led.entries) < dev_end:                   # develop it immediately (mined)
            led.put(figure="seq", source=c, cell=cell, family=family, degree=_wrap(degree - 1),
                    anchor=led.entries[c].bar)
        prev_family = family
    return prev_family


def _recall(*, led: LedgerDraft, ret_end: int, prev_family: str, rng: "RngSource") -> None:
    """RETURN: recall pool ideas IN the dominant key (the excursion), a LOCAL tonic prolongation ending on the
    local tonic so the return to the home reprise is a v->i. recall on the local tonic, seq a diatonic STEP
    below -- the development's proven step-adjacent pair re-anchored on degree 1: a step keeps consecutive
    bars' seated pitches distinct (a fifth-apart pair such as 1&5 shares a chord tone the register-targeted
    spun seat collapses into a literal repeat). Re-textured through the SAME highlight policy as the
    development; `prev_family` threads the dev->return seam so no parallel patch straddles it into a wall."""
    while len(led.entries) < ret_end:                    # bounded: put() grows entries
        src: int = led.pool.draw_any(rng=rng)
        family: str = churn_family(prev=prev_family, rng=rng)
        p: int = led.put(figure="recall", source=src, cell=led.entries[src].cell, family=family,
                         degree=_TONIC, anchor=led.entries[src].anchor or led.entries[src].bar)
        if len(led.entries) < ret_end:
            led.put(figure="seq", source=p, cell=led.entries[p].cell, family=family,
                    degree=_wrap(_TONIC - 1), anchor=led.entries[p].bar)
        prev_family = family


def _coda(*, led: LedgerDraft, body_end: int, sources: tuple[int, int]) -> None:
    """CODA: the diminished DRIVE into the one cadence (diminish when on-grid, else restate the already-fast
    material); the two roots (B, then A) and the two moving textures alternate per pair."""
    coda_i: int = 0
    degree: int = _wrap(_TONIC + 2)
    while len(led.entries) < body_end:                   # bounded: put() grows entries
        src: int = sources[coda_i % 2]
        drive: bool = can_diminish(cell=led.entries[src].cell)
        family: str = _CODA_FAMILIES[coda_i % 2]
        d: int = led.put(
            figure="diminish" if drive else "restate", source=src,
            cell=diminish_cell(cell=led.entries[src].cell) if drive else led.entries[src].cell,
            family=family, degree=degree)
        if len(led.entries) < body_end:
            led.put(figure="seq", source=d, cell=led.entries[d].cell, family=family,
                    degree=_wrap(degree - 1), anchor=led.entries[d].bar)
        degree = _wrap(degree - 2)
        coda_i += 1


def _assert_mined(*, entries: list[LedgerEntry], body_end: int, pool: Pool) -> None:
    """Falsifiable enforcement of the mined + operator constraints (E007)."""
    assert len(entries) == body_end, (
        f"derivation scheduler tiled {len(entries)} bars, expected {body_end}."
    )
    roots: list[int] = [i for i, e in enumerate(entries) if e.source is None]
    assert (max(roots) + 1) / body_end <= _DEV_END_NOVELTY_FRAC + _NOVELTY_EPSILON, (
        f"a root idea appears at bar {max(roots) + 1} of {body_end}, past the novelty gate."
    )
    assert derived_fraction(entries=entries) >= _DERIVED_FLOOR, (
        f"only {derived_fraction(entries=entries):.2f} of bars derive (floor {_DERIVED_FLOOR})."
    )
    families: set[str] = {e.family for e in entries}
    assert families == {FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_PARALLEL}, (
        f"texture set {sorted(families)} != the two moving textures -- the MINIM GUARD "
        f"(operator 2026-07-21: 'not a minim anywhere'): the body must be all moving "
        f"textures (dialogue/parallel), never the held-drone gesture, and use both."
    )
    assert pool.max_gen() >= _MIN_GENERATIONS, (
        f"derivation tree too shallow (max generation {pool.max_gen()}); the pool is not "
        f"deepening -- E<-C / F<-D never happened."
    )
