"""Write the opening SUBJECT of every `corpus/samples/` piece into `corpus/subjects/`.

Gesture work, not musical analysis: this reads the `.note` openings under `corpus/samples/`
(operator ruling 2026-07-10 -- `.note` is the head-gesture source) and writes, per piece,
a `.note` + listen-only `.mid` holding just the opening subject and its concurrent bass,
transposed to C major / A minor, under `corpus/subjects/<composer>/`.

    corpus/samples/<composer>/<id>_<slug>.note   (input, opening, up to 128 notes)
        -> corpus/subjects/<composer>/<id>_<slug>.note  (subject track 1 + bass track 2, C/Am)
        -> corpus/subjects/<composer>/<id>_<slug>.mid   (listen-only)

`samples` and `subjects` are SIBLINGS under `corpus/` (input beside output). The subject
rules live in subject_extract; this module is the filesystem driver. Files with no usable
inferred key/metre, a plodding rhythm, or fewer than three notes are skipped and reported.
Run with the checkout's own venv (CLI: tools/corpus/build_subjects_cli.py).
"""

import logging
from fractions import Fraction
from pathlib import Path

from common.constants import _ROOT

from corpus.tools.bass_extract import bass_track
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

_SAMPLES = str(_ROOT / "corpus" / "samples")     # input: the per-composer opening .note files
_SUBJECTS = str(_ROOT / "corpus" / "subjects")   # output: extracted subject+bass, C/Am
_COMPOSERS = ("bach", "telemann", "handel", "scarlatti", "vivaldi")
_SYNTH_TRACK = 1        # the extracted top line -- the subject (upper voice)
_SYNTH_BASS_TRACK = 2   # the concurrent bass under it (lower voice), when the source has one


def _voice_rows(voice: list[Note], origin: Fraction, semitones: int, factor: int,
                barlen: Fraction, den: int, track: int
                ) -> list[tuple[Fraction, Fraction, int, int, Fraction, int]]:
    """One voice rebased on *origin* (the BAR LINE at/before the subject's first note, not the
    first note itself), speed-normalised, transposed and tagged with *track*. Rebasing on the
    bar line PRESERVES each note's metric position, so an anacrusis opening keeps its true beat
    (offset 0 = the notional bar-1 downbeat) instead of being flattened onto beat 1. Sharing
    `origin`/`factor` across voices keeps the subject and its bass aligned."""
    rows: list[tuple[Fraction, Fraction, int, int, Fraction, int]] = []
    for off, midi, dur, _ in voice:
        rebased = (off - origin) * factor
        bar = int(rebased // barlen) + 1
        beat = (rebased % barlen) * den + 1
        rows.append((rebased, dur * factor, track, bar, beat, midi + semitones))
    return rows


def _bar_line_at(offset: Fraction, barlen: Fraction) -> Fraction:
    """The bar line at or before *offset*: the downbeat of the bar it falls in. On the
    notional grid (source offset 0 = bar 1 beat 1) this is `floor(offset/barlen)*barlen`, so a
    downbeat opening (offset 0) rebases on 0 unchanged, while an anacrusis (first note off the
    downbeat) rebases on its bar's downbeat and keeps the pickup at its true beat."""
    return (offset // barlen) * barlen


def _write_subject(header: dict[str, str], chosen: list[Note], bass: list[Note],
                   semitones: int, factor: int, barlen: Fraction, den: int,
                   out_note: Path) -> None:
    """Emit the transposed, rebased, speed-normalised subject (track 1) and its concurrent
    bass (track 2, absent when the source is single-track) as `.note`, then its `.mid`.

    Offsets and durations are scaled by `factor` (>1 slows a double-speed piece back to true
    note values); bar/beat are recomputed from the scaled offset. Both voices are rebased on the
    BAR LINE at/before the subject's first note (not the first note itself), so an anacrusis
    opening keeps its true metric position; the pickup span is recorded in an `## anacrusis`
    header (0 on a downbeat opening) so the geometry analysis can split its tables by it."""
    origin = _bar_line_at(chosen[0][0], barlen)
    rows = _voice_rows(chosen, origin, semitones, factor, barlen, den, _SYNTH_TRACK)
    rows += _voice_rows(bass, origin, semitones, factor, barlen, den, _SYNTH_BASS_TRACK)
    anacrusis: Fraction = (chosen[0][0] - origin) * factor  # rebased offset of the first note
    tonic = "C" if header.get("infermode", "").lower() == "major" else "A"
    head = [f"## sourceFile {header.get('sourcefile', '')}"]
    for field in META_FIELDS:
        key = field.lower()
        value = tonic if key == "inferpitch" else header.get(key, "")
        head.append(f"## {key} {value}")
    head.append(f"## anacrusis {anacrusis}")
    out_note.write_text("\n".join(head + [HEADER] + data_lines(rows)) + "\n", encoding="utf-8")
    convert_note_to_midi(out_note)                       # writes a sibling .midi
    out_note.with_suffix(".midi").replace(out_note.with_suffix(".mid"))


def build_composer(samples: str, composer: str, subjects: str = _SUBJECTS) -> tuple[int, int]:
    """Extract every readily-usable subject for one composer, reading `samples`/<composer> and
    writing `subjects`/<composer> (siblings under corpus/). Returns (written, skipped)."""
    src = Path(samples) / composer
    out = Path(subjects) / composer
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
        bass = bass_track(notes, frozenset(n[3] for n in chosen))
        _write_subject(header, chosen, bass, semitones, factor, Fraction(num, den), den,
                       out / note_path.name)
        written += 1
    logger.info("%s: %d subject(s), %d skipped", composer, written, skipped)
    return written, skipped
