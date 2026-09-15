"""The two-voice CONTRACT per piece, the per-bar busy share and the overdispersion test --
the contract half of the prelude break-grammar mine (prelude_break_plan.md S3.5, S5.2).

The contract is read off the OPENING window (the opening lens the design names), binned from
three numbers: the treble:bass onset ratio, the share of the bass's moves that are leaps, and
the share of the bass's onsets at the treble's own modal note value (does the bass ever carry
the running currency?). The bins:
  interlocked_bass_engine   the bass out-onsets (or equals) the treble         -- BWV 865
  fixed_leaping_bass        treble >= FIXED_DIVISION_RATIO x bass, the bass never runs, and
                            at least LEAPING_BASS_SHARE of its moves are leaps -- BWV 850
  slow_bass                 as above but a stepping/static bass (the rung-0 arpeggio over a
                            slow bass, BWV 846) -- not a contract the engine renders
  swap_dialogue             everything else: treble-led with a figurative bass -- BWV 856/860

The busy share is the per-BAR reading `constants_two_voice_texture` documents and did not
code: over the bars where both outer streams sound, how many the upper is busier in, the
lower, or equal. `overdispersion` is that module's X2/df against one shared rate -- the test
decision 4 of the break plan hangs on (lift "the bass turn never outruns the soprano's" only
if Bach's per-piece lower share disperses).
"""
from __future__ import annotations

from collections import Counter

from analysis.form.break_windows import WindowNumbers
from analysis.io.corpus_reader import Row

FIXED_DIVISION_RATIO: float = 3.0
LEAPING_BASS_SHARE: float = 0.75
RUNNING_BASS_SHARE: float = 0.10
CONTRACTS: tuple[str, ...] = (
    "swap_dialogue", "fixed_leaping_bass", "interlocked_bass_engine", "slow_bass")
_DURATION_TOL: float = 1e-4


def bass_running_share(*, treble: list[Row], bass: list[Row]) -> float:
    """Share of the bass's onsets at or under the treble's MODAL duration (the treble's own
    currency): 0 for a bass that only articulates, high for one that runs alongside."""
    assert treble and bass, "bass_running_share: both outer streams must sound"
    modal: float = Counter(round(r.duration, 4) for r in treble).most_common(1)[0][0]
    return round(sum(1 for r in bass if r.duration <= modal + _DURATION_TOL) / len(bass), 3)


def contract(*, opening: WindowNumbers, bass_leap: float, bass_running: float) -> str:
    """The contract bin of an opening window (see the module docstring)."""
    assert opening.bass > 0, (
        f"contract: bars {opening.lo}-{opening.hi} hold one stream -- a single-line opening "
        f"has no two-voice contract; skip the piece and count it")
    assert 0.0 <= bass_leap <= 1.0 and 0.0 <= bass_running <= 1.0, (
        f"contract: shares must be fractions, got leap {bass_leap!r} running {bass_running!r}")
    if opening.bass >= opening.treble:
        return "interlocked_bass_engine"
    fixed: bool = (opening.treble / opening.bass >= FIXED_DIVISION_RATIO
                   and bass_running < RUNNING_BASS_SHARE)
    if not fixed:
        return "swap_dialogue"
    return "fixed_leaping_bass" if bass_leap >= LEAPING_BASS_SHARE else "slow_bass"


def busy_shares(*, bars: dict[int, dict[str, list[Row]]], upper: str, lower: str
                ) -> tuple[int, int, int]:
    """(upper_busier, lower_busier, equal) bar counts over the bars where BOTH streams sound."""
    assert upper != lower, "busy_shares: the outer streams must be two streams"
    up = lo = eq = 0
    for streams in bars.values():
        if upper not in streams or lower not in streams:
            continue
        a, b = len(streams[upper]), len(streams[lower])
        up, lo, eq = up + (a > b), lo + (b > a), eq + (a == b)
    return up, lo, eq


def overdispersion(*, pairs: list[tuple[int, int]]) -> float:
    """X2/df of per-piece class counts against ONE shared rate: `pairs` = (class bars, bars)
    per piece. ~1 means one rate explains every piece; >> 1 means the share is per-piece."""
    assert len(pairs) >= 2, "overdispersion: needs at least two pieces"
    assert all(0 <= k <= n and n > 0 for k, n in pairs), f"overdispersion: bad counts {pairs!r}"
    total: int = sum(n for _k, n in pairs)
    rate: float = sum(k for k, _n in pairs) / total
    assert 0.0 < rate < 1.0, f"overdispersion: pooled rate {rate} admits no dispersion"
    chi2: float = sum((k - n * rate) ** 2 / (n * rate * (1.0 - rate)) for k, n in pairs)
    return round(chi2 / (len(pairs) - 1), 2)
