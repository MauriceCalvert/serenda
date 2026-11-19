"""Write an automatically ornamented Standard Prelude audition."""

import argparse
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

import yaml
from midi_read import MidiRead
from annotation.formation_line import formation_line_of_binding
from checker.audition_gate import assert_audition_clean
from checker.pair_scope import PAIR_DEFAULT
from checker.piece_checker import check_piece, report_faults
from common.constants import _ROOT
from common.constants_cadence import OPTIONAL_ORNAMENT_LIMITS
from common.domain import HarmonicGrid, HarmonicSlot
from common.note_event import NoteEvent
from driver_scoring import scoring_from_formation
from exordium.exordium_buildmid import NOTE_WRITER, REAL_MID_WRITER
from mix.consort import load_consort
from planner.keyboard_ornament_placement import place_keyboard_ornaments
from standard_prelude import _CONSORT, _STEM, _TEMPO, _build
from theory.grid_harmony import degree_of_pc, triad_pcs

_PHRASE_BARS = 4
_PITCH_CLASSES = 12
# The reference's bar-level harmonic frame for local spelling.
_FRAME = (
    ("I", "T", 1), ("ii", "PD", 2), ("IV", "PD", 4), ("V", "D", 5),
    ("I", "T", 1), ("vi", "T", 6), ("V", "D", 5), ("V", "D", 5),
    ("I", "T", 1), ("IV", "PD", 4), ("V", "D", 5), ("IV", "PD", 4),
    ("I", "T", 1), ("I", "T", 1), ("V", "D", 5), ("I", "T", 1),
)


def _reference_grid(key: str, bar: Fraction) -> HarmonicGrid:
    roots = (0, 2, 4, 5, 7, 9, 11)
    return HarmonicGrid(slots=tuple(
        HarmonicSlot(start=i * bar, end=(i + 1) * bar, local_key=key, function=function, numeral=numeral,
                     root_pc=roots[degree - 1], chord_pcs=triad_pcs(key, degree),
                     raised_natural_pcs=frozenset(), is_dominant_prep=False)
        for i, (numeral, function, degree) in enumerate(_FRAME)
    ))


def write_automatic_audition(piece: MidiRead, stem: Path, *, consort: str, rate: str, tempo_bpm: int) -> None:
    binding, _mix = load_consort(consort, voice_count=len(piece.base_velocity))
    scoring = scoring_from_formation(binding)
    capabilities = scoring.voice_capabilities()
    bar = Fraction(*piece.metre)
    notes = [replace(note, degree=degree_of_pc(pc=note.pitch % _PITCH_CLASSES, key=piece.home_key))
             for note in piece.notes]  # lawcheck: L028 pitch reduced to pitch class for lookup
    notes, selected = place_keyboard_ornaments(
        notes, _reference_grid(piece.home_key, bar), capabilities,
        rate=rate, bar=bar, bars_per_phrase=_PHRASE_BARS, tempo_bpm=tempo_bpm,
    )
    faults = check_piece(notes, piece.metre, voice_ranges={v: cap.compass for v, cap in capabilities.items()},
                         pairs=PAIR_DEFAULT)
    report_faults(faults=faults, metre=piece.metre, names=PAIR_DEFAULT.names(present=set(capabilities)))
    assert_audition_clean(faults=faults, context=stem.name)
    events = [NoteEvent(Fraction(n.onset), Fraction(n.duration), n.pitch, n.voice, piece.base_velocity[n.voice])
              for n in notes]
    programs = {voice: instrument.gm_program for voice, instrument in scoring.assignments.items()}
    NOTE_WRITER.write_note(events, piece.metre, stem.with_suffix(".note"))
    REAL_MID_WRITER.write_mid(events, piece.metre, piece.home_key, stem.with_suffix(".mid"), tempo_bpm, programs)
    formation = formation_line_of_binding(binding=binding, placeholders=frozenset())
    stem.with_suffix(".formation").write_text(formation + "\n", encoding="utf-8")
    stem.with_suffix(".trace").write_text(yaml.safe_dump({
        "rate": rate, "tempo_bpm": tempo_bpm, "notes": len(notes), "errors": 0, "warnings": len(faults),
        "placements": [
            {"bar": int(entry.host.onset // bar) + 1, "voice": entry.host.voice, "onset": str(entry.host.onset),
             "figure": entry.figure, "cost": entry.cost, "pitches": [n.pitch for n in entry.attacks]}
            for entry in selected
        ],
    }), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=_ROOT / "output" / "standard-auto")
    parser.add_argument("--ornamentation", choices=OPTIONAL_ORNAMENT_LIMITS, required=True)
    parser.add_argument("--audition-tempo", type=int, default=_TEMPO)
    args = parser.parse_args()
    assert args.audition_tempo > 0, "audition tempo must be positive"
    args.out.mkdir(parents=True, exist_ok=True)
    piece = _build(args.out / _STEM)
    stem = args.out / f"{_STEM}_auto_{args.ornamentation}"
    write_automatic_audition(piece, stem, consort=_CONSORT, rate=args.ornamentation, tempo_bpm=args.audition_tempo)


if __name__ == "__main__":
    main()
