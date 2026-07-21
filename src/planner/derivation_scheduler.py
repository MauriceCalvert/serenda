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
Identity verbs (echo/seq/recall) carry a render pin to their source bar (the trace is
what the music plays).
"""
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
from planner.material_ledger import LedgerEntry, derived_fraction
from rng import RngSource

_DEV_END_NOVELTY_FRAC: float = 0.6   # no new ROOT idea after this (mined max 0.60)
_DERIVED_FLOOR: float = 0.7          # mined derived-fraction minimum (BWV 941 = 0.71)
_CODA_FRAC: float = 0.18             # the drive into the cadence (926: 39-42 of 48)
_MIN_CODA_BARS: int = 4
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
    verb names the relationship the trace reports). Rhythm-enriching subdivision when
    the parent supports it (mined: 16th passing motion, never dotted)."""
    verbs: list[tuple[str, GestureCell]] = [
        ("invert", invert_cell(cell=parent)),
        ("lift", lift_rest(cell=parent)),
        ("drop", drop_anchor(cell=parent)),
        ("run", step_run(cell=parent, direction=-1)),
        ("ornament", ornament_cell(cell=parent)),
    ]
    if can_subdivide(cell=parent):
        verbs.append(("subdivide", subdivide_cell(cell=parent, direction=rng.choice((-1, 1)))))
    return rng.choice(verbs)


def build_derivation_ledger(
    *, head: GestureCell, cs_body: GestureCell, body_end: int, content_rng: "RngSource",
) -> list[LedgerEntry]:
    """The whole body's derivation chain, one entry per bar (the final cadence owns the
    bars past ``body_end``). Deterministic per seed (A005)."""
    assert body_end >= 12, (
        f"derivation prelude: {body_end} body bars cannot host opening(2) + development "
        f"+ return + reprise(2) + coda(>=4); ask for >= 14 total bars."
    )
    coda_len: int = max(_MIN_CODA_BARS, round(body_end * _CODA_FRAC))
    ret_len: int = max(2, round(body_end * 0.13))
    dev_end: int = body_end - coda_len - 2 - ret_len
    ret_end: int = dev_end + ret_len
    entries: list[LedgerEntry] = []
    pool = Pool()

    def put(*, verb: str, source: int | None, cell: GestureCell, family: str = _DIALOGUE,
            role: str = "soprano", degree: int, anchor: int | None = None) -> int:
        entries.append(LedgerEntry(
            bar=len(entries) + 1, verb=verb, source=source, cell=cell,
            family=family, lead_role=role, degree=degree, anchor=anchor,
        ))
        return len(entries) - 1

    # OPENING -- state A, echo it audibly (pinned).
    a_idx: int = pool.add(put(verb="state", source=None, cell=head, degree=_TONIC), gen=0)
    put(verb="echo", source=a_idx, cell=head, degree=_TONIC, anchor=1)
    # Introduce B (the CS body) early over a moving dialogue peer, then move. B is a
    # distinct figuration idea (NOT an imitative answer, ruling 2026-07-21); the figure
    # stays in voice 0 and the follower moves as the dialogue counter-line.
    b_idx: int = pool.add(
        put(verb="state", source=None, cell=cs_body, family=_DIALOGUE, degree=_DOMINANT), gen=0)
    put(verb="seq", source=b_idx, cell=cs_body, family=_DIALOGUE,
        degree=_wrap(_DOMINANT - 1), anchor=entries[b_idx].bar)

    # DEVELOPMENT -- grow the tree: derive a NEW idea from a pool parent (deepening),
    # deploy it, develop it in the next bar; texture + hand churn each pair.
    degree: int = _wrap(_DOMINANT - 1)
    prev_family: str = _DIALOGUE
    while len(entries) < dev_end:                        # bounded: put() grows entries
        parent: int = pool.draw_parent(rng=content_rng)
        verb, cell = _new_idea_cell(parent=entries[parent].cell, rng=content_rng)
        cell = pool.perturb(cell=cell, rng=content_rng)  # no accidental exact repeat
        family: str = churn_family(prev=prev_family, rng=content_rng)
        degree = _wrap(degree + _FIFTH_DOWN)
        c: int = pool.add(put(verb=verb, source=parent, cell=cell, family=family,
                              degree=degree), gen=pool.gen_of(parent) + 1)
        if len(entries) < dev_end:                       # develop it immediately (mined)
            put(verb="seq", source=c, cell=cell, family=family,
                degree=_wrap(degree - 1), anchor=entries[c].bar)
        prev_family = family

    # RETURN -- recall pool ideas over the dominant, re-textured through the SAME highlight
    # policy as the development (dialogue-led, parallel an occasional highlight); prev_family
    # threads the dev->return seam so no parallel patch straddles it into a wall.
    while len(entries) < ret_end:                        # bounded: put() grows entries
        src: int = pool.draw_any(rng=content_rng)
        family = churn_family(prev=prev_family, rng=content_rng)
        p: int = put(verb="recall", source=src, cell=entries[src].cell, family=family,
                     degree=_DOMINANT, anchor=entries[src].anchor or entries[src].bar)
        if len(entries) < ret_end:
            put(verb="seq", source=p, cell=entries[p].cell, family=family,
                degree=_wrap(_DOMINANT - 1), anchor=entries[p].bar)
        prev_family = family

    # REPRISE -- home, audibly the opening again (pinned to bar 1).
    r: int = put(verb="recall", source=a_idx, cell=head, degree=_TONIC, anchor=1)
    put(verb="echo", source=r, cell=head, degree=_TONIC, anchor=1)

    # CODA -- the diminished DRIVE into the one cadence (diminish when on-grid, else
    # restate the already-fast material); hands + gesture/parallel alternate per pair.
    coda_i: int = 0
    degree = _wrap(_TONIC + 2)
    while len(entries) < body_end:                       # bounded: put() grows entries
        src = b_idx if coda_i % 2 == 0 else a_idx
        drive: bool = can_diminish(cell=entries[src].cell)
        family = _CODA_FAMILIES[coda_i % 2]
        d: int = put(
            verb="diminish" if drive else "restate", source=src,
            cell=diminish_cell(cell=entries[src].cell) if drive else entries[src].cell,
            family=family, degree=degree)
        if len(entries) < body_end:
            put(verb="seq", source=d, cell=entries[d].cell, family=family,
                degree=_wrap(degree - 1), anchor=entries[d].bar)
        degree = _wrap(degree - 2)
        coda_i += 1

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
