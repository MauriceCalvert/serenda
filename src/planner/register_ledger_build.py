"""Build the SeamLedger -- the register plan's proof object (register_authority_specs.md S4.5).

For every window-change seam the ledger emits a `reach` row (typed by the event at the seam;
its bound the M4-mined per-type reach of that VOICE's row -- corpus-wide at two rows, per row from three,
`planner.register_rank_bounds`, KB3.8b), for every distinct window a `compass` row, and for
every ORDER pair (`Formation.order_pairs()`: adjacent parts in a body's declared order, upper first;
nvoice_parts.md S36-S37) an `order` row per chord window both voices are scripted in, with
its class and bound (line_line at FIGURATION_SUPPORT_CLEARANCE; prelude_voices.md S1.0 C13 --
before it, one bound-0 `order` and one `clearance` row per pair, neither read), and for every spun
chord window a principal_runner `order` row binding the walk to its runner's planned root (S1.3, RQ13;
the runner is not scripted, so the row carries it -- whatever the two hands' bodies, until M4's geometry
gates it, S35). A distinct-body pair is no order pair, so it gets NO order row (register inversion is
idiomatic there -- the #0103 body topology the checker already uses). apex_supremacy is a frame-level invariant checked in the validator, not a
per-seam row here. Signature note (over S4.5's sketch): `bar_length` anchors seams to event
onsets; `frame` carries the companion floors the KB3.8b companion rows read (`planner.register_companion_ledger`:
a bar that seats a secondary gets those rows, never a line_line row) -- both S1
refinements recorded in S12. The ledger is emitted, not gated; the validator checks it
report-only at S1.
"""
from fractions import Fraction

from common.constants import FIGURATION_SUPPORT_CLEARANCE
from common.domain import FigurationSpec, HarmonicGrid, Scoring
from common.domain_register import RegisterEvent, RegisterFrame, RegisterScript, event_bar
from common.domain_register_ledger import PAIR_CLASS_LINE_LINE, PAIR_CLASS_PRINCIPAL_RUNNER, SeamRow
from planner.register_companion_ledger import companion_rows, secondary_bars
from planner.register_principal_clearance import runner_roots
from planner.register_rank_bounds import ReachBounds
from register.span_frame import texture_of


def _seam_type(*, bar: int, events: tuple[RegisterEvent, ...], bar_length: Fraction) -> str:
    for event in events:
        if event_bar(onset=event.onset, bar_length=bar_length) == bar:
            return event.kind
    return "continuation"


def _reach_rows(*, script: RegisterScript, events: tuple[RegisterEvent, ...],
                m4_bounds: ReachBounds, bar_length: Fraction) -> list[SeamRow]:
    out: list[SeamRow] = []
    for voice, windows in script.bars.items():
        for bar in range(2, len(windows) + 1):
            before, after = windows[bar - 2], windows[bar - 1]
            if before is None or after is None or before == after:
                continue                       # tacet or unchanged -> re-entry / no seam
            seam = _seam_type(bar=bar, events=events, bar_length=bar_length)
            out.append(SeamRow(kind="reach", boundary=(bar - 1) * bar_length, seam_type=seam,
                               voice=voice, pair=None, proof="geometry", exit_mode="hull",
                               bound=m4_bounds[voice][seam]))
    return out


def _compass_rows(*, script: RegisterScript, scoring: Scoring) -> list[SeamRow]:
    out: list[SeamRow] = []
    for voice, windows in script.bars.items():
        for window in {w for w in windows if w is not None}:
            out.append(SeamRow(kind="compass", boundary=Fraction(0), seam_type="continuation",
                               voice=voice, pair=None, proof="geometry", exit_mode="hull",
                               bound=scoring.voice_compass()[voice][1]))
    return out


def _pair_rows(*, script: RegisterScript, scoring: Scoring, bar_length: Fraction) -> list[SeamRow]:
    """Per ORDER pair both of whose voices the script seats -- `Formation.order_pairs()`, adjacent parts in each
    body's declared order, upper first (nvoice_parts.md S36-S37: the only source of an order row) -- pair then bar
    then window: one line_line `order` row wherever both voices are scripted (a TACET bar binds nothing). A
    distinct-body pair is no order pair, so it gets no row (register inversion is idiomatic there)."""
    assert scoring.formation is not None, (
        "build_seam_ledger: the scoring carries no formation, so no pair's order is stated -- an order row is "
        "read from Formation.order_pairs() (nvoice_parts.md S36); score the piece from its formation")
    pairs = [(upper, lower) for upper, lower in scoring.formation.order_pairs()
             if upper in script.bars and lower in script.bars]
    out = [_order_row(pair=(upper, lower), bar=bar, window=window, bar_length=bar_length)
           for upper, lower in pairs for bar, window in _shared_windows(script=script, upper=upper, lower=lower)]
    return out


def _order_row(*, pair: tuple[int, int], bar: int, window: int, bar_length: Fraction) -> SeamRow:
    """One line_line `order` row of (upper, lower) *pair* at chord window *window* of *bar*."""
    return SeamRow(kind="order", boundary=(bar - 1) * bar_length, seam_type="continuation", voice=None, pair=pair,
                   proof="geometry", exit_mode="hull", bound=FIGURATION_SUPPORT_CLEARANCE,
                   pair_class=PAIR_CLASS_LINE_LINE, bar=bar, window=window)


def _principal_runner_rows(*, script: RegisterScript, figurations: list[FigurationSpec],
                           grid: HarmonicGrid | None, bar_length: Fraction) -> list[SeamRow]:
    """Per spun span, bar then window: one principal_runner `order` row wherever the walk is scripted, anchored at
    `runner_roots`' figure root -- the root the A1 hook cleared the walk from (S1.3). The walk is the span's planned
    texture's principal and the pair is oriented by the texture's side (`SpanTexture.runner_above`, S4.5), for every
    pair class: the shared-body gate is M4's, with the home-window geometry (nvoice_parts.md S35, S10.6 items 52, 68)."""
    spun = [fg for fg in figurations if fg.spun_cell is not None]
    assert grid is not None or not spun, (
        f"build_seam_ledger: spun spans at bars {[fg.start_bar for fg in spun]} and no harmonic grid -- a runner's "
        f"root is the chord window's, so the ledger of a figuration plan is built after its grid")
    out: list[SeamRow] = []
    for fg in spun:
        texture = texture_of(spec=fg)
        walk, runner = texture.principal, texture.runner
        for (bar, w), root in sorted(runner_roots(spec=fg, grid=grid,
                                                  bar_length=bar_length).items()):
            if script.bars[walk][bar - 1] is None or (w and (walk, bar, w) not in script.later):
                continue                       # the walk is TACET here: nothing to clear
            out.append(SeamRow(kind="order", boundary=(bar - 1) * bar_length, seam_type="continuation",
                               voice=None, pair=(runner, walk) if texture.runner_above else (walk, runner),
                               proof="solver", exit_mode="hull", bound=FIGURATION_SUPPORT_CLEARANCE,
                               pair_class=PAIR_CLASS_PRINCIPAL_RUNNER, bar=bar, window=w, runner=runner,
                               anchor=root))
    return out


def _shared_windows(*, script: RegisterScript, upper: int, lower: int) -> list[tuple[int, int]]:
    """(bar, window) wherever both voices are scripted: the bar's first window, then its later ones."""
    out: list[tuple[int, int]] = []
    for bar in range(1, min(len(script.bars[upper]), len(script.bars[lower])) + 1):
        if script.bars[upper][bar - 1] is None or script.bars[lower][bar - 1] is None:
            continue
        window = 0
        while window == 0 or ((upper, bar, window) in script.later and (lower, bar, window) in script.later):
            out.append((bar, window))
            window += 1
    return out


def build_seam_ledger(*, script: RegisterScript, events: tuple[RegisterEvent, ...],
                      frame: RegisterFrame, scoring: Scoring, m4_bounds: ReachBounds,
                      bar_length: Fraction, figurations: list[FigurationSpec],
                      grid: HarmonicGrid | None) -> tuple[SeamRow, ...]:
    """The whole ledger: reach + compass + pair (order) rows, line_line then principal_runner then the companion rows
    of a secondary's windows (KB3.8b, `planner.register_companion_ledger`; apex_supremacy is validated from the frame
    directly, S4.5). `frame` carries the companion floors; `figurations` and `grid` place the runners the script
    does not seat. A pair holding a bar's secondary gets no line_line row there: its row is the companion row the joint
    node judged (S2.13)."""
    secondary = secondary_bars(figurations=figurations)
    rows = _reach_rows(script=script, events=events, m4_bounds=m4_bounds, bar_length=bar_length)
    rows += _compass_rows(script=script, scoring=scoring)
    rows += [row for row in _pair_rows(script=script, scoring=scoring, bar_length=bar_length)
             if secondary.get(row.bar) not in row.pair]
    rows += _principal_runner_rows(script=script, figurations=figurations, grid=grid,
                                   bar_length=bar_length)
    rows += companion_rows(script=script, figurations=figurations, frame=frame, scoring=scoring, grid=grid,
                           bar_length=bar_length)
    return tuple(rows)
