"""Format committed frame subjects for Composer's Subject tab."""
from dataclasses import replace
from functools import lru_cache
from random import Random

from common.domain_brief import ResolvedBrief
from composer_subject_import import subject_frame
from composer_subject_library import entries, flat_entries, library_frames, manifest
from composition_model.thematic_itinerary_plan import plan_lines
from driver_resolve import _resolve_scoring
from composition_model.thematic_itinerary_rules import rules
from composition_model.thematic_itinerary_subject_scan import scan
from subject_generator.subject_contour import contour, opening, span
from subject_generator.subject_dcp_frame import frame_dirname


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


def reference_model(brief: ResolvedBrief) -> str | None:
    if brief.composition_model == "thematic_itinerary" and rules(brief.plan_models).exhibition:
        return brief.plan_models
    return None


@lru_cache(maxsize=4)
def reference_rows(model: str) -> tuple[dict, ...]:
    policy = rules(model).exhibition
    assert policy, "This itinerary has no reference subject library."
    metre, exchanges = tuple(policy["reference_metre"]), tuple(policy["exchanges"])
    frame = frame_dirname(metre=metre, bars=1, harmonic_rhythm="bar", voice_count=3)
    rows = entries(manifest(frame))
    result = []
    for item in scan(metre, exchanges):
        if item.score[0] != len(exchanges) + 2:
            continue
        stem = item.pair.source_stem
        result.append(_catalogue_row(frame, rows[stem][1], item.score[1]))
    return tuple(result)


def reference_choice(model: str, choice: object, name: object = None) -> dict:
    for row in reference_rows(model):
        entry = {"frame": row["frame"], "stem": row["stem"]}
        if entry == choice or (isinstance(name, str) and row["stem"].casefold() == name.strip().casefold()):
            return entry
    raise AssertionError("Choose a certified three-line subject from this itinerary's Subject tab.")


def checked_reference_choice(point: ResolvedBrief, model: str, choice: object, name: object = None) -> dict:
    selected = reference_choice(model, choice, name)
    pinned = replace(point, subject_stem=selected["stem"])
    scoring, *_ = _resolve_scoring(brief=pinned, humanise_profile=None)
    try:  # lawcheck: L001 expose a refused plan as actionable feedback in the Subject tab
        plan_lines(pinned, scoring, Random(pinned.seed))
    except AssertionError as error:
        raise ValueError(
            f"{selected['stem']} cannot fit the counterpoint and walking bass in this brief. "
            "Choose another subject or clear the pin to let Capriccio choose automatically."
        ) from error
    return selected


def catalogue_rows(point: ResolvedBrief | None) -> tuple[dict, ...] | list[dict]:
    if point is not None:
        if model := reference_model(point):
            return reference_rows(model)
        if point.composition_model == "manual_pedal":
            return frame_library_rows(subject_frame(point))
    return flat_entries()
