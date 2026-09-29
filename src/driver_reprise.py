"""Reprise (repeat-realisation) and fault-to-trace transforms for the driver.

Split out of ``driver`` (M008 size). ``_expand_reprises`` realises binary repeats at
performance time (A004), and ``_expand_reprise_articulation`` refuses to carry the
articulation records across one (below); ``_faults_to_trace`` maps piece
faults onto the tracer's bar/beat coordinates. ``driver`` re-imports every name below
so callers resolve them unchanged. Pure move: the bodies are byte-for-byte the
historic ``driver`` definitions.
"""
from fractions import Fraction

from checker.pair_scope import VoiceNames
from checker.piece_checker import PieceFault
from checker.piece_checker_render import voices as voices_named
from exordium.exordium_writer import _Event
from humanisation.engine import Articulation
from theory.metre import bar_and_beat
from tracer import Fault


def _expand_reprises(
    events: list[_Event],
    reprises: list[tuple[int, int]],
    bar_length: Fraction,
) -> list[_Event]:
    """Realise repeats at performance time (A004). Each reprise is an
    inclusive 1-based bar range; in performance order, each is sounded
    twice, the segments laid contiguously -- so binary [(1,8),(9,16)] plays
    A A B B. The reprises must partition the piece (the periodic model's
    two halves do); an empty list returns the events unchanged (the
    through-composed models perform once)."""
    if not reprises:
        return events
    out: list[_Event] = []
    cursor: Fraction = Fraction(0)
    for start_bar, end_bar in reprises:
        seg_start: Fraction = (start_bar - 1) * bar_length
        seg_end: Fraction = end_bar * bar_length
        seg_len: Fraction = seg_end - seg_start
        segment: list[_Event] = [
            e for e in events if seg_start <= e.onset < seg_end
        ]
        for _pass in range(2):
            for e in segment:
                out.append(_Event(
                    onset=cursor + (e.onset - seg_start),
                    duration=e.duration,
                    pitch=e.pitch,
                    channel=e.channel,
                    velocity=e.velocity,
                ))
            cursor += seg_len
    return out


def _expand_reprise_articulation(
    articulation_by_voice: Articulation,
    reprises: list[tuple[int, int]],
) -> Articulation:
    """The articulation records for a reprised performance: unchanged with no reprise, and
    REFUSED across one while any voice carries records.

    Until 2026-09-29 this remapped bare labels through the reprise transform, which was exact: a
    label belongs to its note wherever the note sounds. A record also carries `rest_follows`, a
    fact of the WRITTEN score that a repeat changes: the last note of a first pass is followed by
    the segment's own opening, not by what followed it on the page, so a remapped record would fill
    through (or stop short of) a rest the performed score does not have. The humaniser reads the
    score before any repeat, so the fact cannot be recomputed here from what the records hold. No
    composition model reprises today (`reprise_bars` returns [] in every model); the day one does,
    expand the written notes through the reprise BEFORE humanising, so every record is computed on
    the score as performed."""
    assert not reprises or not any(articulation_by_voice.values()), (
        f"reprises {reprises} with articulation records: a record's rest_follows is read from the "
        f"written score, and a repeat changes what follows the last note of each first pass. Expand "
        f"the written notes through the reprise before humanising (driver_reprise docstring)")
    return articulation_by_voice


def _faults_to_trace(
    faults: list[PieceFault],
    metre: tuple[int, int],
    names: VoiceNames,
) -> list[Fault]:
    """Piece faults on the tracer's bar/beat coordinates.

    Both the bar/beat arithmetic and the naming of the voices are the checker's
    (`theory.metre.bar_and_beat`, `piece_checker_render.voices`), so the .trace and
    the console line cannot drift into two vocabularies -- which is what they had
    done: the trace said `voices (0, 1)` and the console `voices=()`. The bar length
    argument went with the inlined arithmetic: `bar_and_beat` derives it from the
    metre, so passing it too would be two sources for one number. *names* is the pair
    input's (`PairScope.names`): at the compose gate the formation's labels."""
    out: list[Fault] = []
    for f in faults:
        bar, beat = bar_and_beat(onset=f.onset, metre=metre)
        out.append(Fault(
            bar=bar, beat=beat, category=f.kind,      # beat is a Fraction; keep it exact (#0301)
            message=f"{voices_named(f.voices, names)}: {f.detail}",
            severity=f.severity,
        ))
    return out
