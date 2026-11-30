"""Expose the thematic itinerary reference library in Composer."""
from functools import lru_cache

from common.domain_brief import ResolvedBrief
from composer_subject_library import entries, manifest
from composition_model.thematic_itinerary_rules import rules
from composition_model.thematic_itinerary_subject_scan import scan
from subject_generator.subject_contour import contour, opening, span
from subject_generator.subject_dcp_frame import frame_dirname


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
        row = rows[stem][1]
        levels = row["subject_pitch_levels"]
        values = ["Maj", len(levels), len(row["cs_degrees"]), len(row["cs2_degrees"]),
                  len(row["stretto_offsets"]) + len(row["inversion_stretto_offsets"]),
                  len(row["invertible_at"]), item.score[1]]
        result.append({"stem": stem, "frame": frame, "metres": ["/".join(map(str, metre))],
                       "values": values, "contour": contour(levels), "opening": opening(levels), "span": span(levels)})
    return tuple(result)


def reference_choice(model: str, choice: object, name: object = None) -> dict:
    for row in reference_rows(model):
        entry = {"frame": row["frame"], "stem": row["stem"]}
        if entry == choice or (isinstance(name, str) and row["stem"].casefold() == name.strip().casefold()):
            return entry
    raise AssertionError("Choose a certified three-line subject from this itinerary's Subject tab.")
