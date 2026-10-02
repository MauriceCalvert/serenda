"""The PEER's bar-to-bar RESTATEMENT, mined from the two-actuator clavier corpus (pure core; his Q2 ruling of
2026-10-02: "yes, a rhythmic unit per span").

Per movement: of its consecutive pairs of two-voice bars (both voices sound in both), the share in which the peer
attacks the SAME bar-relative 16th slots as the bar before -- the rate at which Bach's slower voice keeps its rhythm
from one bar to the next. The bars, the peer and its slots are `extract_peer_rhythm`'s own (`bars_by_actuator`,
`metre_stable`, `peer_actuator`, `peer_slots`), so this reads exactly the bars the weight profiles pool, an
on-grid-empty slot set included. A metre-changing movement (or a numerator-1 anacrusis marker) is metre-blind and
states no rate; a movement with fewer than `MIN_TWO_VOICE_BARS` pairs states none either, the density's own floor.
Excluded movements are counted, never silently dropped. The YAML writer is `extract_peer_rhythm_io.emit_restate`.

The rate is a per-piece POPULATION (248 movements against the 2026-09-29 corpus: median .256, deciles .06-.63): a
piece draws its own from it, never a pooled constant (the 2026-08-14 rule, peer_rhythm_grammar.md S5, S7).
"""
from __future__ import annotations

from dataclasses import dataclass

from analysis.device.extract_peer_rhythm import bars_by_actuator, metre_stable, peer_actuator, peer_slots
from analysis.device.peer_rhythm_types import NoteRow
from common.constants_two_voice_texture import MIN_TWO_VOICE_BARS


@dataclass(frozen=True)
class MovementRestate:
    """One movement's restatement evidence: the drawn value and its provenance."""
    catalog_number: str
    ordinal: int
    pairs: int          # consecutive two-voice bar pairs read
    restate: float      # the share of them whose peer slot sets are equal


def movement_restate(*, rows: list[NoteRow], meta: dict) -> MovementRestate | str:
    """One movement's restatement row, or the reason it states none."""
    if not metre_stable(meta):
        return "metre unstable or unstated"
    num, den = int(meta["time_num"]), int(meta["time_den"])
    sets: dict[int, frozenset[int]] = {}
    for bar, acts in bars_by_actuator(rows).items():
        got = peer_slots(bar_notes=acts, peer_act=peer_actuator(acts), num=num, den=den) if len(acts) == 2 else None
        if got is not None:
            sets[bar] = got
    pairs = [(sets[b - 1], sets[b]) for b in sorted(sets) if b - 1 in sets]
    if len(pairs) < MIN_TWO_VOICE_BARS:
        return f"fewer than {MIN_TWO_VOICE_BARS} consecutive two-voice bar pairs"
    return MovementRestate(catalog_number=str(meta["catalog_number"]), ordinal=int(meta["ordinal"]),
                           pairs=len(pairs), restate=round(sum(a == b for a, b in pairs) / len(pairs), 4))


def mine_restate(*, rows_by_movement: dict[int, list[NoteRow]],
                 meta_by_movement: dict[int, dict]) -> tuple[tuple[MovementRestate, ...], dict[str, int]]:
    """Every movement's row, sorted by catalogue, and the excluded movements counted by reason."""
    found: list[MovementRestate] = []
    excluded: dict[str, int] = {}
    for mid in sorted(rows_by_movement):
        got = movement_restate(rows=rows_by_movement[mid], meta=meta_by_movement[mid])
        if isinstance(got, str):
            excluded[got] = excluded.get(got, 0) + 1
            continue
        found.append(got)
    return tuple(sorted(found, key=lambda r: (r.catalog_number, r.ordinal))), excluded
