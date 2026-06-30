"""Born-in-compass exit guard for generators (operator law, 2026-06-29).

Every generator returns through a SINGLE exit that asserts every note it produced
sounds within its voice's instrument range (``Instrument.in_range``; voice ==
instrument). An out-of-range note is a born-in-compass BUG -- the generator must
place the line in register at source, never fold/clamp/nearest-snap a stray pitch
after the fact (L003 / L025 / D008). The assert complains loudly, naming the note,
so the fix is obvious and lands at the generator, not downstream.
"""

from common.domain import Note, Scoring


def assert_in_range(*, notes: list[Note], scoring: Scoring, where: str) -> None:
    """Assert every note sits in its voice instrument's range; loud on failure.

    ``where`` names the calling generator + span so a violation points straight at
    the source. Voices must be scored (voice == instrument); an unscored voice is
    itself a generator bug, asserted with the same loud contract."""
    for n in notes:
        inst = scoring.assignments.get(n.voice)
        assert inst is not None, (
            f"{where}: note at {n.onset} is in unscored voice {n.voice} -- "
            f"voice == instrument, every emitted voice must be scored"
        )
        assert inst.in_range(pitch=n.pitch), (
            f"{where}: voice {n.voice} ({inst.name}) note at {n.onset} is MIDI "
            f"{n.pitch}, OUT OF its instrument range "
            f"[{inst.sounding_low}, {inst.sounding_high}] -- born-in-compass bug: "
            f"fix the generator's register at source; never fold/clamp the pitch "
            f"(operator law; L003/L025/D008)"
        )
