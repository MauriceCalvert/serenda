"""The piece's VOICE COUNT (stage KB3.4; nvoice_parts.md S2.5, the voice-count ruling 2026-09-28): a genre FIXES one
count (`voice_count`, the count is its identity) or DECLARES the counts it admits (`voice_counts`), N then read off
the chosen CONSORT's part count -- never drawn, no `--voices`. Split from `brief.brief_resolver_genre` (M008).
"""
from brief.brief_formation_keys import FORMATION_KEYS

_VOICE_COUNT_MAX: int = 4      # 1-4 voices (brief_resolver_genre._validate_core)


def assert_voice_count_keys(*, genre_file: dict, brief: dict, genre_path_name: str) -> None:
    """The FILE states exactly one of the two keys; a brief never sets the list and never overrides a fixed count; a
    declared list writes every per-formation key as a map, so no ruling (R10's 4/4) is silently shared across counts."""
    assert ("voice_count" in genre_file) != ("voice_counts" in genre_file) and "voice_counts" not in brief, (
        f"{genre_path_name}: a genre file states exactly one of `voice_count` (the count is its identity) or "
        f"`voice_counts` (the counts it admits, N read off the consort); a brief never sets `voice_counts`")
    assert "voice_counts" in genre_file or brief.get("voice_count", genre_file["voice_count"]) == genre_file[
        "voice_count"], (
        f"{genre_path_name} fixes voice_count {genre_file.get('voice_count')}; the brief states "
        f"{brief.get('voice_count')!r} -- a fixed count is the genre's identity, never a brief's")
    assert "voice_counts" not in genre_file or all(
        isinstance(genre_file[k], dict) for k in FORMATION_KEYS if k in genre_file), (
        f"{genre_path_name} declares voice_counts, so each of {list(FORMATION_KEYS)} it writes is a map keyed by "
        f"formation (brief.brief_formation_keys) -- a plain value would share one formation's ruling with another")


def voice_count_of(*, merged: dict) -> object:
    """The piece's voice count: the genre's fixed one, or -- where the genre declares `voice_counts` -- the CONSORT's
    part count (nvoice_parts.md S2.5: N from the consort, never drawn, no `--voices`), which must be one the genre
    admits. A `voice_count` a brief carries (every written `.brief` records one) is CHECKED against it, never obeyed."""
    counts: object = merged.get("voice_counts")
    if counts is None:
        return merged.get("voice_count")
    assert isinstance(counts, list) and counts and counts == sorted(set(counts)) and all(
        type(n) is int and 1 <= n <= _VOICE_COUNT_MAX for n in counts), (
        f"voice_counts must be a distinct ascending list of counts 1..{_VOICE_COUNT_MAX}, got {counts!r}")
    consort: object = merged.get("consort")
    assert isinstance(consort, str) and consort, (
        f"a genre declaring voice_counts {counts} reads N off its CONSORT, but none is named (consort: {consort!r}); "
        f"name one in the genre file or the brief")
    from mix.consort_loader import consort_voice_count  # function-level, as brief_resolver_instrument reads mix
    stated: object = merged.get("voice_count")
    assert stated is None or type(stated) is int, "voice_count must be a whole number."
    n: int = consort_voice_count(consort, voice_count=stated, layout=merged.get("consort_layout"))
    assert n in counts and stated in (None, n), (
        f"consort {consort!r} seats {n} parts; the genre admits {counts} and the brief states voice_count {stated!r} "
        f"-- N is the consort's: choose a consort of an admitted count, and drop or correct the brief's voice_count")
    return n


def thematic_voices_of(*, merged: dict, voice_count: int) -> int:
    """The piece's THEMATIC count: how many parts carry the subject -- its formation's `eligible` parts, the lead
    cycle the imitative Form plans (docs/Tier3_Design/trio_continuo.md S3). The PART count (`voice_count`) is every
    part the scoring, the cadences, the checker and the render carry; the two differed only where a formation named
    accompanying parts (trio_continuo: two leads over a support and a walking bass, deleted 2026-10-07), so on every
    shipped formation they are equal. Read off the consort's binding
    (which refuses a genre voice_count other than its part count), or the default binding with no consort."""
    consort: object = merged.get("consort")
    # function-level, as brief_resolver_instrument reads mix
    from common.formation_binding import load_default_binding
    from mix.consort_loader import load_consort_binding
    binding = (load_default_binding(voice_count=voice_count) if consort is None
               else load_consort_binding(str(consort), voice_count=voice_count, layout=merged.get("consort_layout")))
    thematic: int = len(binding.formation.eligible)
    assert 1 <= thematic <= voice_count, (
        f"formation {binding.formation.name!r} names {thematic} eligible parts of {voice_count}; the thematic parts "
        f"are a non-empty subset of the parts -- fix the formation's `eligible`")
    return thematic


def project_voice_count_settings(*, merged: dict, brief: dict, voice_count: int) -> dict:
    """Apply a genre's count-specific options before resolving the form."""
    settings = merged.get("voice_count_settings")
    assert "voice_count_settings" not in brief, "Only a genre may declare voice_count_settings."
    if settings is None:
        return merged
    counts = merged.get("voice_counts")
    assert isinstance(settings, dict) and isinstance(counts, list) and set(settings) == set(counts), (
        "voice_count_settings must have exactly one mapping for each admitted voice count.")
    allowed = {"exordium", "inversion_distances", "register_slice",
               "subject_length_source", "episode_sequences", "episode_idiom", "duetto"}
    for options in settings.values():
        assert isinstance(options, dict) and options.keys() <= allowed, (
            f"voice_count_settings may set only {sorted(allowed)}.")
    return {**merged, **settings[voice_count], **brief}
