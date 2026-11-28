"""Collect a sweep's accepted subjects into ONE flat `subjects.yaml` (operator, 2026-11-28).

A subject is accepted when its receipt (`<run>/<frame>/candidates/candidate_*.yaml`) lists certified combinations and
the watcher found a clean audition for it (the `.audition` claim beside the receipt, which names the audition file).
Each accepted subject becomes ONE entry, whatever frame it came from:

    id             the audition's name MQRSTUDV (subject_dcp_audition_name) with a sequence unique in the FILE
    audition       the audition file's own name in its run, for finding the MIDI
    stem, key, opening_degree, metre, bars, devices
    line           the subject: degrees, durations, pitch_levels, alteration (when any), head_notes, spin_notes
    combinations   the receipt's kept combinations, best first, verbatim but for the subject fields lifted into `line`

The same subject found by two runs is kept once, the later run's entry winning."""
from pathlib import Path

import yaml

from subject_generator.subject_dcp_audition_name import base36, digit
from subject_generator.subject_dcp_sweep_records import CANDIDATE_DIR, SWEEP_RECORD

SUBJECTS_VERSION: int = 1
_PREFIX_LENGTH: int = 7                      # the seven fixed digits of an audition name
_DEVICES_AT: int = 6                         # the device digit's place in it
_LIFTED: dict[str, str] = {"subject_degrees": "degrees", "subject_durations": "durations",
                           "subject_pitch_levels": "pitch_levels", "subject_alteration": "alteration",
                           "kopfmotiv_notes": "head_notes", "fortspinnung_notes": "spin_notes"}
_DIGITS: str = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def _name_of(claim: Path) -> str:
    """The general audition file's name a claim records."""
    names = yaml.safe_load(claim.read_text(encoding="utf-8"))
    assert isinstance(names, dict) and names.get("general"), f"{claim} records no general audition"
    return str(names["general"])


def _entry(receipt: Path, *, frame: dict, audition: str, rows: list[dict]) -> dict:
    """One subject's entry from its receipt rows; the rows must agree on the subject they share."""
    line = {name: rows[0][field] for field, name in _LIFTED.items() if field in rows[0]}
    for row in rows:
        assert {name: row[field] for field, name in _LIFTED.items() if field in row} == line, (
            f"{receipt}: its combinations disagree on the subject they share")
    _, key, opening, _hash = receipt.stem.split("_")
    fixed = audition.removesuffix(".mid").replace("-", "")[:_PREFIX_LENGTH]
    assert len(fixed) == _PREFIX_LENGTH and all(c in _DIGITS for c in fixed[1:]), f"{audition} is no audition name"
    return {"id": fixed, "audition": audition, "stem": receipt.stem, "key": key,
            "opening_degree": int(opening.removeprefix("d")), "metre": list(frame["metre"]), "bars": frame["bars"],
            "devices": _DIGITS.index(fixed[_DEVICES_AT]), "line": line,
            "combinations": [{k: v for k, v in row.items() if k not in _LIFTED} for row in rows]}


def collect_run(run: Path, *, min_devices: int = 0) -> list[dict]:
    """The accepted subjects of one run, with at least *min_devices* clean devices, in receipt order."""
    records = sorted(run.glob(f"*/{SWEEP_RECORD}"))
    assert records, f"no sweep frames at {run}"
    entries: list[dict] = []
    for record in records:
        frame = yaml.safe_load(record.read_text(encoding="utf-8"))["frame"]
        for receipt in sorted((record.parent / CANDIDATE_DIR).glob("candidate_*.yaml")):
            claim = receipt.with_suffix(".audition")
            rows = yaml.safe_load(receipt.read_text(encoding="utf-8"))["combinations"]
            if not claim.is_file() or not rows:
                continue
            entry = _entry(receipt, frame=frame, audition=_name_of(claim), rows=rows)
            if entry["devices"] >= min_devices:
                entries.append(entry)
    return entries


def subjects_file(runs: list[Path], *, min_devices: int = 0) -> dict:
    """The one file's content for *runs*: each subject once (a later run replacing an earlier one), ordered by its
    fixed digits and then its stem, each given an id whose sequence is unique in the file."""
    by_stem = {entry["stem"]: entry for run in runs for entry in collect_run(run, min_devices=min_devices)}
    ordered = sorted(by_stem.values(), key=lambda entry: (entry["id"], entry["stem"]))
    taken: dict[str, int] = {}
    for entry in ordered:
        taken[entry["id"]] = taken.get(entry["id"], 0) + 1
        entry["id"] = f"{entry['id']}{base36(taken[entry['id']])}"
    return {"version": SUBJECTS_VERSION, "sources": [str(run) for run in runs], "subject_count": len(ordered),
            "subjects": ordered}


__all__ = ["SUBJECTS_VERSION", "collect_run", "digit", "subjects_file"]
