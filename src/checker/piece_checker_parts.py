"""The PART kinds of the piece checker: `part_fusion` and `part_collision` (docs/Tier3_Design/nvoice_parts.md S5.4;
the parts core's K9d).

They visit every pair of sounding voices on DIFFERENT bodies (`PairScope.distinct_pairs`, the mirror of the
shared-body crossing kinds) and hold each pair to the formation's two veto bounds, which only `formation_scope`
carries; `PAIR_DEFAULT` has no such pair, so both kinds are silent for every scoring-free caller. The definitions are
the parts census's (`checker.part_fusion_ruler`, `checker.part_collision_ruler`, on `checker.part_slices`'s clock).
This module only builds that clock from the piece's one metre (bar 1 at offset 0, as `at` numbers bars; the beat is
`theory.metre.beat_length`, the engine's one beat authority since #0476), reads the cadence spans, and renders each
structured hit as a fault through `at` / `window`, naming voices by the pair input's words.

It receives the NOTES, chords intact -- never `check_piece`'s `by_voice`, which keeps a chord's LOWEST member where the
census reads a part by its HIGHEST (`part_slices._top_line`). Both kinds are WARNINGS (D012): S5.4 makes them warnings
at first, and a promotion is decided by Bob's read of the trio (T3, S10.6 item 11).
"""
from fractions import Fraction

from common.constants_piece import PIECE_CADENCE_SPAN_PREFIX
from common.domain import Note
from common.pair_relations_load import load_pair_relations
from theory.metre import bar_length, beat_length

from checker.pair_scope import PairScope, VoiceNames
from checker.part_collision_ruler import COLLISION_RUN, CollisionHit, collision_report
from checker.part_fusion_ruler import FusionHit, fusion_hits
from checker.part_slices import slice_table
from checker.piece_checker_faults import PieceFault, PieceSpan
from checker.piece_checker_render import midi, window


def _beats(value: Fraction) -> str:
    return str(int(value)) if value.denominator == 1 else f"{float(value):g}"


def _fusion_fault(hit: FusionHit, metre: tuple[int, int], names: VoiceNames, bound: int) -> PieceFault:
    a, b = hit.pair
    return PieceFault(kind="part_fusion", onset=hit.start, voices=hit.pair, detail=(
        f"the {names.of(a)} and the {names.of(b)} are fused for {hit.last_bar - hit.first_bar + 1} bars running "
        f"({window(start=hit.start, end=hit.end, metre=metre)}): both sound, attack together, keep within an octave "
        f"and move the same way -- a sustained fusion, past the formation's {bound} (nvoice_parts.md S5.3)"))


def _collision_fault(hit: CollisionHit, metre: tuple[int, int], names: VoiceNames, bound: int) -> PieceFault:
    a, b = hit.pair
    fired = [f"{hit.run_attacks} unison attacks running" if c == COLLISION_RUN
             else f"a unison held {_beats(hit.held_beats)} beats, past the formation's {bound}" for c in hit.conditions]
    return PieceFault(kind="part_collision", onset=hit.start, voices=hit.pair, detail=(
        f"the {names.of(a)} and the {names.of(b)} collide on {midi(*hit.pitches)} "
        f"({window(start=hit.start, end=hit.end, metre=metre)}): {' and '.join(fired)} (nvoice_parts.md S5.3)"))


def part_faults(*, notes: list[Note], metre: tuple[int, int], pairs: PairScope,
                spans: list[PieceSpan] | None) -> list[PieceFault]:
    """`part_fusion` and `part_collision` over every distinct-body pair *pairs* names (module docstring)."""
    voices = sorted({n.voice for n in notes})
    distinct = pairs.distinct_pairs(voices)
    if not distinct:
        return []
    assert pairs.fusion_max_bars is not None and pairs.collision_max_beats is not None, (
        f"pair scope {pairs.name!r} has distinct-body pairs {distinct} but no veto bounds: the part kinds read the "
        f"formation's fusion_max_bars and collision_max_beats, which checker.pair_scope.formation_scope carries")
    relations = load_pair_relations()
    bar = bar_length(metre=metre)
    lines = tuple(bar * i for i in range(int(max(n.onset for n in notes) // bar) + 2))
    table = slice_table(notes=notes, bar_lines=lines)
    names = pairs.names(present=voices)
    cadences = tuple((s.start, s.end, s.exempt_pairs) for s in (spans or [])
                     if s.name.startswith(PIECE_CADENCE_SPAN_PREFIX))
    report = collision_report(table, distinct, relations, (beat_length(metre=metre),) * (len(lines) - 1),
                              pairs.collision_max_beats, cadences)
    return ([_fusion_fault(h, metre, names, pairs.fusion_max_bars)
             for h in fusion_hits(table, distinct, relations, pairs.fusion_max_bars)]
            + [_collision_fault(h, metre, names, pairs.collision_max_beats) for h in report.hits])
