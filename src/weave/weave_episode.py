# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""Episodes: a certified sequence model marched by step, two voices weaving over a dwell.

An episode is where the texture travels. A sequence model is a pair of half-bar cells (a top and
a bottom, drawn from the complex) that stays counterpoint-clean over ``copies`` diatonic copies
when the seat is held and the transposition level steps by ``direction`` each copy -- so the whole
figure marches (descending toward a relaxation, ascending toward an arrival). The two weaving
voices carry the cells; the third HOLDS a dwell tone per the dwell law (weave_dwell: between the
weaving pair, under its apex, within an octave of its previous dwell). Cells (not whole lines)
are the episode currency because a half-bar cell is portable at half-bar stride (the
metre-anchoring law: its internal dissonances are sub-beat).
"""
from fractions import Fraction

from common.constants import FULL_MIDI_RANGE
from weave.weave_complex import WeaveComplex
from weave.weave_dwell import dwell_lane, dwell_note
from weave.weave_gate import gate_faults
from weave.weave_line import WeaveLine, sliced
from weave.weave_note import Placed, surface_sorted, to_notes
from weave.weave_place import realize_line, seat_octave_for

_UNBOUNDED: dict[int, tuple[int, int]] = dict.fromkeys((0, 1, 2), FULL_MIDI_RANGE)
Model = tuple[WeaveLine, WeaveLine, int]  # (top cell, bottom cell, direction)


def _base_name(line: WeaveLine) -> str:
    return line.name.split("[")[0]


def half_bar_cells(cx: WeaveComplex) -> list[WeaveLine]:
    """Every contiguous cell of the complex whose duration is exactly half a bar -- the
    beat-to-beat-portable episode currency."""
    half: Fraction = Fraction(cx.metre[0], cx.metre[1]) / 2
    cells: list[WeaveLine] = []
    for line in cx.lines:
        for i in range(len(line.degrees)):
            acc: Fraction = Fraction(0)
            for j in range(i, len(line.degrees)):
                acc += line.durations[j]
                if acc == half:
                    cells.append(sliced(line, i, j + 1))
                    break
                if acc > half:
                    break
    return cells


def _march(cx: WeaveComplex, top: WeaveLine, bot: WeaveLine, direction: int,
           copies: int, seat_top: int, seat_bot: int, onset: Fraction) -> list[Placed]:
    stride: Fraction = top.total
    out: list[Placed] = []
    for c in range(copies):
        level: int = direction * c
        base: Fraction = onset + c * stride
        out += realize_line(line=top, key=cx.key, seat_octave=seat_top, level=level, voice=0,
                            onset=base, role=top.name, prov=f"seq.c{c}.top")
        out += realize_line(line=bot, key=cx.key, seat_octave=seat_bot, level=level, voice=2,
                            onset=base, role=bot.name, prov=f"seq.c{c}.bot")
    return out


def sequence_models(cx: WeaveComplex, copies: int = 3) -> list[Model]:
    """The (top cell, bottom cell, direction) triples that march clean over ``copies`` stepped
    copies (unbounded ranges -- counterpoint only). Top seats to the treble centre, bottom to the
    bass centre; the level steps each copy so the figure travels."""
    cells: list[WeaveLine] = half_bar_cells(cx)
    out: list[Model] = []
    for top in cells:
        for bot in cells:
            if _base_name(top) == _base_name(bot):
                continue
            st: int = seat_octave_for(line=top, key=cx.key, level=0, band=cx.bands[0], centre=cx.centres[0])
            sb: int = seat_octave_for(line=bot, key=cx.key, level=0, band=cx.bands[2], centre=cx.centres[2])
            for direction in (-1, 1):
                placed = _march(cx, top, bot, direction, copies, st, sb, Fraction(0))
                if not gate_faults(notes=to_notes(surface_sorted(placed), cx.key),
                                   metre=cx.metre, compass=_UNBOUNDED):
                    out.append((top, bot, direction))
    return out


def _seat(cx: WeaveComplex, cell: WeaveLine, voice: int) -> int:
    return seat_octave_for(line=cell, key=cx.key, level=0, band=cx.bands[voice],
                           centre=cx.centres[voice])


def episode_notes(
    *, cx: WeaveComplex, model: Model, weave_voices: tuple[int, int], dwell_voice: int,
    onset: Fraction, copies: int, prov: str, exchange: bool = False, prev: int | None = None,
) -> list[Placed] | None:
    """Realise ``copies`` of the sequence ``model``: the two ``weave_voices`` carry the marching
    cells (higher voice on top), ``dwell_voice`` holds a lawful dwell per copy -- in the lane between
    the copy's attacking pair, under its planned apex, within an octave of the previous dwell
    (weave_dwell). ``prev`` is the dwell voice's last sounding pitch BEFORE this episode, so the
    FIRST copy's dwell is drawn nearest the voice's own line and within an octave of it too, instead
    of at the lane's floor next to the lower voice (#0430); None where no surface precedes it.
    With ``exchange`` the two voices trade the top and bottom cells on alternate
    copies (voice-exchange -- roles rotate continuously) while the register positions hold.
    None when any copy holds no lawful dwell: the model is not certified at this chunk."""
    top, bot, direction = model
    v_hi, v_lo = weave_voices
    stride: Fraction = top.total
    seats: dict[tuple[str, int], int] = {
        (top.name, v_hi): _seat(cx, top, v_hi), (bot.name, v_lo): _seat(cx, bot, v_lo),
        (bot.name, v_hi): _seat(cx, bot, v_hi), (top.name, v_lo): _seat(cx, top, v_lo)}
    apex: int | None = None if cx.apex is None else cx.apex[dwell_voice]
    out: list[Placed] = []
    for c in range(copies):
        level: int = direction * c
        base: Fraction = onset + c * stride
        hi_cell, lo_cell = (bot, top) if (exchange and c % 2 == 1) else (top, bot)  # lawcheck: L028 copy-index parity, a plain count not a musical unit
        hi = realize_line(line=hi_cell, key=cx.key, seat_octave=seats[(hi_cell.name, v_hi)],
                          level=level, voice=v_hi, onset=base, role=hi_cell.name,
                          prov=f"{prov}.c{c}.hi")
        lo = realize_line(line=lo_cell, key=cx.key, seat_octave=seats[(lo_cell.name, v_lo)],
                          level=level, voice=v_lo, onset=base, role=lo_cell.name,
                          prov=f"{prov}.c{c}.lo")
        out += hi + lo
        dwell: Placed | None = dwell_note(
            key=cx.key, metre=cx.metre, surface=out, harmony=[hi[0].pitch, lo[0].pitch], prev=prev,
            lane=dwell_lane(band=cx.bands[dwell_voice], apex=apex, upper=hi[0].pitch,
                            lower=lo[0].pitch),
            onset=base, duration=stride, voice=dwell_voice, prov=f"{prov}.c{c}.dwell")
        if dwell is None:
            return None
        out.append(dwell)
        prev = dwell.pitch
    return out
