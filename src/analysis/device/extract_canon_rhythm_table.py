# Duration convention: whole-note units.

"""The POOLING half of the canon rhythm mine (spec S0.3): many measured voices into one table per
(metre class, role).

Everything a consumer draws from is a share of a population, never an authored number (A003/D018):
the note-value mix, the relative mix of the long values a voice HOLDS, how much of a voice's time
is silence, how long its silences are, and -- the composer's own unit -- how often a sliding 2-bar
window contains a minim, a crotchet or a breath.

A class carrying fewer than `CANON_MINE_MIN_MOVEMENTS` movements is NOT smoothed over: the table is
built anyway so the census is honest, and the emitter marks it `insufficient_n` so a draw refuses
rather than reading one composer's single piece as a grammar (L021). Pure.
"""

from collections import Counter
from fractions import Fraction

from analysis.device.canon_rhythm_types import RoleTable, VoiceRhythm
from common.constants_canon import CANON_LONG_VALUES

_REST_GRID: Fraction = Fraction(1, 16)
_P10, _P90 = 0.10, 0.90


def _share(values: list[Fraction]) -> dict[Fraction, float]:
    """The relative share of each distinct value, in descending share then ascending value."""
    counts: Counter = Counter(values)
    total: int = sum(counts.values())
    return {v: counts[v] / total for v in sorted(counts, key=lambda x: (-counts[x], x))}


def _quantile(values: list[float], q: float) -> float:
    """The lower-interpolation quantile of a non-empty sorted-on-demand sample."""
    assert values, "a quantile needs at least one sample"
    ordered: list[float] = sorted(values)
    return ordered[min(len(ordered) - 1, int(q * len(ordered)))]


def _rest_lengths(voices: list[VoiceRhythm]) -> list[Fraction]:
    """Every counted rest, quantised to the 1/16 grid (never below one cell): a release is a MIDI
    gate time, so a rest's raw length carries the player's articulation, not a notated value."""
    return [max(1, round(r / _REST_GRID)) * _REST_GRID for v in voices for r in v.rests]


def _window_shares(voices: list[VoiceRhythm]) -> tuple[float, float, float]:
    """`(with_minim, with_quarter, with_rest)` over every 2-bar window of every voice."""
    windows = [w for v in voices for w in v.windows]
    assert windows, "no 2-bar window in this population; the voices are shorter than two bars"
    return tuple(sum(1 for w in windows if w[i]) / len(windows) for i in range(3))  # type: ignore[return-value]


def role_table(*, role: str, voices: list[VoiceRhythm]) -> RoleTable:
    """Pool the measured `voices` of one (metre class, role) into its table."""
    assert voices, f"no {role} voice to pool; the caller must skip an empty population"
    iois: list[Fraction] = [d for v in voices for d in v.iois]
    long_listed: list[Fraction] = [d for d in iois if d in CANON_LONG_VALUES]
    shares: list[float] = [v.rest_share for v in voices]
    return RoleTable(
        role=role, movements=len({v.movement for v in voices}), voices=len(voices),
        value_share=_share(iois),
        long_value_share=_share(long_listed) if long_listed else {},
        long_unlisted=sum(1 for d in iois if d >= CANON_LONG_VALUES[0] and d not in CANON_LONG_VALUES),
        rest_time_share=(_quantile(shares, 0.5), _quantile(shares, _P10), _quantile(shares, _P90)),
        rest_per_voice=tuple((v.movement, v.ordinal, v.rest_share) for v in voices),
        rest_length_share=_share(_rest_lengths(voices)),
        two_bar_window=_window_shares(voices),
        longest_ioi_per_voice=tuple((v.movement, v.ordinal, v.longest_ioi) for v in voices))


def tables_by_class(voices: list[VoiceRhythm]) -> dict[str, dict[str, RoleTable]]:
    """Every measured voice pooled into `class -> role -> RoleTable`, deterministic in order."""
    assert voices, "the canon rhythm mine measured no voice; check the population query"
    out: dict[str, dict[str, RoleTable]] = {}
    for cls in sorted({v.metre_class for v in voices}):
        by_role: dict[str, RoleTable] = {}
        for role in ("canonic", "bass"):
            members = [v for v in voices if v.metre_class == cls and v.role == role]
            if members:
                by_role[role] = role_table(role=role, voices=members)
        out[cls] = by_role
    return out
