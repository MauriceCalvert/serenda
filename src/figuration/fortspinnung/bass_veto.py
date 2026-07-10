"""The broken bass's anti-parallel rung selectors (finding #0141).

The arpeggiated static bass and the running figure both ride the chord's tones, so
a bare descent octave/fifth-doubles the soprano and parallels it. These two helpers
pick the seat and each interior rung against the lead with the D013 predicate the
walking bass already obeys (``is_parallel_perfect_pair``, the single authority
L017), the same select-among-legal move -- kept in a cohesive sibling of ``bass``
(M008). Pure and deterministic (A005): rung indices only, no IO, no RNG.
"""

from checker.piece_checker import is_parallel_perfect_pair


def seat_clear(
    ladder: list[int], default_idx: int, pin_pc: int | None, root_pc: int,
    target: int, prev_lead: int | None, prev_bass: int | None, lead_now: int,
) -> int:
    """The seat rung that clears a parallel perfect against the lead across the
    chord seam (``prev_lead`` over ``prev_bass`` moving into ``lead_now`` over the
    seat), staying strictly below the lead so the re-seat never crosses it. The
    nearest rung of the seat's OWN pitch class wins (a re-octave preserves the
    root/pinned bass); if every octave of that pc parallels, a ROOT-POSITION step
    may fall to another chord tone (an honest inversion) -- but a TRUE inversion
    (``pin_pc`` set and NOT the root) keeps its pinned bass (D012). ``prev_bass``
    None (the bass entry) has no seam, so the seat stands."""
    if prev_lead is None or prev_bass is None:
        return default_idx
    def clean(r: int) -> bool:
        return ladder[r] < lead_now and not is_parallel_perfect_pair(
            prev_lead, prev_bass, lead_now, ladder[r])
    seat_pc: int = ladder[default_idx] % 12
    pc_rungs: list[int] = sorted(
        (r for r in range(len(ladder)) if ladder[r] % 12 == seat_pc),
        key=lambda r: (abs(ladder[r] - target), r))
    on_pc: int | None = next((r for r in pc_rungs if clean(r)), None)
    if on_pc is not None:
        return on_pc
    if pin_pc is not None and pin_pc % 12 != root_pc % 12:
        return default_idx   # a true inversion keeps its pinned bass
    others: list[int] = sorted(
        (r for r in range(len(ladder)) if ladder[r] % 12 != seat_pc),
        key=lambda r: (abs(ladder[r] - target), r))
    return next((r for r in others if clean(r)), default_idx)


def interior_clear(
    ladder: list[int], idx: int, pref: int, direction: int,
    lead_prev: int, prev_note: int, lead_now: int,
) -> int:
    """The next broken-chord rung: the intended descending step ``pref`` unless it
    completes a parallel perfect against the lead ((``lead_prev`` over
    ``prev_note``) -> (``lead_now`` over the rung)), in which case a wider or
    reversed chord-tone move is tried, then any rung, each kept strictly below the
    lead so a re-choice never crosses it. Falls back to REPEATING the previous bass
    note (oblique motion -- never a parallel) if every distinct rung parallels, so
    a clean arpeggio is guaranteed."""
    def clean(r: int) -> bool:
        return ladder[r] < lead_now and not is_parallel_perfect_pair(
            lead_prev, prev_note, lead_now, ladder[r])
    order: list[int] = []
    for step in (direction, 2 * direction, -direction, 3 * direction, -2 * direction):
        r = max(0, min(len(ladder) - 1, idx + step))
        if r != idx and r not in order:
            order.append(r)
    for r in sorted(range(len(ladder)), key=lambda r: (abs(r - pref), r)):
        if r != idx and r not in order:
            order.append(r)
    return next((r for r in order if clean(r)), idx)   # idx = repeat prev (oblique)
