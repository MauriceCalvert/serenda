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

Regions: OPENING (2 bars, state+echo), DEVELOPMENT (grow the tree over a fifths walk),
RETURN (recall the pool over the dominant), REPRISE (home), CODA (diminished drive).
Identity figures (echo/seq/recall) carry a render pin to their source bar (the trace is
what the music plays).
"""
from dataclasses import dataclass, replace

from common.domain import GestureCell
from planner.cell_transforms import (
    can_diminish,
    can_subdivide,
    diminish_cell,
    drop_anchor,
    invert_cell,
    lift_rest,
    ornament_cell,
    step_run,
    subdivide_cell,
)
from planner.derivation_pool import Pool, churn_family
from planner.key_planner import key_at_bar
from planner.material_ledger import LedgerEntry, derived_fraction
from rng import RngSource

_DEV_END_NOVELTY_FRAC: float = 0.6   # no new ROOT idea after this (mined max 0.60)
_DERIVED_FLOOR: float = 0.7          # mined derived-fraction minimum (BWV 941 = 0.71)
_CODA_FRAC: float = 0.18             # the drive into the cadence (926: 39-42 of 48)
_RETURN_FRAC: float = 0.13           # mined return-region share of the body
_MIN_CODA_BARS: int = 4
_MIN_RETURN_BARS: int = 2
_REPRISE_BARS: int = 2               # the reprise restates the opening (bar1) over 2 bars
_OPENING_BARS: int = 4               # state A + echo + state B + seq B
_MIN_HOME_DEV_BARS: int = 2          # keep >= 2 development bars each side of the departure
# The home->dominant departure: mined from the D-minor little preludes (bach.db 926/935/940),
# which leave the home key ~0.19-0.38 of the way in and keep the dominant the tonal centre
# through the middle, returning home ~0.80. 0.35 states the tonic solidly before departing.
_DEPART_FRAC: float = 0.35
_TONIC: int = 1
_DOMINANT: int = 5
_FIFTH_DOWN: int = 3                 # a diatonic fifth down, mod 7
_DIALOGUE: str = "spun_dialogue"
_PARALLEL: str = "spun_parallel"
# The body/coda use only MOVING textures (no held-drone gesture -> no minims). The
# opening states A over the dialogue peer (BWV 926 opens figure + moving bass, never a
# drone). The coda alternates the two moving textures under the diminished drive.
_CODA_FAMILIES: tuple[str, ...] = (_PARALLEL, _DIALOGUE)


def _wrap(degree: int) -> int:
    return ((degree - 1) % 7) + 1


def _new_idea_cell(*, parent: GestureCell, rng: "RngSource") -> tuple[str, GestureCell]:
    """A NEW idea DERIVED from a pool parent -- a related-but-distinct transform (the
    figure names the relationship the trace reports). Rhythm-enriching subdivision when
    the parent supports it (mined: 16th passing motion, never dotted)."""
    figures: list[tuple[str, GestureCell]] = [
        ("invert", invert_cell(cell=parent)),
        ("lift", lift_rest(cell=parent)),
        ("drop", drop_anchor(cell=parent)),
        ("run", step_run(cell=parent, direction=-1)),
        ("ornament", ornament_cell(cell=parent)),
    ]
    if can_subdivide(cell=parent):
        figures.append(("subdivide", subdivide_cell(cell=parent, direction=rng.choice((-1, 1)))))
    return rng.choice(figures)


@dataclass(frozen=True)
class DerivationRegions:
    """The derivation prelude's region boundaries + the modulation-departure bar -- a pure
    function of ``body_end`` and the mined region shares. This is the whole-piece CONSTRAINT
    layer (region structure + tonal anchors), shared by ``plan_spine`` (to anchor the key
    journey) and ``build_derivation_ledger`` (to structure the ledger and open each key area
    on its local tonic), so the tonal plan and the derivation plan cannot drift (L017). Kept
    separate from the prelude's transform FIGURES (whole-piece-development framework: the
    constraints generalise, the figures are per-Form)."""
    dev_end:       int   # last DEVELOPMENT bar
    ret_start:     int   # first RETURN bar (dev_end + 1)
    ret_end:       int   # last RETURN bar
    reprise_start: int   # first REPRISE bar (ret_end + 1) == the home-return key boundary
    dom_start:     int   # the home->dominant departure bar (a DEVELOPMENT bar)


def derivation_regions(*, body_end: int) -> DerivationRegions:
    """Region boundaries + the departure bar for a ``body_end``-bar derivation body."""
    assert body_end >= 12, (
        f"derivation prelude: {body_end} body bars cannot host opening(2) + development "
        f"+ return + reprise(2) + coda(>=4); ask for >= 14 total bars."
    )
    coda_len: int = max(_MIN_CODA_BARS, round(body_end * _CODA_FRAC))
    ret_len: int = max(_MIN_RETURN_BARS, round(body_end * _RETURN_FRAC))
    dev_end: int = body_end - coda_len - _REPRISE_BARS - ret_len
    ret_start: int = dev_end + 1
    ret_end: int = dev_end + ret_len
    reprise_start: int = ret_end + 1
    # Depart into the dominant ~_DEPART_FRAC through the body, clamped to keep >= 2 home
    # development bars before it AND >= 2 dominant development bars after it. When the
    # development is too short to host a mid-departure, fall back to the RETURN region --
    # the dominant excursion is then the recall span (a short-piece degradation).
    lo: int = _OPENING_BARS + _MIN_HOME_DEV_BARS + 1
    hi: int = dev_end - _MIN_HOME_DEV_BARS
    raw: int = round(body_end * _DEPART_FRAC)
    dom_start: int = min(max(raw, lo), hi) if hi >= lo else ret_start
    return DerivationRegions(
        dev_end=dev_end, ret_start=ret_start, ret_end=ret_end,
        reprise_start=reprise_start, dom_start=dom_start,
    )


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
    dev_end, ret_start, ret_end = regions.dev_end, regions.ret_start, regions.ret_end
    home_key: str = key_journey[0][1]
    dom_key: str = key_at_bar(key_journey=key_journey, bar=ret_start)
    assert dom_key == key_at_bar(key_journey=key_journey, bar=ret_end) != home_key, (
        f"derivation prelude: the RETURN region [{ret_start},{ret_end}] must sit wholly in "
        f"ONE non-home key area (the dominant excursion), but the journey {key_journey} keys "
        f"it {key_at_bar(key_journey=key_journey, bar=ret_start)!r}.."
        f"{key_at_bar(key_journey=key_journey, bar=ret_end)!r} (home {home_key!r})."
    )
    entries: list[LedgerEntry] = []
    pool = Pool()

    def put(*, figure: str, source: int | None, cell: GestureCell, family: str = _DIALOGUE,
            role: str = "soprano", degree: int, anchor: int | None = None) -> int:
        entries.append(LedgerEntry(
            bar=len(entries) + 1, figure=figure, source=source, cell=cell,
            family=family, lead_role=role, degree=degree, anchor=anchor,
        ))
        return len(entries) - 1

    # OPENING -- state A, echo it audibly (pinned).
    a_idx: int = pool.add(put(figure="state", source=None, cell=head, degree=_TONIC), gen=0)
    put(figure="echo", source=a_idx, cell=head, degree=_TONIC, anchor=1)
    # Introduce B (the CS body) early over a moving dialogue peer, then move. B is a
    # distinct figuration idea (NOT an imitative answer, ruling 2026-07-21); the figure
    # stays in voice 0 and the follower moves as the dialogue counter-line.
    b_idx: int = pool.add(
        put(figure="state", source=None, cell=cs_body, family=_DIALOGUE, degree=_DOMINANT), gen=0)
    put(figure="seq", source=b_idx, cell=cs_body, family=_DIALOGUE,
        degree=_wrap(_DOMINANT - 1), anchor=entries[b_idx].bar)

    # DEVELOPMENT -- grow the tree: derive a NEW idea from a pool parent (deepening),
    # deploy it, develop it in the next bar; texture + hand churn each pair.
    degree: int = _wrap(_DOMINANT - 1)
    prev_family: str = _DIALOGUE
    while len(entries) < dev_end:                        # bounded: put() grows entries
        parent: int = pool.draw_parent(rng=content_rng)
        figure, cell = _new_idea_cell(parent=entries[parent].cell, rng=content_rng)
        cell = pool.perturb(cell=cell, rng=content_rng)  # no accidental exact repeat
        family: str = churn_family(prev=prev_family, rng=content_rng)
        degree = _wrap(degree + _FIFTH_DOWN)
        c: int = pool.add(put(figure=figure, source=parent, cell=cell, family=family,
                              degree=degree), gen=pool.gen_of(parent) + 1)
        if len(entries) < dev_end:                       # develop it immediately (mined)
            put(figure="seq", source=c, cell=cell, family=family,
                degree=_wrap(degree - 1), anchor=entries[c].bar)
        prev_family = family

    # RETURN -- recall pool ideas IN the dominant key (the excursion, asserted above), a
    # LOCAL tonic prolongation ending on the local tonic so the return to the home reprise is
    # a v->i (the old fixed deg-5 "over the home dominant" is superseded: the tonal-away-ness
    # now lives in the KEY area, not the degree). recall on the local tonic, seq a diatonic
    # STEP below -- re-anchoring the development's proven step-adjacent pair (recall X / seq
    # X-1) onto degree 1: a step keeps consecutive bars' seated pitches distinct (a fifth-apart
    # pair such as 1&5 shares a chord tone the register-targeted spun seat collapses into a
    # literal repeat). Re-textured through the SAME highlight policy as the development
    # (dialogue-led, parallel an occasional highlight); prev_family threads the dev->return
    # seam so no parallel patch straddles it into a wall.
    while len(entries) < ret_end:                        # bounded: put() grows entries
        src: int = pool.draw_any(rng=content_rng)
        family = churn_family(prev=prev_family, rng=content_rng)
        p: int = put(figure="recall", source=src, cell=entries[src].cell, family=family,
                     degree=_TONIC, anchor=entries[src].anchor or entries[src].bar)
        if len(entries) < ret_end:
            put(figure="seq", source=p, cell=entries[p].cell, family=family,
                degree=_wrap(_TONIC - 1), anchor=entries[p].bar)
        prev_family = family

    # REPRISE -- home, audibly the opening again (pinned to bar 1).
    r: int = put(figure="recall", source=a_idx, cell=head, degree=_TONIC, anchor=1)
    put(figure="echo", source=r, cell=head, degree=_TONIC, anchor=1)

    # CODA -- the diminished DRIVE into the one cadence (diminish when on-grid, else
    # restate the already-fast material); hands + gesture/parallel alternate per pair.
    coda_i: int = 0
    degree = _wrap(_TONIC + 2)
    while len(entries) < body_end:                       # bounded: put() grows entries
        src = b_idx if coda_i % 2 == 0 else a_idx
        drive: bool = can_diminish(cell=entries[src].cell)
        family = _CODA_FAMILIES[coda_i % 2]
        d: int = put(
            figure="diminish" if drive else "restate", source=src,
            cell=diminish_cell(cell=entries[src].cell) if drive else entries[src].cell,
            family=family, degree=degree)
        if len(entries) < body_end:
            put(figure="seq", source=d, cell=entries[d].cell, family=family,
                degree=_wrap(degree - 1), anchor=entries[d].bar)
        degree = _wrap(degree - 2)
        coda_i += 1

    # Open each key area on its LOCAL tonic: force the departure + reprise bars to degree 1
    # so the modulation is heard arriving (deg 1 in the bar's local key, keyed by the grid
    # via key_at_bar). The reprise is already deg 1; the departure bar is the audible arrival
    # in the dominant. Only the harmonic root changes -- the derivation (figure/source/cell) is
    # untouched, so the tree and the trace stay intact.
    for area_start, _key in key_journey:
        if area_start > 1:
            entries[area_start - 1] = replace(entries[area_start - 1], degree=_TONIC)

    _assert_mined(entries=entries, body_end=body_end, pool=pool)
    return entries


def _assert_mined(*, entries: list[LedgerEntry], body_end: int, pool: "Pool") -> None:
    """Falsifiable enforcement of the mined + operator constraints (E007)."""
    assert len(entries) == body_end, (
        f"derivation scheduler tiled {len(entries)} bars, expected {body_end}."
    )
    roots: list[int] = [i for i, e in enumerate(entries) if e.source is None]
    assert (max(roots) + 1) / body_end <= _DEV_END_NOVELTY_FRAC + 1e-9, (
        f"a root idea appears at bar {max(roots) + 1} of {body_end}, past the novelty gate."
    )
    assert derived_fraction(entries=entries) >= _DERIVED_FLOOR, (
        f"only {derived_fraction(entries=entries):.2f} of bars derive (floor {_DERIVED_FLOOR})."
    )
    families: set[str] = {e.family for e in entries}
    assert families == {_DIALOGUE, _PARALLEL}, (
        f"texture set {sorted(families)} != the two moving textures -- the MINIM GUARD "
        f"(operator 2026-07-21: 'not a minim anywhere'): the body must be all moving "
        f"textures (dialogue/parallel), never the held-drone gesture, and use both."
    )
    assert pool.max_gen() >= 2, (
        f"derivation tree too shallow (max generation {pool.max_gen()}); the pool is not "
        f"deepening -- E<-C / F<-D never happened."
    )
