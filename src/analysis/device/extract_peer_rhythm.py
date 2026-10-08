"""Mine the two-voice PEER RHYTHM grammar from the two-actuator clavier corpus (pure core).

The spun_dialogue peer's rhythm was authored (`realizer.spun_peer`): a fixed density ratio, an
8th-note floor, four shapes on a 7-bar clock. Operator ruling 2026-08-14: a number encoding a
rhythm decision must be DRAWN from a corpus measurement. This mine produces the two things the
drawn grammar needs (peer_rhythm_grammar.md section 3):

  * a **density population** -- one value per movement, the median over its two-voice bars of the
    PEER-to-FIGURE onset-count ratio. Bach's two voices do not run at equal density: per-piece
    median ~0.60, p10..p90 0.35..0.83 -- drawn per piece, never the authored 1.0. Each row also
    carries that ratio's position CURVE (`peer_density_curve`), the shape the median discards.
  * a **per-metre weight profile** -- for each metre stated in enough bars, the rate at which the
    peer ATTACKS each bar-relative 16th slot (4/4: downbeat ~0.86, other beats ~0.72, 8th
    off-beats ~0.47, 16th off-beats ~0.19). The peer reinforces the metre's pulse.
  * the same profile **split by the FIGURE's currency** (`peer_currency_profile`): against an 8th
    figure the peer keeps the beats, strikes the 8ths between less often and the 16ths almost never,
    which the pooled profile -- 49% of its bars against 16ths -- cannot say. Measured, and read by no
    draw (the split ruling, 2026-09-23).

A two-voice bar = both actuators of a two-actuator movement sound in it; the PEER is the actuator
with the FEWER distinct onsets (ties by actuator id). DENSITY is metre-blind (a metre-changing
movement still contributes one), but the PROFILE is pooled only over metre-stable movements.

Pure core over plain rows (`mine_peer_rhythm`); the thin DB reader and the YAML emitter live in
`extract_peer_rhythm_io`, the records in `peer_rhythm_types`, the density floor + position
curve in `peer_density_curve`, and the profile floor + builds + currency split in
`peer_currency_profile` (five modules for the M008 cap). The peer's bar-to-bar RESTATEMENT, read off the same
bars by `bars_by_actuator`, `metre_stable`, `peer_actuator` and `peer_slots`, is `extract_peer_restate`'s (his Q2 ruling, 2026-10-02).
Movements are excluded loud-and-counted, never silently.
"""
from __future__ import annotations

import statistics
from collections import Counter
from fractions import Fraction

from analysis.device.peer_currency_profile import (
    SlotCounts, add_counts, add_currency_counts, bar_figure_currency, build_currency_profiles,
    build_profiles, slot_counts,
)
from analysis.device.peer_density_curve import MIN_TWO_VOICE_BARS, density_curve
from analysis.device.peer_rhythm_types import MovementDensity, NoteRow, PeerRhythm

# The articulation grid a weight profile is read on: a peer onset is recorded in the
# bar-relative SIXTEENTH it attacks. A 4/4 bar is 16 slots; the peer's corpus onsets do not
# subdivide below the 16th, so a finer grid would only lengthen the profile with empty slots.
_SLOT: Fraction = Fraction(1, 16)

# `beat` is stated to a beat fraction; snap it to the 16th grid before the bar-start subtraction
# so a float beat cannot drift the bar origin off the grid.
_BEAT_DENOMINATOR: int = 16


def _bar_start(notes: list[NoteRow], den: int) -> Fraction:
    """The bar's start offset: the MODE of each note's beat-arithmetic implied start
    (`offset - (beat-1) * beat_len`).

    Unlike `cell_bar_shapes.bar_group_cell`, which demands every note agree and drops the
    bar otherwise, the peer profile keeps ornamented bars. A triplet or grace note lands off the
    16th beat grid and implies a spurious origin, but it is a handful of notes against a bar of
    clean 16ths, so the majority vote recovers the true start -- and dropping the whole bar
    (unanimity) discards ~20% of Bach's 4/4 two-voice bars for a few ornament notes. The off-grid
    ornament onsets are then dropped by the slot check in `peer_slots`, not the bar."""
    starts = Counter(
        n.offset - Fraction(n.beat - 1).limit_denominator(_BEAT_DENOMINATOR) * Fraction(1, den)
        for n in notes)
    return starts.most_common(1)[0][0]


def metre_stable(meta: dict) -> bool:
    """A metre the profile pools over: stated, never a numerator-1 anacrusis marker (CLAUDE.md), never changing."""
    num, den = meta["time_num"], meta["time_den"]
    return num is not None and den is not None and int(num) >= 2 and not bool(meta["metre_changes"])


def bars_by_actuator(rows: list[NoteRow]) -> dict[int, dict[int, list[NoteRow]]]:
    """A movement's rows grouped bar -> actuator -> notes."""
    bars: dict[int, dict[int, list[NoteRow]]] = {}
    for row in rows:
        bars.setdefault(row.bar, {}).setdefault(row.actuator, []).append(row)
    return bars


def peer_actuator(acts: dict[int, list[NoteRow]]) -> int:
    """A two-voice bar's PEER: the actuator with the fewer distinct onsets (ties by actuator id)."""
    return min(acts, key=lambda a: (len({n.offset for n in acts[a]}), a))


def peer_slots(
    *, bar_notes: dict[int, list[NoteRow]], peer_act: int, num: int, den: int,
) -> "frozenset[int] | None":
    """The bar-relative 16th slots the PEER attacks, or None when the metre is not expressible
    on the 16th grid. A peer onset off the grid or outside the bar (an ornament, or beat drift)
    is dropped from the slot set but does not drop the bar -- the bar still counts, so the rate
    is honestly `attacks / two-voice bars`."""
    span = Fraction(num, den) / _SLOT
    if span.denominator != 1:
        return None                       # metre not expressible on the 16th grid
    slots = int(span)
    start = _bar_start([n for ns in bar_notes.values() for n in ns], den)
    out: set[int] = set()
    for offset in sorted({n.offset for n in bar_notes[peer_act]}):
        idx = (offset - start) / _SLOT
        if idx.denominator == 1 and 0 <= int(idx) < slots:
            out.add(int(idx))
    return frozenset(out)


def _mine_movement(
    rows: list[NoteRow], meta: dict,
) -> "tuple[MovementDensity | None, str | None, tuple[int, int] | None, list[tuple[frozenset[int], str | None]]]":
    """One movement -> (density row, skip-reason, metre key, per-bar (slot set, figure currency)).
    The density row is None (with a counted reason) when the movement never sustains both voices
    for the floor; the metre key is None when the metre is unstable (metre-blind for the profile),
    so the caller pools its slot sets only when it is not. A numerator-1 signature is an anacrusis
    marker, not a metre (CLAUDE.md), so it is metre-blind exactly as a metre change is."""
    num, den = meta["time_num"], meta["time_den"]
    stable: bool = metre_stable(meta)
    bars = bars_by_actuator(rows)
    ratios: list[float] = []
    equal_bars: int = 0
    slot_sets: list[tuple[frozenset[int], str | None]] = []
    for bar in sorted(bars):
        acts = bars[bar]
        if len(acts) != 2:
            continue                       # only one voice sounds this bar: not a two-voice bar
        counts = {a: len({n.offset for n in ns}) for a, ns in acts.items()}
        peer_act = peer_actuator(acts)
        lo = counts[peer_act]
        hi = counts[next(a for a in acts if a != peer_act)]
        if hi == 0:
            continue
        ratios.append(lo / hi)
        equal_bars += int(lo == hi)
        got = peer_slots(bar_notes=acts, peer_act=peer_act, num=int(num), den=int(den)) \
            if stable else None
        if got is not None:
            slot_sets.append((got, bar_figure_currency(bar_notes=acts, peer_act=peer_act)))
    if len(ratios) < MIN_TWO_VOICE_BARS:
        return None, f"fewer than {MIN_TWO_VOICE_BARS} two-voice bars", None, []
    row = MovementDensity(
        catalog_number=str(meta["catalog_number"]), ordinal=int(meta["ordinal"]),
        title=str(meta["title"]), metre="mixed" if not stable else f"{int(num)}/{int(den)}",
        two_voice_bars=len(ratios), density=round(statistics.median(ratios), 4),
        equal_rate=round(equal_bars / len(ratios), 4), curve=density_curve(ratios))
    return row, None, ((int(num), int(den)) if stable else None), slot_sets


def mine_peer_rhythm(
    *, rows_by_movement: dict[int, list[NoteRow]], meta_by_movement: dict[int, dict],
) -> PeerRhythm:
    """The pure mine over plain rows: per movement its density evidence, pooled per-metre profiles.

    `meta_by_movement[mid]` carries catalog_number / ordinal / title / time_num / time_den /
    metre_changes(bool); time_num is None where the corpus states no metre."""
    densities: list[MovementDensity] = []
    excluded: dict[str, int] = {}
    pooled: dict[tuple[int, int], SlotCounts] = {}            # (num, den) -> its peer attacks
    by_currency: dict[str, dict[tuple[int, int], SlotCounts]] = {}   # figure currency -> its pool
    single_onset: int = 0                    # pooled bars whose figure struck once: no currency
    total_two_voice: int = 0
    for mid in sorted(rows_by_movement):
        row, reason, metre_key, slot_sets = _mine_movement(
            rows_by_movement[mid], meta_by_movement[mid])
        if row is None:
            excluded[reason] = excluded.get(reason, 0) + 1
            continue
        densities.append(row)
        total_two_voice += row.two_voice_bars
        if metre_key is not None:
            slots: int = int(Fraction(*metre_key) / _SLOT)
            pooled = add_counts(pool=pooled, metre=metre_key, counts=slot_counts(
                slot_sets=[sset for sset, _c in slot_sets], slots=slots))
            by_currency = add_currency_counts(
                pools=by_currency, metre=metre_key, bars=slot_sets, slots=slots)
            single_onset += sum(1 for _s, c in slot_sets if c is None)
    profiles, profile_excluded = build_profiles(pooled=pooled)
    currency_profiles, currency_excluded = build_currency_profiles(pools=by_currency)
    densities.sort(key=lambda d: (d.catalog_number, d.ordinal))
    return PeerRhythm(
        densities=tuple(densities), profiles=tuple(profiles),
        total_two_voice_bars=total_two_voice,
        excluded=excluded, profile_excluded=profile_excluded,
        currency_profiles=currency_profiles, currency_profile_excluded=currency_excluded,
        single_onset_bars=single_onset)
