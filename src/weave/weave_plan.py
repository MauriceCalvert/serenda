# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The planner: compile an itinerary of certified transports into a gated woven surface (Step 2/3).

The Example-A itinerary, realised automatically: a rotating fugal exposition (the subject enters
and passes down through the voices at marked entries -- dynamic prominence, register separation,
call-and-response), a descending episode (a certified sequence model marched by step over a
rotating dwell -- the weave and the travel), and the development entries. Every seat, dwell and ficta
is derived by the machinery, not hand-placed; the one authored coordinate is a grammar-legal tail
breath into the episode (a Step-3 repair candidate, never a fault-named rest). The result is asserted
gate-clean. It carries NO final cadence: the close is a separate appended gesture the shared close
engine adds (docs/Tier3_Design/unified_close.md), never a weave-native clausula.
"""
from fractions import Fraction

from weave.weave_complex import WeaveComplex
from weave.weave_episode import Model, sequence_models
from weave.weave_march import episode_notes
from weave.weave_entry import entry_notes
from weave.weave_gate import gate_faults
from weave.weave_note import Placed, surface_sorted, to_notes
from weave.weave_place import realize_line, seat_octave_for
from weave.weave_stretto import stretto_notes


def _voice_line(
    *, cx: WeaveComplex, line_id: int, voice: int, level: int, onset: Fraction, prov: str,
    breaths: tuple[int, int] = (0, 0),
) -> list[Placed]:
    line = cx.lines[line_id]
    seat: int = seat_octave_for(
        line=line, key=cx.key, level=level, band=cx.bands[voice], centre=cx.centres[voice])
    return realize_line(
        line=line, key=cx.key, seat_octave=seat, level=level, voice=voice, pace=cx.pace_for(voice, line.name), onset=onset,
        role=line.name, prov=prov, drop_head=breaths[0], drop_tail=breaths[1])


def _model(cx: WeaveComplex, copies: int, direction: int) -> Model:
    """The S-tail-over-CS1-head sequence model in ``direction`` (Example A's M1 and its ascending
    form), or the first clean model the complex admits in that direction."""
    models = sequence_models(cx, copies=copies)
    assert models, "no clean sequence model -- inadmissible complex"
    preferred = [m for m in models if m[2] == direction
                 and m[0].name.startswith("S[") and m[1].name.startswith("CS1[")]
    if preferred:
        return preferred[0]
    return next(m for m in models if m[2] == direction)


def _dwelling(block: list[Placed] | None, device: str) -> list[Placed]:
    """``block`` as realised. The demonstration's itinerary is FIXED, so a device whose middle voice
    holds no lawful dwell (weave_dwell) refuses the demonstration outright -- it never plays the
    device without its dwell, and there is no other candidate to take."""
    assert block is not None, f"Example A's {device} holds no lawful dwell (weave_dwell's lane/reach)"
    return block


def compose_example_a(cx: WeaveComplex) -> list[Placed]:
    """Realise the full Example-A itinerary as a gate-clean woven surface: a rotating fugal
    exposition in i, a descending episode, entries in III (the modulation, subject treble then
    bass), an ascending episode, a stretto at +3 (the treble apex), and an authentic close in i.
    Every seat, dwell and ficta is derived; the authored coordinates are grammar-legal tail
    breaths at the block seams (Step-3 repair candidates)."""
    bar: Fraction = Fraction(cx.metre[0], cx.metre[1])
    out: list[Placed] = []
    # Exposition (i): the subject enters and passes treble -> inner -> bass at marked entries.
    out += _voice_line(cx=cx, line_id=0, voice=0, level=0, onset=0 * bar, prov="b1/S")
    out += _voice_line(cx=cx, line_id=0, voice=1, level=0, onset=1 * bar, prov="b2/S")
    out += _voice_line(cx=cx, line_id=1, voice=0, level=0, onset=1 * bar, prov="b2/CS1")
    out += _voice_line(cx=cx, line_id=0, voice=2, level=0, onset=2 * bar, prov="b3/S")
    out += _voice_line(cx=cx, line_id=1, voice=1, level=0, onset=2 * bar, prov="b3/CS1")
    out += _voice_line(cx=cx, line_id=2, voice=0, level=0, onset=2 * bar, prov="b3/CS2")
    out += entry_notes(cx=cx, order=(0, 1, 2), level=0, onset=3 * bar, prov="b4", breaths={0: (0, 1)})
    # Descending episode -> the modulation.
    out += _dwelling(episode_notes(cx=cx, model=_model(cx, 4, -1), weave_voices=(0, 2), dwell_voice=1,
                                   onset=4 * bar, copies=4, prov="ep1"), "descending episode")
    # III station: the subject arrives in the mediant, treble then bass (a marked rotation).
    out += entry_notes(cx=cx, order=(0, 1, 2), level=2, onset=6 * bar, prov="III1", breaths={0: (0, 1)})
    out += entry_notes(cx=cx, order=(2, 1, 0), level=2, onset=7 * bar, prov="III2",
                       breaths={0: (0, 1), 1: (0, 1)})
    # Ascending episode -> back toward home.
    out += _dwelling(episode_notes(cx=cx, model=_model(cx, 3, 1), weave_voices=(0, 2), dwell_voice=1,
                                   onset=8 * bar, copies=3, prov="ep2"), "ascending episode")
    # Stretto at +3: bass leads, treble answers a beat later -- the treble apex.
    out += _dwelling(stretto_notes(cx=cx, delta=Fraction(1, 2), lead_voice=2, follow_voice=0,
                                   dwell_voice=1, level=3, onset=10 * bar, prov="st"), "stretto")
    # No final cadence: the close is appended by the shared close engine (unified_close.md).
    return surface_sorted(out)


def compose_and_gate(cx: WeaveComplex) -> list[Placed]:
    """Compose Example A and assert the surface is hard-fault clean (the E010 precondition)."""
    placed = compose_example_a(cx)
    faults = gate_faults(notes=to_notes(placed, cx.key), metre=cx.metre, compass=cx.compass)
    assert not faults, f"woven surface not clean: {[(f.kind, str(f.onset)) for f in faults]}"
    return placed
