"""L's PROVENANCE over one segment (docs/Tier3_Design/figure_memory.md S3.5 `Departure.cures`, `Residual`; S4.3
"What that means musically"; S7.5): the members each run of departures cures, and why each member L keeps stands.

- The members are the checker's, on G's SOUNDING surface and on L's (`line_kernel_members`; A.0 R33: what the checker
  and a listener find), keyed by ARRIVAL, so the two lines of one segment compare member by member.
- A member G has and L lacks is CURED. Its fixed notes sound alike on both lines, so one of its line notes departs
  (asserted). Each maximal RUN of consecutive departures is attributed the cured members within TWO beats of it
  (S4.3 "What that means musically"; item 8's reach): those whose arrival lies within two beats of the sounding span
  of one of its departures. A departure enabling a neighbour's cure is so credited with it; and a departed note of the
  member sounds at one of its two grid points, at most a beat from the arrival, so every cured member has a run
  (asserted). Every departure of a run carries the run's cures (`Departure.cures`: the members its run cures).
- A member L keeps is a RESIDUAL, charged to the window of its latest line note that L plans (S3.5's instance rule). A
  member whose line notes are all fixed layers -- a suspension or shadow span's own -- is G's line on a `greedy`
  window, which holds no provenance (S3.5): no residual of L's.
- A CURE of a residual moves ONE of its own line notes to another candidate the family's hard filters admit, after
  which no grid pair sampling its arrival is a member; each is judged and named by `line_kernel_probe.named`. The
  member is blocked by the LATEST of its cures' names -- the first point in `LINE_BLOCKS`' order where every cure is
  out: `fixed` where none of its line notes may move (a fixed layer, or the note a shadow's octave joins), `breath`
  where none may and one of them is held as a phrase breath's fixed point (`Layer.breath`, stage BR), `compass`
  where they may but no admitted candidate removes it, `spelling` where every cure is a move the speller could
  re-spell around (A.0 R33b: no departure).
"""
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from fractions import Fraction

from common.domain import Note
from common.constants_texture import LINE_BLOCKS
from common.domain_line_plan import MemberRef, Residual
from planner.line_kernel import Layer
from planner.line_kernel_members import class_members
from planner.line_kernel_probe import Solved, heard, movable, moved, named
from planner.line_kernel_segment import Check, Prepared
from planner.line_kernel_view import NEAR_BEATS, Arrival, surface
from theory.metre import beat_length


@dataclass(frozen=True)
class Provenance:
    """Per departure (in layer order) the members its run cures; per residual the layer it is charged to."""
    cures: tuple[tuple[MemberRef, ...], ...]
    residuals: tuple[tuple[int, Residual], ...]


def _line_notes(prep: Prepared, key: Arrival) -> list[int]:
    """The line layers among the notes of every grid pair sampling the arrival."""
    return sorted({~s for slots, _test in prep.arrival_of[key] for s in slots if s < 0})


def _runs(departures: Sequence[int]) -> list[list[int]]:
    """The maximal runs of consecutive departed layers, in layer order."""
    runs: list[list[int]] = []
    for m in sorted(departures):
        if runs and runs[-1][-1] == m - 1:
            runs[-1].append(m)
            continue
        runs.append([m])
    return runs


def _near(prep: Prepared, run: Sequence[int], member: MemberRef, reach: Fraction) -> bool:
    """Whether the member's arrival lies within *reach* of the sounding span of one of the run's departures."""
    return any(max(prep.layers[m].place.onset - member.onset, member.onset - prep.layers[m].place.end) <= reach
               for m in run)


def _members(prep: Prepared, fixed: Mapping[int, Sequence[Note]], midis: Sequence[int],
             metre: tuple[int, int]) -> dict[Arrival, MemberRef]:
    found = class_members(notes=surface(layers=prep.layers, fixed=fixed, midis=midis), metre=metre,
                          lines=frozenset(layer.place.part for layer in prep.layers))
    assert set(found) <= set(prep.arrival_of), (
        f"L's provenance: members at {sorted(set(found) - set(prep.arrival_of))} lie on no grid pair of the segment's "
        f"own walk -- the arrivals are pitch-independent, so the two walks disagree (L030)")
    return found


def _member(group: tuple[Check, ...], at: Callable[[int], int]) -> bool:
    """Whether a grid pair sampling the arrival is a member, its notes sounding at *at*'s pitches."""
    return any(test(tuple(at(s) for s in slots)) for slots, test in group)


def _cures(prep: Prepared, line: Solved, group: tuple[Check, ...], moves: Sequence[int]) -> list[tuple[int, int]]:
    """Every (layer, position) of the member's movable notes whose move alone leaves no member at the arrival."""
    found: list[tuple[int, int]] = []
    for j in moves:
        layer: Layer = prep.layers[j]
        found.extend((j, pos) for pos in layer.adapter.candidates(onset=layer.onset) if pos != line.picks[j]
                     and not _member(group, moved(line, j, heard(prep, j, pos))))
    return found


def blocked_by(*, prep: Prepared, line: Solved, key: Arrival, domain: int | None) -> str:
    """The protection by which every cure of the member at arrival *key*, which L's line keeps, is excluded."""
    group: tuple[Check, ...] = prep.arrival_of[key]
    assert _member(group, lambda s: s if s >= 0 else line.sounds[~s]), (
        f"L's provenance: the arrival {key} is no member of L's line, so it has no residual to name")
    lines: set[int] = {~s for slots, _test in group for s in slots if s < 0}
    moves: list[int] = sorted(j for j in lines if movable(prep.layers[j]))
    if not moves:
        return "breath" if any(prep.layers[j].breath for j in lines) else "fixed"
    names: list[str] = [named(prep, line, j, pos, domain) for j, pos in _cures(prep, line, group, moves)]
    return max(names, key=LINE_BLOCKS.index, default="compass")


def _residual(prep: Prepared, line: Solved, key: Arrival, member: MemberRef,
              domain: int | None) -> tuple[int, Residual] | None:
    """The member's residual, charged to its latest planned line note, or None on G's own fixed spans."""
    planned: list[int] = [j for j in _line_notes(prep, key) if prep.layers[j].adapter is not None]
    if not planned:
        return None
    return max(planned), Residual(member=member, blocked_by=blocked_by(prep=prep, line=line, key=key, domain=domain))


def provenance(*, prep: Prepared, fixed: Mapping[int, Sequence[Note]], metre: tuple[int, int], line: Solved,
               domain: int | None) -> Provenance:
    """The segment's cures per departure and its residuals (module docstring)."""
    g = _members(prep, fixed, prep.g_sounds, metre)
    kept = _members(prep, fixed, line.sounds, metre)
    cured_keys: list[Arrival] = sorted(set(g) - set(kept), key=lambda k: (g[k].onset, g[k].voices))
    assert all(set(_line_notes(prep, key)) & line.departed for key in cured_keys), (
        f"L's provenance: G's members at {[g[k].onset for k in cured_keys]} include one gone from L's line with none "
        f"of its notes departed -- the surfaces disagree off the line (L030)")
    reach: Fraction = NEAR_BEATS * beat_length(metre=metre)
    runs: list[list[int]] = _runs(sorted(line.departed))
    cures: list[tuple[MemberRef, ...]] = [tuple(g[k] for k in cured_keys if _near(prep, run, g[k], reach))
                                          for run in runs]
    assert {m for run_cures in cures for m in run_cures} == {g[k] for k in cured_keys}, (
        f"L's provenance: a cured member of {[g[k].onset for k in cured_keys]} lies beyond two beats of every run of "
        f"departures {runs}, though one of its own departed notes sounds at its grid points (L030)")
    found = (_residual(prep, line, key, kept[key], domain)
             for key in sorted(kept, key=lambda k: (kept[k].onset, kept[k].voices)))
    return Provenance(cures=tuple(run_cures for run, run_cures in zip(runs, cures) for _m in run),
                      residuals=tuple(r for r in found if r is not None))
