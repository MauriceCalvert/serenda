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
(brief_mined_gate), the retired knobs (brief_resolver_genre._RETIRED_KNOBS), the retired
`composition_model:` field, and `lead_strategy` in a genre file (a brief key since the parts core's
K10; the file states the `lead:` block, brief_resolver_genre._load_and_overlay).
"""

# brief_resolver_genre (_validate_core, _resolve_form_knobs, resolve_genre), vector_resolver (the
# preset file's own occasion/form/idiom) and brief_resolver_lead (the optional `lead:` block, the
# imitative lead policy's home, nvoice_parts.md S10.6 item 119).
_READ_BY_GENRE_RESOLVER: frozenset[str] = frozenset({
    "form", "occasion", "idiom", "metre", "voice_count", "voice_counts", "voice_count_settings", "harmonic_rhythm", "scope",
    "lead", "figure_family",
})
# brief_resolver.resolve and its helpers (_resolve_flow_knobs, _resolve_duetto_schedule,
# _resolve_engrave, _resolve_canon_lock, _resolve_ground_degrees, _resolve_invertible,
# _resolve_contract) and brief_resolver_texture (`texture`).
_READ_BY_RESOLVER: frozenset[str] = frozenset({
    "subject_modulates", "continuous_flow", "metric_feint", "ornamentation", "fixed_home_key", "final_family", "bass_drone",
    "confirm_key_seams", "carry_interior_cadence", "subject_rhythm_source", "duetto",
    "opening_octave", "default_affect",
    "tempo_term", "intricacy", "schedule_type", "realizer", "register_slice", "body_max_root_run",
    "cell_source", "cell_kind", "schedule_r", "schedule_lambda", "schedule_mold", "base_subdivision",
    "surface", "title", "engrave_metre", "engrave_solo", "canon", "ground", "invertible",
    "draw_chord_quality", "episode_sequences", "episode_idiom", "restatement_variation", "opening_cell",
    "development_keys", "avoid_subjects", "closing_episode_bars",
    "contract", "subject_length_source", "plan_models", "device_grammar", "cadence_vocabulary",
    "texture", "line_engine", "walk_grammar", "body_bars_range",
})
# The split resolvers: brief_resolver_journey, _instrument, _tempo, _metre, _canon.
_READ_BY_SUB_RESOLVERS: frozenset[str] = frozenset({
    "exordium", "scope", "answer_interval", "consort", "consort_layout", "humanisation_intensity",
    "tempo", "base_subdivision", "metre", "metre_exclude", "schedule_type", "canon", "ground",
})
# The Forms: ImitativeModel.resolve_knobs / emit_warnings (inherited by CanonModel and
# CanonEngineModel), PeriodicModel.resolve_knobs, CanonEngineModel.journey_labels (which reads
# `development_journey_<mode>` by concatenation). `codetta` left this set 2026-09-15 (#0375): read by
# nothing since 128812bf, it is a retired knob now (brief_resolver_genre._RETIRED_KNOBS).
_READ_BY_FORMS: frozenset[str] = frozenset({
    "subject_length_bars", "inversion_distances", "stretto", "opening_degree",
    "archetype_bias", "canon", "development_journey_major", "development_journey_minor",
})

# `archetype_bias_refinement` was an AFFECT-file key (data/rhetoric/affects), never a genre or brief
# key; it had no reader and was removed from the affect files 2026-09-15 (#0375).
GENRE_FILE_KEYS: frozenset[str] = (
    _READ_BY_GENRE_RESOLVER | _READ_BY_RESOLVER | _READ_BY_SUB_RESOLVERS | _READ_BY_FORMS
)

# Read off the brief dict alone, never off the merged genre: vector_resolver (genre, seed),
# brief_resolver_journey (home_key, key_journey, archetype, seed), brief_resolver (affect,
# borrow_mine, subject_stem), brief_resolver_tune (tune: a given tune's source),
# brief_resolver_lead (lead_strategy: a brief commands the lead strategy,
# overriding the genre's `lead:` block; every written `.brief` records it) and the driver
# (driver_scoring.resolve_tension_curve: tension_curve).
BRIEF_ONLY_KEYS: frozenset[str] = frozenset({
    "genre", "variant", "seed", "home_key", "key_journey", "archetype", "affect", "borrow_mine",
    "subject_stem", "subject_library", "subject_prizes_only", "tension_curve", "lead_strategy",
    "tune", "playback_tempo_bpm", "duration_seconds",
})
# RECORDED, not commanded (#0506). `brief_dump` writes every ResolvedBrief field into the `.brief`,
# because that file is also the piece's provenance record (D003/#0377: a refused compose still names
# the subject it drew). These are the fields the SEED derived rather than the ones a brief states, so
# they were legal in no allowlist and every `.brief` this system wrote was refused as input on
# eighteen keys at once.
#
# They are legal here and NOT authoritative: `brief_recorded.assert_recorded_agree` refuses a brief
# whose recorded value disagrees with what the resolution derived, so a `.brief` can be re-composed,
# can never contradict its own seed, and says so loudly when the engine has drifted under it. Read by
# that verifier by ITERATION over this set, which the reader scan cannot see as a literal -- the same
# exemption `READ_BY_CONCATENATION` carries.
#
# `drawn_subject` is the dumper's own provenance key rather than a ResolvedBrief field (the resolver
# cannot know which row an unpinned seed will draw), so it is legal and unverified at resolve time.
#
# `contour`, `notes_per_bar`, `sequenceability_weight` and `interval_vocabulary` LEFT this set
# with the fields themselves (#0440, operator ruling 2026-09-21). The cost was ruled and
# accepted deliberately: a `.brief` written before that commit carries the four, so it is now
# refused as INPUT by the message above. Re-compose from the seed, or delete the four keys.
RECORDED_KEYS: frozenset[str] = frozenset({
    "answer_key_path", "canon_spec", "deploy_exchange", "deploy_mirror_stretto",
    "draw_offset", "drawn_subject", "ground_degrees", "implied_polyphony",
    "mode", "pseudo_third_voice", "rhythmic_archetype", "schedule_bars",
    "subject_key_path", "tempo_bpm", "thematic_voices",
})

BRIEF_KEYS: frozenset[str] = GENRE_FILE_KEYS | BRIEF_ONLY_KEYS | RECORDED_KEYS


def assert_known_keys(*, genre_file: dict, genre_path_name: str, brief: dict) -> None:
    """Refuse a genre-file key or a brief key that no reader reads (#0380), naming the file, the
    key(s) and the legal set. A per-run key in a genre file is refused too: nothing reads it there."""
    # The catalogue can hide a preset without changing how its brief resolves.
    in_file: list[str] = sorted(str(k) for k in set(genre_file) - GENRE_FILE_KEYS - {"disabled"})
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
