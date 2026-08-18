"""Write the opening SUBJECT of every `samples/` piece into `samples/subjects/`.

Gesture work, not musical analysis: this reads the `.note` openings under `samples/`
(operator ruling 2026-07-10 -- `.note` is the head-gesture source) and writes, per piece,
a `.note` + listen-only `.mid` holding just the opening subject, transposed to C major /
A minor, under `samples/subjects/<composer>/`.

    <repo>/samples/<composer>/<id>_<slug>.note   (input, opening, up to 128 notes)
        -> <repo>/samples/subjects/<composer>/<id>_<slug>.note  (subject, C/Am)
        -> <repo>/samples/subjects/<composer>/<id>_<slug>.mid   (listen-only)

The subject rules live in subject_extract; this module is the filesystem driver. Files with
no usable inferred key/metre, a plodding rhythm, or fewer than three notes are skipped and
reported. Run with the checkout's own venv (CLI: tools/corpus/build_subjects_cli.py).
"""

import logging
import os
from fractions import Fraction
from pathlib import Path

from corpus.tools.note_format import META_FIELDS, HEADER, data_lines
from corpus.tools.note_to_midi import convert_note_to_midi
from corpus.tools.subject_extract import (
    Note,
    parse_note,
    reject,
    scale_factor,
    shift,
    subject,
    top_line,
)

logger: logging.Logger = logging.getLogger("build_subjects")

_HERE = os.path.dirname(os.path.abspath(__file__))
_SAMPLES = os.path.normpath(os.path.join(_HERE, "..", "..", "..", "samples"))
_COMPOSERS = ("bach", "telemann", "handel", "scarlatti", "vivaldi")
_SYNTH_TRACK = 1   # the extracted top line is one synthetic voice


def _write_subject(header: dict[str, str], chosen: list[Note], semitones: int,
                   factor: int, barlen: Fraction, den: int, out_note: Path) -> None:
    """Emit the transposed, rebased, speed-normalised subject as `.note`, then its `.mid`.

    Offsets and durations are scaled by `factor` (>1 slows a double-speed piece back to true
    note values); bar/beat are recomputed from the scaled offset."""
    start = chosen[0][0]
    rows: list[tuple[Fraction, Fraction, int, int, Fraction, int]] = []
    for off, midi, dur, _ in chosen:
        rebased = (off - start) * factor
        bar = int(rebased // barlen) + 1
        beat = (rebased % barlen) * den + 1
        rows.append((rebased, dur * factor, _SYNTH_TRACK, bar, beat, midi + semitones))
    tonic = "C" if header.get("infermode", "").lower() == "major" else "A"
    head = [f"## sourceFile {header.get('sourcefile', '')}"]
    for field in META_FIELDS:
        key = field.lower()
        value = tonic if key == "inferpitch" else header.get(key, "")
        head.append(f"## {key} {value}")
    out_note.write_text("\n".join(head + [HEADER] + data_lines(rows)) + "\n", encoding="utf-8")
    convert_note_to_midi(out_note)                       # writes a sibling .midi
    out_note.with_suffix(".midi").replace(out_note.with_suffix(".mid"))


def build_composer(samples: str, composer: str) -> tuple[int, int]:
    """Extract every readily-usable subject for one composer. Returns (written, skipped)."""
    src = Path(samples) / composer
    out = Path(samples) / "subjects" / composer
    assert src.is_dir(), f"no samples for composer {composer!r} at {src}"
    out.mkdir(parents=True, exist_ok=True)
    written, skipped = 0, 0
    for note_path in sorted(src.glob("*.note")):
        header, notes = parse_note(note_path)
        semitones = shift(header)
        den = int(header["timeden"]) if header.get("timeden", "").isdigit() else 0
        num = int(header["timenum"]) if header.get("timenum", "").isdigit() else 0
        if semitones is None or not notes or den == 0 or num == 0:
            logger.info("skip %s (no usable key/metre)", note_path.name)
            skipped += 1
            continue
        chosen = subject(top_line(notes))
        factor = scale_factor([dur for _, _, dur, _ in chosen]) if chosen else 1
        reason = reject(chosen, factor)
        if reason is not None:
            logger.info("skip %s (%s)", note_path.name, reason)
            skipped += 1
            continue
        _write_subject(header, chosen, semitones, factor, Fraction(num, den), den,
                       out / note_path.name)
        written += 1
    logger.info("%s: %d subject(s), %d skipped", composer, written, skipped)
    return written, skipped
