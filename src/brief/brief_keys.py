"""The legal top-level keys of a genre YAML and of a brief (#0380, operator ruling 2026-09-15).

A genre-file or brief key that no code reads is REFUSED at load, naming the file, the key and the
legal set (L021): a misspelt knob or a retired one can no longer ride through silently. One allowlist
per file kind, owned by the code that reads it -- each set below names its reader, and
`tests/brief_keys_test.py` proves the union against the readers' own source in both directions (a
key read but not legal; a key legal but read by nothing).

Two views of the one allowlist. A GENRE FILE may carry only the keys read off the merged genre+brief
dict. A BRIEF overlays onto that dict, so it may carry those too, plus the keys read off the brief
dict alone -- the per-run choices (seed, home_key, affect, ...) that a genre file would set unread.

The dedicated refusals run first and keep their own message: `borrow_mine` in a genre file
(brief_mined_gate), the retired knobs (brief_resolver_genre._RETIRED_KNOBS) and the retired
`composition_model:` field.
"""

# brief_resolver_genre (_validate_core, _resolve_form_knobs, resolve_genre) and vector_resolver (the
# preset file's own occasion/form/idiom).
_READ_BY_GENRE_RESOLVER: frozenset[str] = frozenset({
    "form", "occasion", "idiom", "metre", "voice_count", "harmonic_rhythm", "scope",
    "lead_strategy", "figure_family",
})
# brief_resolver.resolve and its helpers (_resolve_flow_knobs, _resolve_duetto_schedule,
# _resolve_engrave, _resolve_canon_lock, _resolve_ground_degrees, _resolve_invertible). `bass_idiom`
# is validated but inert -- no FigurationSpec producer passes it on; whether to wire or retire it is
# #0375's open ruling, so it stays legal until then.
_READ_BY_RESOLVER: frozenset[str] = frozenset({
    "subject_modulates", "continuous_flow", "final_family", "bass_idiom", "bass_drone",
    "confirm_key_seams", "subject_rhythm_source", "duetto", "opening_octave", "default_affect",
    "tempo_term", "intricacy", "schedule_type", "realizer", "register_slice", "body_max_root_run",
    "cell_source", "cell_kind", "schedule_r", "schedule_lambda", "schedule_mold", "base_subdivision",
    "surface", "title", "engrave_metre", "engrave_solo", "canon", "ground", "invertible",
})
# The split resolvers: brief_resolver_journey, _instrument, _tempo, _metre, _canon.
_READ_BY_SUB_RESOLVERS: frozenset[str] = frozenset({
    "exordium", "scope", "answer_interval", "instrumentation", "consort", "humanisation_intensity",
    "tempo", "base_subdivision", "metre", "metre_exclude", "schedule_type", "canon", "ground",
})
# The Forms: ImitativeModel.resolve_knobs / emit_warnings (inherited by CanonModel and
# CanonEngineModel), PeriodicModel.resolve_knobs, CanonEngineModel.journey_labels (which reads
# `development_journey_<mode>` by concatenation). `codetta` is validated but inert -- nothing has read
# it since 128812bf; #0375's open ruling decides wire or retire, so it stays legal until then.
_READ_BY_FORMS: frozenset[str] = frozenset({
    "subject_length_bars", "inversion_distances", "stretto", "opening_degree", "codetta",
    "archetype_bias", "canon", "development_journey_major", "development_journey_minor",
})
# Present in every shipped genre file and read by NOTHING: the publisher and the file names use the
# preset stem (`brief.genre`), never `name:`. Kept legal only so the refusal lands without breaking
# a shipped file; retire it or wire it is the operator's decision (#0380).
UNREAD_KEYS: frozenset[str] = frozenset({"name"})

# `archetype_bias_refinement` (#0375's third inert knob) is an AFFECT-file key
# (data/rhetoric/affects), not a genre or brief key, so it has no place in this allowlist.
GENRE_FILE_KEYS: frozenset[str] = (
    _READ_BY_GENRE_RESOLVER | _READ_BY_RESOLVER | _READ_BY_SUB_RESOLVERS | _READ_BY_FORMS
    | UNREAD_KEYS
)

# Read off the brief dict alone, never off the merged genre: vector_resolver (genre, seed),
# brief_resolver_journey (home_key, key_journey, archetype, seed), brief_resolver (affect,
# borrow_mine, subject_stem) and the driver (driver_scoring.resolve_tension_curve: tension_curve).
BRIEF_ONLY_KEYS: frozenset[str] = frozenset({
    "genre", "seed", "home_key", "key_journey", "archetype", "affect", "borrow_mine",
    "subject_stem", "tension_curve",
})
BRIEF_KEYS: frozenset[str] = GENRE_FILE_KEYS | BRIEF_ONLY_KEYS


def assert_known_keys(*, genre_file: dict, genre_path_name: str, brief: dict) -> None:
    """Refuse a genre-file key or a brief key that no reader reads (#0380), naming the file, the
    key(s) and the legal set. A per-run key in a genre file is refused too: nothing reads it there."""
    in_file: list[str] = sorted(str(k) for k in set(genre_file) - GENRE_FILE_KEYS)
    assert not in_file, (
        f"{genre_path_name} sets key(s) {in_file} that no reader reads -- a misspelling, or a knob "
        f"nothing is wired to. The legal genre-file keys are {sorted(GENRE_FILE_KEYS)}; the per-run "
        f"keys {sorted(BRIEF_ONLY_KEYS)} belong in a brief or on the command line. Fix the genre file."
    )
    in_brief: list[str] = sorted(str(k) for k in set(brief) - BRIEF_KEYS)
    assert not in_brief, (
        f"the brief for {genre_path_name} (a brief YAML or the compose flags) sets key(s) {in_brief} "
        f"that no reader reads -- a misspelling, or a knob nothing is wired to. The legal brief keys "
        f"are {sorted(BRIEF_KEYS)}. Fix the brief."
    )
