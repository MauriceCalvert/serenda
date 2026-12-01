"""Find an explicitly named library subject inside the Brief's frame family."""

from composer_subject_library import entries, flat_entries, library_frames, manifest
from composer_subject_reference import subject_name


def lookup_subject(name: object, *, frame: str) -> dict[str, str]:
    """Find a case-insensitive exact name, keeping metre, rhythm and scoring fixed."""
    assert isinstance(name, str) and name.strip(), "Paste a subject name from the library."
    wanted = name.strip().casefold()
    metre, _, signature = frame.split("_", 2)
    matches = [row for row in flat_entries() if row["stem"].casefold() == wanted
               and row["frame"].split("_", 2)[::2] == [metre, signature]] or [
        {"frame": candidate, "stem": stem}
        for candidate in library_frames()
        if candidate.split("_", 2)[::2] == [metre, signature]
        for stem in entries(manifest(candidate))
        if wanted in (stem.casefold(), subject_name(candidate, stem).casefold())
    ]
    exact_frame = [choice for choice in matches if choice["frame"] == frame]
    choices = exact_frame or matches
    assert choices, f"No subject named {name.strip()!r} fits this Brief's frame family."
    assert len(choices) == 1, f"More than one subject is named {name.strip()!r}. Select it in the Subject tab."
    # The choice is the frame and the name, as a selection in the Subject tab gives it: not the library row's filter columns.
    return {"frame": choices[0]["frame"], "stem": choices[0]["stem"]}
