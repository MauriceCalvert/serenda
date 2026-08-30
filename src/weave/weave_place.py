# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Placement: realise a weave line into pitched, timed ``Placed`` notes (design nvoice_weave_realizer).

The placement primitive, the analogue of the prototype's ``realize``: it seats a (possibly
transposed) line at a chosen octave and onset, with optional cadential ficta and a temporal
subset (a breath that rests notes off the ends, leaving silence). Pitch is the L025
``diatonic_pos_to_midi`` path (natural minor; ficta is a post-hoc +/-1 colour, the corpus
alteration pattern), so a level-0 placement is byte-identical to ``realise_statement_voices``.
``place_stack`` seats a full-complex entry through ``theory.stack_seat`` (the certified geometry
the demo renders); ``seat_octave_for`` is the deterministic register search (the prototype's
``seat_line``).
"""
from fractions import Fraction

from theory.harmony_scale import (
    MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi, parse_key)
from theory.stack_seat import seat_triple

from weave.weave_line import WeaveLine, transposed
from weave.weave_note import Placed

Band = tuple[int, int]

# The seat search spans keyboard octaves (pos = octave*7 + ...): 0..10 covers MIDI 0..127.
_SEAT_OCTAVES: tuple[int, ...] = tuple(range(0, 11))


def _scale(key: str) -> tuple[int, tuple[int, ...]]:
    root_pc, mode = parse_key(key=key)
    return root_pc, MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST


def realized_midis(line: WeaveLine, key: str, seat_octave: int, level: int) -> list[int]:
    """The MIDI pitches of the whole line at ``(seat_octave, level)`` -- the seat search reads
    this without minting notes."""
    root_pc, scale = _scale(key)
    base: int = seat_octave * 7 + (line.degrees[0] - 1) + level
    return [diatonic_pos_to_midi(pos=base + pl, root_pc=root_pc, scale=scale)
            for pl in line.pitch_levels]


def realize_line(
    *, line: WeaveLine, key: str, seat_octave: int, level: int, voice: int,
    onset: Fraction, role: str, prov: str,
    ficta: dict[int, int] | None = None, drop_head: int = 0, drop_tail: int = 0,
) -> list[Placed]:
    """Seat ``line`` transposed ``level`` steps with its pl=0 reference in ``seat_octave``, at
    absolute ``onset`` in ``voice``. ``drop_head``/``drop_tail`` rest that many notes off the
    ends (their time stays silent). ``ficta[i]`` adds +/-1 semitone to kept note ``i``."""
    assert drop_head >= 0 and drop_tail >= 0, (drop_head, drop_tail)
    root_pc, scale = _scale(key)
    base: int = seat_octave * 7 + (line.degrees[0] - 1) + level
    out: list[Placed] = []
    local: Fraction = Fraction(0)
    n: int = len(line.degrees)
    for i in range(n):
        if drop_head <= i < n - drop_tail:
            pos: int = base + line.pitch_levels[i]
            midi: int = diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)
            out.append(Placed(
                pitch=midi + (ficta or {}).get(i, 0), onset=onset + local,
                duration=line.durations[i], voice=voice, degree=(pos % 7) + 1,
                role=role, prov=f"{prov}.n{i}"))
        local += line.durations[i]
    return out


def seat_octave_for(*, line: WeaveLine, key: str, level: int, band: Band, centre: int) -> int:
    """The in-band seat octave whose realised median MIDI is nearest ``centre`` (deterministic,
    lowest octave wins a tie). ``band`` is the soft seating window; the hard compass is the
    gate's. Asserts a seat exists."""
    best: tuple[int, int] | None = None
    for octave in _SEAT_OCTAVES:
        midis: list[int] = realized_midis(line, key, octave, level)
        if min(midis) < band[0] or max(midis) > band[1]:
            continue
        median: int = sorted(midis)[len(midis) // 2]
        score: int = abs(median - centre)
        if best is None or score < best[0]:
            best = (score, octave)
    assert best is not None, f"no seat for {line.name}@{level:+d} in band {band} ({key})"
    return best[1]


def place_stack(
    *, lines: tuple[WeaveLine, ...], order: tuple[int, ...], level: int, key: str,
    metre: tuple[int, int], onset: Fraction, prov: str, roles: tuple[str, ...],
) -> list[Placed]:
    """A full-complex entry: the lines transposed ``level`` steps, seated in ``order`` (line ids
    top-to-bottom) by the certified per-clef geometry ``seat_triple``, shifted to ``onset``.
    ``roles[line_id]`` names each line so the measure can read the subject-bearer."""
    tl: list[WeaveLine] = [transposed(lines[i], level) for i in range(len(lines))]
    triple = [(list(t.degrees), list(t.durations), list(t.pitch_levels)) for t in tl]
    notes = seat_triple(lines=triple, order=order, key=key, metre=metre)
    out: list[Placed] = []
    for note in notes:
        line_id: int = order[note.voice]
        out.append(Placed(
            pitch=note.pitch, onset=note.onset + onset, duration=note.duration,
            voice=note.voice, degree=note.degree, role=roles[line_id],
            prov=f"{prov}/v{note.voice}:{roles[line_id]}@{level:+d}"))
    return out
