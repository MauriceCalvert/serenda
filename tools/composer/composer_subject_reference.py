"""Format committed frame subjects for Composer's Subject tab."""
from common.constants import WEAVE_LINE_COUNT
from common.domain_brief import ResolvedBrief
from composer_subject_import import subject_frame
from composer_subject_library import entries, flat_entries, library_frames, manifest
from subject_generator.subject_contour import contour, opening, span


def _catalogue_row(frame: str, row: dict, devices: int | str) -> dict:
    levels = row["subject_pitch_levels"]
    values = ["Min" if row["home_mode"] == "minor" else "Maj",
              len(levels), len(row.get("cs_degrees") or ()), len(row.get("cs2_degrees") or ()),
              len(row.get("stretto_offsets") or ()) + len(row.get("inversion_stretto_offsets") or ()),
              len(row.get("invertible_at") or ()), devices]
    return {"stem": row["stem"], "frame": frame, "metres": [frame.split("_", 1)[0].replace("-", "/")],
            "values": values, "contour": contour(levels), "opening": opening(levels), "span": span(levels)}


def frame_library_rows(frame: str) -> tuple[dict, ...]:
    family = frame.split("_", 2)[::2]
    flat = {(row["frame"], row["stem"]): row for row in flat_entries()}
    for name in library_frames():
        if name.split("_", 2)[::2] == family:
            for stem, (_, row) in entries(manifest(name)).items():
                flat.setdefault((name, stem), _catalogue_row(name, row, "-"))
    return tuple(flat.values())


_THREE_LINE_FORMS: frozenset[str] = frozenset({"manual_pedal", "imitative"})


def lists_frame_rows(point: ResolvedBrief) -> bool:
    """Whether the Subject tab lists this brief's own frame: a Toccata always, and any imitative brief whose
    subject frame carries three lines. The flat catalogue holds 2-voice lines only, so without this a
    3-voice brief would see no subject with a CS2."""
    if point.composition_model == "manual_pedal":
        return True
    return point.composition_model in _THREE_LINE_FORMS and min(point.thematic_voices, WEAVE_LINE_COUNT) >= WEAVE_LINE_COUNT


def catalogue_rows(point: ResolvedBrief | None) -> tuple[dict, ...] | list[dict]:
    if point is None or not lists_frame_rows(point):
        return flat_entries()
    rows = frame_library_rows(subject_frame(point))
    if point.composition_model == "manual_pedal":
        return rows
    # An imitative three-line brief pins a three-line frame; its 2-voice rows could only be refused at pin time.
    return tuple(row for row in rows if row["frame"].split("_")[-1] == f"{WEAVE_LINE_COUNT}v")
