"""A brief's GIVEN TUNE (docs/Tier3_Design/partite_genre.md S13): the name of its source `.mid`, read off the brief
dict alone. The cantus variation Form reads it (subject_import_tune.read_tune, which takes the tune's key from the
`.mid`'s own key signature).
"""


def resolve_tune(brief: dict) -> str | None:
    """The tune's source name, never beside a `subject_stem` pin (one tune, one source). The name and its file are
    checked where it is read (subject_import_tune.tune_path)."""
    name: object = brief.get("tune")
    if name is None:
        return None
    assert not brief.get("subject_stem"), (
        f"the brief names both `tune: {name}` and `subject_stem: {brief.get('subject_stem')}`; a tune comes from "
        f"one source -- drop one")
    return str(name)
