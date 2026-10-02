"""A spun span's windows AHEAD of G, and how its part's next planned note is known (stage M1w, the design C3's S3;
docs/Tier3_Design/figure_memory.md S4.2).

The second voice's line is solved once per span before G walks it (`planner.spun_line_skeleton`), so the solve needs
every chord window of the span and its onsets before any of them is walked. They are built exactly as
`planner.spun_line_span.span_line` builds them -- the same `second_window`, the same seat, the same peer (or bass) bar
binding, the breath of fill 1's runner window at the same key -- through the WRAPPED family's own reads
(`BreathAdapter.onsets`), so the solve sees BR's role onsets where a breath touches a window. Only the first window
carries the span's seam tails: every later window's seeds are the solve's own previous notes, which the solve reads
itself (its D013 pair and its breath veto, `planner.spun_line_facts`).

`successor_kind` names how a dialogue span's NEXT planned note is known (C3 S3): `swap` (the carriers trade -- the
next span is solved first and the part's next note is its own first runner note), `unpinned` (the same part continues
into an unpinned first onset -- solved first), `pinned` (the plan's own pinned pick at the seat), or None (the close
stays open). A successor whose first window carries a breath is never pre-solved: its landing's step-in veto reads
THIS span's last note through its seed (BR S5), which an unseeded pre-solve cannot see.
"""
from __future__ import annotations

from fractions import Fraction

from common.constants_figuration import FIGURE_FAMILY_DIALOGUE, FIGURE_FAMILY_PARALLEL
from common.domain import FigurationSpec, FormalPlan, Note, Scoring
from planner.phrase_breath_line import BreathAdapter
from planner.spun_line_span import Sounded, bind_window
from planner.spun_line_rock import ROCK_SEED_NOTES, ROCK_START, Rock, rock_step
from realizer.spun_request import SpunOnset, SpunWindow
from realizer.spun_window import second_window, span_frame, window_support_seat
from register.chord_window import bar_windows
from register.span_frame import texture_of

# A successor read off the plan alone (the pinned pick), or solved first (a swap, an unpinned continuation).
SEAM_PINNED: str = "pinned"
SEAM_SWAP: str = "swap"
SEAM_UNPINNED: str = "unpinned"
# The two seams that link a CHAIN: the successor is solved before its predecessor's close (C3 S3).
CHAIN_LINKS: frozenset[str] = frozenset({SEAM_SWAP, SEAM_UNPINNED})

Tails = tuple[tuple[Note, ...], tuple[Note, ...]]
Ahead = tuple[tuple[SpunWindow, tuple[Fraction, ...]], ...]


def ahead_windows(*, spec: FigurationSpec, plan: FormalPlan, scoring: Scoring, metre: tuple[int, int],
                  sounded: Sounded, tails: Tails, walk: BreathAdapter, first_only: bool = False) -> Ahead:
    """Every chord window of *spec* with its onsets, as `span_line` builds them (module docstring); *tails* on the
    first window only. *first_only* stops after the first window."""
    texture = texture_of(spec=spec)
    door = spec.gait_variant.line_plan
    frame = span_frame(spec=spec, scoring=scoring, metre=metre,
                       opens_on_root=spec.figure_family == FIGURE_FAMILY_PARALLEL)
    out: list[tuple[SpunWindow, tuple[Fraction, ...]]] = []
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        for w, chord in enumerate(bar_windows(bar=bar, bar_length=plan.bar_length, grid=plan.harmonic_grid)):
            window: SpunWindow = bind_window(spec=spec, window=second_window(
                frame=frame, bar=bar, bar_length=plan.bar_length, w=w, window=chord,
                runner_notes=list(sounded[texture.runner][(bar, w)]),
                base_pos=window_support_seat(frame=frame, bar=bar, slot=chord.slot, w=w),
                tails=tails if not out else ((), ()), breath=door[texture.runner][(bar, w)].breath))
            out.append((window, walk.onsets(window=window)))
            if first_only:
                return tuple(out)
    return tuple(out)


def span_onsets(*, ahead: Ahead, walk: BreathAdapter) -> tuple[SpunOnset, ...]:
    """Every onset of the span, in time order, through the wrapped family's onset context."""
    return tuple(walk.onset(window=window, j=j, onsets=onsets) for window, onsets in ahead for j in range(len(onsets)))


def successor_kind(*, spec: FigurationSpec, nxt: FigurationSpec | None, plan: FormalPlan, scoring: Scoring,
                   metre: tuple[int, int], sounded: Sounded, walk: BreathAdapter) -> str | None:
    """How *spec*'s part's next planned note is known across its seam into *nxt* (module docstring)."""
    if (spec.figure_family != FIGURE_FAMILY_DIALOGUE or nxt is None or nxt.figure_family != FIGURE_FAMILY_DIALOGUE
            or nxt.start_bar != spec.start_bar + spec.bars):
        return None
    mine, theirs = texture_of(spec=spec), texture_of(spec=nxt)
    if theirs.runner_alone:
        return None
    window, onsets = successor_window(nxt=nxt, plan=plan, scoring=scoring, metre=metre, sounded=sounded, walk=walk)
    if window.breath is not None:
        return None
    if theirs.runner == mine.principal and theirs.principal == mine.runner:
        return SEAM_SWAP
    if theirs.principal != mine.principal:
        return None
    return SEAM_PINNED if walk.onset(window=window, j=0, onsets=onsets).states_root else SEAM_UNPINNED


def successor_window(*, nxt: FigurationSpec, plan: FormalPlan, scoring: Scoring, metre: tuple[int, int],
                     sounded: Sounded, walk: BreathAdapter) -> tuple[SpunWindow, tuple[Fraction, ...]]:
    """*nxt*'s first window and its onsets, unseeded."""
    return ahead_windows(spec=nxt, plan=plan, scoring=scoring, metre=metre, sounded=sounded, tails=((), ()),
                         walk=walk, first_only=True)[0]


def lead_in(*, sounded: Sounded, part: int, bar: int) -> int | None:
    """*part*'s last planned note sounding before *bar* (its latest attack in an earlier bar), None where it has none:
    a span's entry reads it (M1w.1, `spun_line_moves.entry_charge`)."""
    earlier = [n for (b, _w), notes in sounded.get(part, {}).items() if b < bar for n in notes]
    return max(earlier, key=lambda note: note[0])[2] if earlier else None


def rock_seed(*, sounded: Sounded, part: int, bar: int) -> Rock:
    """The rock a drawn BASS's span opens on (design C S3, S8): `spun_line_rock.rock_step` folded over *part*'s last
    `ROCK_SEED_NOTES` planned notes attacked before *bar*, in time order (none: `ROCK_START`), so a see-saw straddling
    a span seam is priced. It reads G's surface: a run's earlier span is walked before this one (`spun_lines._lines`,
    time order); L's later departures do not reach it, and L prices no rock."""
    earlier = sorted((n for (b, _w), notes in sounded.get(part, {}).items() if b < bar for n in notes),
                     key=lambda note: note[0])
    rock: Rock = ROCK_START
    for note in earlier[-ROCK_SEED_NOTES:]:
        rock = rock_step(rock=rock, midi=note[2], model_saw=False, model_pivot=False)[1]
    return rock


def first_runner_note(*, sounded: Sounded, part: int, bar: int) -> int | None:
    """*part*'s first planned note in *bar*'s first window (its earliest attack), None where it is silent there."""
    first = sounded.get(part, {}).get((bar, 0))
    return None if not first else min(first, key=lambda note: note[0])[2]
