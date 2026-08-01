"""Compose a prelude on Bach's pinned cell, with his first bars spliced over the opening.

    python tools/analysis/pin_prelude_cli.py --movement 1564 --key Cm --bars 32

The prelude rung of the Bach-vs-engine divergence study. Two things come from the corpus
-- the opening figure (as the piece's invariant cell) and the literal first two bars --
and every decision after that is the engine's, which is what the study reads.

BWV 847 must be read from movement 1564 (`bwv0847_01.mid`), NOT from `vMovement`: the
preferred reading of that work sits its right hand a whole octave too high (#0243).

The join at the end of the pinned bars is a SEAM, not a voice-leading -- see
`analysis.proof.prelude_pin`. Read past it.
"""
from __future__ import annotations

import argparse
import os
import sqlite3
import sys
from fractions import Fraction
from pathlib import Path

from analysis.io.selection import default_corpus
from analysis.proof.prelude_pin import PinnedVocab, opening, pin_cell, splice
from common.domain import Note
from common.note_event import NoteEvent
from composition_model.prelude_arch import PreludeArchModel
from driver import compose
from exordium.exordium_writer import NOTE_WRITER, REAL_MID_WRITER
from subject_generator.subject_writer_shared import VOICE_VELOCITIES

# The cell is the figure, not the bar: BWV 847 states its shape in eight semiquavers and
# then repeats it, so pinning a whole bar would pin the repetition as part of the motif.
_CELL_NOTES: int = 8
_PIN_BARS: int = 2
_GENRE: str = "wtc_prelude"


def _events(notes: list[Note]) -> list[NoteEvent]:
    """The .note event list, exactly as `driver_outputs` builds it (1:1, no ornament
    realisation -- the .note carries the mechanical SIGNED surface)."""
    return [NoteEvent(onset=n.onset, duration=n.duration, pitch=n.pitch,
                      channel=n.voice, velocity=VOICE_VELOCITIES[n.voice])
            for n in notes]


def _write(*, final: list[Note], metre: tuple[int, int], home_key: str,
           tempo_bpm: int, out: Path) -> None:
    """The engraved `.note` and a mechanical `.mid` beside it.

    Written here rather than by `driver.compose` because compose serialises its OWN
    note list and the splice happens after it returns -- its writers would emit the
    un-pinned opening. Same two ports the driver wires at its edge, same event list,
    so the bytes are what the driver would have produced for these notes.

    The `.mid` is the SCORE render: mechanical timing, no humanisation. Auditioning it
    under the real listening condition (harpsichord, Werckmeister III, A4=415) is the
    REAPER path in workflow/runbook.md, which takes this file.
    """
    events: list[NoteEvent] = _events(final)
    NOTE_WRITER.write_note(events=events, metre=metre, path=out)
    mid: Path = out.with_suffix(".mid")
    REAL_MID_WRITER.write_mid(events=events, metre=metre, home_key=home_key,
                              path=mid, tempo_bpm=tempo_bpm)
    print(f"  wrote       {out}")
    print(f"  wrote       {mid}   ({len(final)} notes at {tempo_bpm} bpm)")


def _report(*, pinned: list[Note], engine: list[Note], final: list[Note],
            cell, bars: int, metre: tuple[int, int]) -> None:
    """What was pinned, what was displaced, and where the seam is."""
    until: Fraction = bars * Fraction(metre[0], metre[1])
    dropped: int = sum(1 for n in engine if n.onset < until)
    print(f"  cell        {cell.name}: intervals {cell.intervals} "
          f"durations {[str(d) for d in cell.durations]}")
    print(f"  pinned      {len(pinned)} notes over bars 1-{bars}")
    print(f"  displaced   {dropped} engine notes in those bars")
    print(f"  continued   {len(final) - len(pinned)} engine notes from bar {bars + 1}")
    for voice in sorted({n.voice for n in final}):
        last = [n for n in pinned if n.voice == voice]
        nxt = [n for n in final if n.voice == voice and n.onset >= until]
        if last and nxt:
            print(f"  SEAM v{voice}   {last[-1].pitch} -> {nxt[0].pitch} "
                  f"({nxt[0].pitch - last[-1].pitch:+d} semitones) at bar {bars + 1}")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--corpus", default=os.path.join(default_corpus(), "canonical.db"))
    ap.add_argument("--movement", type=int, required=True, help="corpus movement id")
    ap.add_argument("--key", default="Cm", help="home key, e.g. Cm")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--bars", type=int, default=32, help="total bars to compose")
    ap.add_argument("--pin-bars", type=int, default=_PIN_BARS)
    ap.add_argument("--family", default="spun_gesture",
                    help="second-voice texture for the HEAD/SPIN spans: spun_gesture "
                         "(held support, the shipped default), spun_dialogue (moving "
                         "peer), spun_parallel, spun_suspension")
    ap.add_argument("--out", type=Path, required=True, help="output .note path")
    ns = ap.parse_args(argv)

    conn = sqlite3.connect(f"file:{ns.corpus}?mode=ro", uri=True)
    pinned, metre = opening(conn, ns.movement, bars=ns.pin_bars)
    upper: list[Note] = [n for n in pinned if n.voice == 0][:_CELL_NOTES]
    cell = pin_cell(pitches=[n.pitch for n in upper],
                    durations=[n.duration for n in upper],
                    key=ns.key, name=f"pinned:movement-{ns.movement}")

    print(f"PIN -- {_GENRE} on movement {ns.movement}, {ns.key}, seed {ns.seed}, "
          f"{ns.bars} bars, metre {metre[0]}/{metre[1]}, texture {ns.family}:")
    result = compose(
        brief_dict={"genre": _GENRE, "home_key": ns.key, "seed": ns.seed},
        output_dir=None, total_bars=ns.bars,
        model=PreludeArchModel(vocab=PinnedVocab(seed=cell),
                               spun_family=ns.family),
    )
    final: list[Note] = splice(
        engine=result.notes, pinned=pinned, bars=ns.pin_bars, metre=metre)
    _report(pinned=pinned, engine=result.notes, final=final, cell=cell,
            bars=ns.pin_bars, metre=metre)
    assert result.brief is not None and result.tempo is not None, (
        "compose returned no resolved brief/tempo, so the render cannot be re-emitted "
        "without re-resolving them -- which would risk a different answer")
    _write(final=final, metre=metre, home_key=result.brief.home_key,
           tempo_bpm=result.tempo, out=ns.out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
