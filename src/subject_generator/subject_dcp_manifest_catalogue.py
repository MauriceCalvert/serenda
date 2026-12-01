"""Convert a committed per-frame manifest into entries of the flat subject catalogue (one-shot, operator 2026-12-01).

The three-voice frames were promoted as manifests (`subject_prizes.yaml`) and never collected into the flat catalogue,
because their sweep's run folder, the catalogue's only source, is gone. A manifest row is a combination of one subject
line, so rows sharing the stem `candidate_<key>_d<opening>_<line hash>` are one catalogue entry, and its certified
`devices` are what the sweep's own audition choice would have named: the first combination of the ranked order that
builds a clean audition. A subject with no clean audition is still a subject: it keeps `devices: 0` and its best-ranked
combination, never dropped."""
from collections.abc import Callable

from subject_generator.subject_dcp_audition_choice import ordered_auditions
from subject_generator.subject_dcp_audition_name import row_prefix
from subject_generator.subject_dcp_clean_audition import prepare_clean_audition
from subject_generator.subject_dcp_collect import entry_id, frame_key, lift_line, strip_line
from subject_generator.subject_dcp_watch_render import eligible_rows

_STEM_PARTS: int = 5                           # candidate, key, d<opening>, line hash, combination hash
_LINE_PARTS: int = 4                           # the parts that name the line
_MODES: dict[str, str] = {"major": "C", "minor": "A"}
_SEQUENCE: str = "1"                           # the audition name's sequence digit: a name, there is no file
Certify = Callable[[list[dict], dict], tuple[list[dict], int]]


def certify_subject(rows: list[dict], frame: dict) -> tuple[list[dict], int]:
    """The subject's combinations best first, the audited one leading, and the clean devices it certifies (0 when no
    combination builds a clean audition)."""
    ranked = ordered_auditions(rows, frame=frame, device=None)
    assert ranked, "a subject has at least one combination"
    for row in ordered_auditions(eligible_rows(rows), frame=frame, device=None):
        sample = prepare_clean_audition(row, frame=frame, device=None)
        if sample is not None:
            return [row, *(other for other in ranked if other is not row)], len(sample.devices)
    return ranked, 0


def manifest_rows(manifest: dict) -> list[dict]:
    """Every committed row of a manifest, once: its `subjects` span, then the `prizes` it does not list."""
    rows = {}
    for row in (manifest.get("subjects") or []) + (manifest.get("prizes") or []):
        assert isinstance(row.get("stem"), str) and len(row["stem"].split("_")) == _STEM_PARTS, (
            f"row {row.get('stem')!r} is not named `candidate_<key>_d<opening>_<line>_<combination>`: re-promote the frame")
        rows.setdefault(row["stem"], row)
    return list(rows.values())


def by_subject(rows: list[dict]) -> dict[str, list[dict]]:
    """The rows grouped by the line they combine, in first-seen order."""
    groups: dict[str, list[dict]] = {}
    for row in rows:
        groups.setdefault("_".join(row["stem"].split("_")[:_LINE_PARTS]), []).append(row)
    return groups


def convert_subject(subject_stem: str, rows: list[dict], frame: dict, certify: Certify = certify_subject) -> dict:
    """The catalogue entry of one subject line in one frame."""
    _, key, opening, _line = subject_stem.split("_")
    line = lift_line(rows[0])
    assert all(lift_line(row) == line for row in rows), f"{subject_stem}: its combinations disagree on the subject"
    modes = {row["home_mode"] for row in rows}
    assert len(modes) == 1 and modes <= set(_MODES) and key.endswith("m") == (modes == {"minor"}), (
        f"{subject_stem}: modes {sorted(modes)} do not fit the key {key!r}")
    ordered, devices = certify(rows, frame)
    record = {"frame": {"metre": list(frame["metre"]), "bars": frame["bars"], "harmonic_rhythm": frame["harmonic_rhythm"],
                        "voice_count": frame["voice_count"]},
              "audition": row_prefix(ordered[0], devices=devices) + _SEQUENCE + ".mid", "devices": devices,
              "combinations": [strip_line(row) for row in ordered]}
    return {"id": entry_id(_MODES[next(iter(modes))], subject_stem), "stem": subject_stem, "key": key,
            "opening_degree": int(opening.removeprefix("d")), "line": line, "frames": [record]}


def merge_entries(catalogue: dict, converted: list[dict], *, sources: list[str]) -> dict:
    """The catalogue with *converted* added: a line already in it gains the frame records it lacks, a record for a frame
    it already has is replaced, and a new line is appended. Entries stay ordered by id."""
    entries = {entry["stem"]: entry for entry in catalogue["subjects"]}
    for new in converted:
        old = entries.setdefault(new["stem"], new)
        assert old["id"] == new["id"] and old["line"] == new["line"], (
            f"{new['stem']}: the catalogue's entry disagrees with the manifest on the id or the line")
        records = {frame_key(record): record for record in old["frames"]}
        records.update({frame_key(record): record for record in new["frames"]})
        old["frames"] = [records[key] for key in sorted(records)]
    ordered = sorted(entries.values(), key=lambda entry: entry["id"])
    assert len({entry["id"] for entry in ordered}) == len(ordered), "two subjects share an id: widen the id digits"
    return {**catalogue, "sources": [*catalogue["sources"], *(s for s in sources if s not in catalogue["sources"])],
            "subject_count": len(ordered), "frame_count": sum(len(entry["frames"]) for entry in ordered),
            "subjects": ordered}
