# Duration convention: whole-note units.

"""The canon rhythm mine's YAML EMITTER (spec S0.3): the committed
`data/mined/_corpus/canon_rhythm.yaml`.

Provenance first, then one block per metre class and role. A table whose movement count is below
`CANON_MINE_MIN_MOVEMENTS` is written as `{insufficient_n: true, movements: n}` and nothing else --
a consumer that reads it REFUSES (spec S1.2), so a thin class can never be drawn from by accident.
Every share is a mapping keyed by the note VALUE as a fraction string, so the file reads as music.
"""

from fractions import Fraction

from analysis.device.canon_rhythm_types import RoleTable
from common.constants_canon import CANON_MINE_MIN_MOVEMENTS, CANON_MINE_SHARE_PRECISION

_HEADER: tuple[str, ...] = (
    "# Canon RHYTHM grammar, mined by analysis.device.extract_canon_rhythm over the canon",
    "# movements of the canonical corpus (2 or 3 actuators). It answers, per metre class, how",
    "# Bach's canonic voices BREATHE: what note values they attack in, which long values they",
    "# HOLD, how much of their time is silence and how long those silences are, and -- the unit",
    "# the subject composer draws at -- how often a sliding 2-bar window carries a minim, a",
    "# crotchet or a rest. `canonic` is the strict pair (actuator ordinals 1-2), `bass` the free",
    "# bass (ordinal 3, asserted BELOW both by register). A class below the movement floor is",
    "# written insufficient_n and refuses at the draw; nothing is smoothed over.",
    "# Regenerable: python tools/research/mine_canon_rhythm.py",
)


def _fracs(shares: dict[Fraction, float]) -> str:
    """A `{value: share}` distribution, each share rounded to the shared emit precision -- the same
    number the reader derives its sum tolerance from, so a written table is always readable."""
    return ("{" + ", ".join(f"'{v}': {round(s, CANON_MINE_SHARE_PRECISION)}"
                            for v, s in shares.items()) + "}")


def _table_lines(table: RoleTable, indent: str) -> list[str]:
    """One role's block: the drawable shares, then the per-voice census behind them."""
    if table.movements < CANON_MINE_MIN_MOVEMENTS:
        return [f"{indent}{{insufficient_n: true, movements: {table.movements}, "
                f"voices: {table.voices}}}"]
    median_low, p10, p90 = table.rest_time_share
    minim, quarter, rest = table.two_bar_window
    return [
        f"{indent}movements: {table.movements}",
        f"{indent}voices: {table.voices}",
        f"{indent}value_share: {_fracs(table.value_share)}",
        f"{indent}long_value_share: {_fracs(table.long_value_share)}",
        f"{indent}long_unlisted: {table.long_unlisted}",
        f"{indent}rest_time_share: {{median_low: {round(median_low, CANON_MINE_SHARE_PRECISION)}, "
        f"p10: {round(p10, CANON_MINE_SHARE_PRECISION)}, p90: {round(p90, CANON_MINE_SHARE_PRECISION)}}}",
        f"{indent}rest_length_share: {_fracs(table.rest_length_share)}",
        f"{indent}two_bar_window: {{with_minim: {round(minim, CANON_MINE_SHARE_PRECISION)}, "
        f"with_quarter: {round(quarter, CANON_MINE_SHARE_PRECISION)}, with_rest: {round(rest, CANON_MINE_SHARE_PRECISION)}}}",
        f"{indent}rest_per_voice: ["
        + ", ".join(f"[{m}, {o}, {round(s, CANON_MINE_SHARE_PRECISION)}]" for m, o, s in table.rest_per_voice) + "]",
        f"{indent}longest_ioi_per_voice: ["
        + ", ".join(f"[{m}, {o}, '{v}']" for m, o, v in table.longest_ioi_per_voice) + "]",
    ]


def emit(
    tables: dict[str, dict[str, RoleTable]], *, stamp_json: str, movements: int,
    population: str, excluded: dict[int, str],
) -> str:
    """The committed YAML document."""
    census: str = ", ".join(f"{mid}: {reason!r}" for mid, reason in sorted(excluded.items()))
    lines: list[str] = [
        *_HEADER,
        "meta:",
        f"  corpus: {stamp_json}",
        f"  movements: {movements}",
        f"  population: {population!r}",
        f"  movement_floor: {CANON_MINE_MIN_MOVEMENTS}",
        f"  excluded: {{{census}}}",
        "classes:",
    ]
    for cls in sorted(tables):
        lines.append(f"  {cls}:")
        for role in sorted(tables[cls]):
            block = _table_lines(tables[cls][role], "      ")
            lines.append(f"    {role}: {block[0].strip()}" if len(block) == 1
                         else f"    {role}:")
            lines.extend([] if len(block) == 1 else block)
    return "\n".join(lines) + "\n"
