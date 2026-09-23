"""The peer-rhythm mine's PROFILES: the profiling floor, the per-metre build, and the split by the
FIGURE's currency (peer_rhythm_grammar.md S6).

WHERE Bach's peer attacks depends on what the figure runs in, and the pooled per-metre profile hides
it: the largest share of two-voice bars (49%; 69% in 3/8) run their figure in 16ths. Against an 8th
figure the peer keeps the beats, strikes the 8ths between them less often than the pooled profile says
(3/4: 0.21 against 0.46) and the 16ths almost never (0.00-0.08). So each bar is also classed by its
figure's currency and pooled per (currency, metre) under the SAME floor. MEASURED, NOT DRAWN FROM
(operator ruling 2026-09-23, the split): a sparser peer drawn from the 8th split holds notes across
figure onsets its pitch was never checked against, so the peer's rates stay the metre's until it is.

A bar's figure currency is its figure actuator's modal gap between consecutive distinct onsets inside
the bar, binned by `common.figure_currency.modal_currency` -- the rule the planner's refusal gate
classes a drawn cell by, so a bar this mine counts as an 8th bar is one the gate would call an 8th
figure (L017). The figure is the actuator that is not the peer (the mine's own split: the peer is the
one with fewer onsets). A figure that strikes once has no gap and so no currency: its bar still counts
in the pooled profile, and is counted here, never silently dropped.

Pure: every function returns a new value and mutates nothing it is handed (L014); the caller keeps
its accumulators in local variables. A sibling of `extract_peer_rhythm` for the M008 cap; it imports
nothing back.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
from typing import Mapping, Sequence

from analysis.device.peer_rhythm_types import MetreProfile, NoteRow
from common.figure_currency import modal_currency

# Admission floor for a PROFILE, pooled or per currency: a per-slot attack rate is a binomial
# proportion whose standard error stays under ~0.05 once it rests on ~100 bars, an order below the
# 0.2-wide gaps the profile encodes. A metre or (currency, metre) resting on fewer bars is not
# profiled; it is counted among the exclusions. The loader THROWS when a consumer asks for an
# unprofiled metre (`PeerRhythmTable.profile`); the currency split has no drawing accessor, since no
# draw reads it.
MIN_PROFILE_BARS: int = 100


@dataclass(frozen=True)
class SlotCounts:
    """Peer attacks per bar-relative 16th slot, over `bars` two-voice bars of one metre."""

    attacks: tuple[int, ...]
    bars: int


def bar_figure_currency(*, bar_notes: dict[int, list[NoteRow]], peer_act: int) -> "str | None":
    """The currency of the bar's FIGURE (the actuator that is not `peer_act`), or None when it strikes
    once. Gaps are read inside the bar, between its distinct onsets in time order."""
    figure: int = next(a for a in bar_notes if a != peer_act)
    onsets: list[Fraction] = sorted({n.offset for n in bar_notes[figure]})
    gaps: list[Fraction] = [b - a for a, b in zip(onsets, onsets[1:])]
    return modal_currency(gaps) if gaps else None


def slot_counts(*, slot_sets: Sequence[frozenset[int]], slots: int) -> SlotCounts:
    """One movement's per-bar peer slot sets, counted per slot."""
    return SlotCounts(
        attacks=tuple(sum(1 for s in slot_sets if i in s) for i in range(slots)),
        bars=len(slot_sets))


def add_counts(
    *, pool: Mapping[tuple[int, int], SlotCounts], metre: tuple[int, int], counts: SlotCounts,
) -> dict[tuple[int, int], SlotCounts]:
    """A new pool: `pool` with `counts` added under `metre` (the metre enters even at zero bars, so
    a metre whose bars all fell off the 16th grid is still counted among the exclusions)."""
    held: SlotCounts = pool.get(metre, SlotCounts(attacks=(0,) * len(counts.attacks), bars=0))
    return {**pool, metre: SlotCounts(
        attacks=tuple(a + b for a, b in zip(held.attacks, counts.attacks, strict=True)),
        bars=held.bars + counts.bars)}


def add_currency_counts(
    *, pools: Mapping[str, Mapping[tuple[int, int], SlotCounts]], metre: tuple[int, int],
    bars: Sequence[tuple[frozenset[int], "str | None"]], slots: int,
) -> dict[str, dict[tuple[int, int], SlotCounts]]:
    """New per-currency pools: one movement's bars added, each under its figure's currency. A bar
    with no currency (its figure struck once) enters no currency pool."""
    out: dict[str, dict[tuple[int, int], SlotCounts]] = {c: dict(p) for c, p in pools.items()}
    for currency in sorted({c for _s, c in bars if c is not None}):
        out[currency] = add_counts(
            pool=out.get(currency, {}), metre=metre,
            counts=slot_counts(slot_sets=[s for s, c in bars if c == currency], slots=slots))
    return out


def build_profiles(
    *, pooled: Mapping[tuple[int, int], SlotCounts],
) -> "tuple[list[MetreProfile], dict[str, int]]":
    """Pooled per-metre attack counts -> profiles, with the below-floor metres counted."""
    profiles: list[MetreProfile] = []
    excluded: dict[str, int] = {}
    for (num, den), counts in sorted(pooled.items()):
        metre = f"{num}/{den}"
        if counts.bars < MIN_PROFILE_BARS:
            excluded[metre] = counts.bars
            continue
        profiles.append(MetreProfile(
            metre=metre, slots=len(counts.attacks), bars=counts.bars,
            rates=tuple(round(a / counts.bars, 4) for a in counts.attacks)))
    profiles.sort(key=lambda p: (-p.bars, p.metre))
    return profiles, excluded


def build_currency_profiles(
    *, pools: Mapping[str, Mapping[tuple[int, int], SlotCounts]],
) -> "tuple[dict[str, tuple[MetreProfile, ...]], dict[str, dict[str, int]]]":
    """Each currency's pool -> its profiles and its below-floor metres. A currency none of whose
    metres clears the floor carries no profile and appears only among the exclusions."""
    profiles: dict[str, tuple[MetreProfile, ...]] = {}
    excluded: dict[str, dict[str, int]] = {}
    for currency in sorted(pools):
        got, dropped = build_profiles(pooled=pools[currency])
        if got:
            profiles[currency] = tuple(got)
        if dropped:
            excluded[currency] = dropped
    return profiles, excluded
