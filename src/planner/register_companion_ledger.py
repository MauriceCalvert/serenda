"""The register ledger's COMPANION rows (stage KB3.8b, `output/nvoice_parts/kb3/design_kb38a_rev.md`;
`prelude_voices_s2_plan.md` S2.13 `register_companion_ledger`): one row per order pair a scripted secondary window
forms -- the SAME pairs the joint node's rows judged (`planner.register_companion_pairs`, S2.13's "one predicate"):
companion_runner anchored at the runner's lane extreme (the row names its runner), companion_companion at A2. So the
ledger proves what the DP admitted, never the house line_line 8 the DP did not judge
(`register_ledger_build` gives such a pair no line_line row; `secondary_bars` names them).

A bound is an integer semitone gap and the pitches are integers, so a mined floor binds as its CEILING (1.1 -> 2: a
gap of 1.1 or more between integer pitches is a gap of 2 or more). S2.13 asserted integral floors, naming the middle
runner's 1.1 as unruled; the parts core rules that every part leads (nvoice_parts.md S4.2), so the floor is live and
its ceiling is the exact row. Pure; no RNG.
"""
import math
from fractions import Fraction

from common.domain import FigurationSpec, HarmonicGrid, Scoring
from common.domain_register import RegisterFrame, RegisterScript
from common.domain_register_ledger import PAIR_CLASS_COMPANION_RUNNER, SeamRow
from planner.register_companion_pairs import CompanionPair, companion_pairs
from register.chord_window import bar_windows
from register.span_frame import texture_of


def secondary_bars(*, figurations: list[FigurationSpec]) -> dict[int, int]:
    """Bar -> the sounding secondary its span seats (KB3's one), for every bar of a span that seats one."""
    out: dict[int, int] = {}
    for fg in figurations:
        seated = sorted(texture_of(spec=fg).sounding_secondaries) if fg.texture is not None else []
        if not seated:
            continue
        assert len(seated) == 1, (
            f"companion ledger: the span at bar {fg.start_bar} seats secondaries {seated}; one per span is KB3's "
            f"texture, two or more are KB4's to prove")
        out.update({bar: seated[0] for bar in range(fg.start_bar, fg.start_bar + fg.bars)})
    return out


def companion_rows(*, script: RegisterScript, figurations: list[FigurationSpec], frame: RegisterFrame,
                   scoring: Scoring, grid: HarmonicGrid | None, bar_length: Fraction) -> list[SeamRow]:
    """Every companion row of the script's secondary windows, bar then window (module docstring)."""
    spans = {bar: fg for fg in figurations for bar in range(fg.start_bar, fg.start_bar + fg.bars)}
    out: list[SeamRow] = []
    for bar, part in sorted(secondary_bars(figurations=figurations).items()):
        assert grid is not None, f"companion ledger: bar {bar} seats a secondary and the plan has no grid"
        for w in range(len(bar_windows(bar=bar, bar_length=bar_length, grid=grid))):
            if script.bars[part][bar - 1] is None or (w and (part, bar, w) not in script.later):
                continue
            out += [_row(pair=p, bar=bar, w=w, bar_length=bar_length) for p in companion_pairs(
                spec=spans[bar], part=part, bar=bar, w=w, frame=frame, scoring=scoring)]
    return out


def _row(*, pair: CompanionPair, bar: int, w: int, bar_length: Fraction) -> SeamRow:
    anchored = pair.klass == PAIR_CLASS_COMPANION_RUNNER
    return SeamRow(kind="order", boundary=(bar - 1) * bar_length, seam_type="continuation", voice=None,
                   pair=(pair.upper, pair.lower), proof="solver", exit_mode="hull", bound=math.ceil(pair.floor),
                   pair_class=pair.klass, bar=bar, window=w, runner=pair.other if anchored else None,
                   anchor=pair.anchor if anchored else None)
