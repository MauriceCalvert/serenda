"""Collect a sweep's accepted subjects into ONE flat `subjects.yaml` (operator, 2026-11-28; metre-free 2026-11-29).

A subject is a LINE (pitches and durations) and belongs to no metre. It is VALID for every metre whose bar length the
line fills and whose certification it passed: the sweep certifies each line under every frame it fits
(`subject_dcp_mapping.valid_frames`), and each certification is one receipt
(`<run>/<frame>/candidates/candidate_*.yaml`) listing its combinations, accepted when the watcher also found a clean
audition for it (the `.audition` claim beside the receipt, which names the audition file).

Each accepted LINE becomes ONE entry, whatever frames it came from:

    id             the mode letter (C major, A minor) and seven base-36 digits of the line's own hash: a function of
                   the line alone, so an id never changes when other subjects come and go, and names the subject in
                   EVERY metre it is valid in
    stem, key, opening_degree
    line           the subject: degrees, durations, pitch_levels, alteration (when any), head_notes, spin_notes
    frames         one record per metre the line is valid in, ordered by metre and bars:
        frame          {metre, bars, harmonic_rhythm, voice_count} -- the frame the certification ran under
        audition       the audition file's own name in its run, for finding the MIDI; its seven fixed digits MQRSTUD
                       (subject_dcp_audition_name) are this metre's counts: the notes of the subject, countersubject
                       and second countersubject, the strettos, the invertible distances and the clean devices
        devices        the clean devices this metre certified
        combinations   the receipt's kept combinations, best first, verbatim but for the subject fields lifted into `line`

The same line certified in the same frame by two runs is kept once, the later run's record winning."""
from pathlib import Path

import yaml

from subject_generator.subject_dcp_audition_name import base36, digit
from subject_generator.subject_dcp_sweep_records import CANDIDATE_DIR, SWEEP_RECORD

SUBJECTS_VERSION: int = 2
_PREFIX_LENGTH: int = 7                      # the seven fixed digits of an audition name
_DEVICES_AT: int = 6                         # the device digit's place in it
_LIFTED: dict[str, str] = {"subject_degrees": "degrees", "subject_durations": "durations",
                           "subject_pitch_levels": "pitch_levels", "subject_alteration": "alteration",
                           "kopfmotiv_notes": "head_notes", "fortspinnung_notes": "spin_notes"}
_DIGITS: str = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"
_MODE_LETTERS: str = "AC"                    # A minor, C major: the first digit of every audition name
_ID_DIGITS: int = 7                           # 36**7 values: two subjects sharing one by chance is a refusal, not a repair


def _name_of(claim: Path) -> str:
    """The general audition file's name a claim records."""
    names = yaml.safe_load(claim.read_text(encoding="utf-8"))
    assert isinstance(names, dict) and names.get("general"), f"{claim} records no general audition"
    return str(names["general"])


def lift_line(row: dict) -> dict:
    """The subject fields of a combination row, under the names a catalogue entry's `line` gives them."""
    return {name: row[field] for field, name in _LIFTED.items() if field in row}


def strip_line(row: dict) -> dict:
    """A combination row without the subject fields its entry lifts into `line`."""
    return {k: v for k, v in row.items() if k not in _LIFTED}


def _frame_record(receipt: Path, *, frame: dict, audition: str, rows: list[dict]) -> tuple[str, dict, dict]:
    """One certification's record from its receipt rows: the line (the rows must agree on it), then its frame record."""
    line = lift_line(rows[0])
    for row in rows:
        assert lift_line(row) == line, (
            f"{receipt}: its combinations disagree on the subject they share")
    fixed = audition.removesuffix(".mid").replace("-", "")[:_PREFIX_LENGTH]
    assert len(fixed) == _PREFIX_LENGTH and fixed[0] in _MODE_LETTERS and all(c in _DIGITS for c in fixed[1:]), (
        f"{audition} is no audition name")
    record = {"frame": {"metre": list(frame["metre"]), "bars": frame["bars"],
                        "harmonic_rhythm": frame.get("harmonic_rhythm", "bar"),
                        "voice_count": 3 if fixed[3] != "0" else 2},
              "audition": audition, "devices": _DIGITS.index(fixed[_DEVICES_AT]),
              "combinations": [strip_line(row) for row in rows]}
    return receipt.stem, line, record


def _suffix(stem: str) -> str:
    """Seven base-36 digits from the hash a stem ends in (`candidate_<key>_d<opening>_<sha256>`)."""
    return base36(int(stem.rsplit("_", 1)[1], 16) % 36 ** _ID_DIGITS).rjust(_ID_DIGITS, "0")


def entry_id(mode_letter: str, stem: str) -> str:
    """The id of the catalogue entry whose line the stem `candidate_<key>_d<opening>_<hash>` names."""
    assert mode_letter in _MODE_LETTERS, f"mode letter {mode_letter!r} is neither A nor C"
    return mode_letter + _suffix(stem)


def collect_run(run: Path, *, min_devices: int = 0) -> list[tuple[str, dict, dict]]:
    """The accepted certifications of one run, with at least *min_devices* clean devices, as (stem, line, frame record)
    in receipt order: a line valid in several frames appears once per frame."""
    records = sorted(run.glob(f"*/{SWEEP_RECORD}"))
    assert records, f"no sweep frames at {run}"
    found: list[tuple[str, dict, dict]] = []
    for record in records:
        frame = yaml.safe_load(record.read_text(encoding="utf-8"))["frame"]
        for receipt in sorted((record.parent / CANDIDATE_DIR).glob("candidate_*.yaml")):
            claim = receipt.with_suffix(".audition")
            rows = yaml.safe_load(receipt.read_text(encoding="utf-8"))["combinations"]
            if not claim.is_file() or not rows:
                continue
            stem, line, frame_record = _frame_record(receipt, frame=frame, audition=_name_of(claim), rows=rows)
            if frame_record["devices"] >= min_devices:
                found.append((stem, line, frame_record))
    return found


def frame_key(record: dict) -> tuple:
    frame = record["frame"]
    return tuple(frame["metre"]), frame["bars"], frame["harmonic_rhythm"], frame["voice_count"]


def subjects_file(runs: list[Path], *, min_devices: int = 0) -> dict:
    """The one file's content for *runs*: each line once with a record per frame it is valid in (a later run replacing
    an earlier one for the same line and frame), ordered by id."""
    lines: dict[str, dict] = {}
    frames: dict[str, dict[tuple, dict]] = {}
    for run in runs:
        for stem, line, record in collect_run(run, min_devices=min_devices):
            assert lines.setdefault(stem, line) == line, f"{stem}: two certifications disagree on the line"
            frames.setdefault(stem, {})[frame_key(record)] = record
    entries: list[dict] = []
    for stem, line in lines.items():
        records = [frames[stem][key] for key in sorted(frames[stem])]
        _, key, opening, _hash = stem.split("_")
        mode: str = records[0]["audition"][0]
        assert all(r["audition"][0] == mode for r in records), f"{stem}: its frames disagree on the mode"
        entries.append({"id": mode + _suffix(stem), "stem": stem, "key": key,
                        "opening_degree": int(opening.removeprefix("d")), "line": line, "frames": records})
    ordered = sorted(entries, key=lambda entry: entry["id"])
    assert len({entry["id"] for entry in ordered}) == len(ordered), (
        f"two subjects share an id: widen _ID_DIGITS (now {_ID_DIGITS}) in {__name__}")
    return {"version": SUBJECTS_VERSION, "sources": [str(run) for run in runs], "subject_count": len(ordered),
            "frame_count": sum(len(entry["frames"]) for entry in ordered), "subjects": ordered}


__all__ = ["SUBJECTS_VERSION", "collect_run", "digit", "entry_id", "frame_key", "lift_line", "strip_line", "subjects_file"]
