"""Load genre and affect files, overlay brief, and return a ResolvedBrief."""

import logging
from pathlib import Path

from canon.canon_lock import lock_from_block
from common.domain import CanonLock, ResolvedBrief
from common.constants_two_voice_contract import (
    CONTRACT_SWAP_DIALOGUE,
    CONTRACTS_BUILT,
)
from common.constants import (
    CONTINUOUS_FLOW_IDIOMS,
    GROUND_DEGREES,
    INTRICACY_DEFAULT,
    INTRICACY_LEVELS,
    INTRICACY_ORDINARY,
    INTRICACY_SOLO,
    NO_STRETTO,
    PIECE_VALID_METRE_DENOMINATORS,
    SUBJECT_RHYTHM_DEFAULT,
    SUBJECT_RHYTHM_SOURCES,
)
from brief.brief_resolver_episode import resolve_episode_sequences, resolve_woven_idioms
from brief.brief_mined_gate import assert_mined_or_borrowed
from brief.brief_scoring_compatibility import assert_scoring_compatible
from brief.brief_recorded import assert_recorded_agree
from brief.brief_slice import slice_name
from brief.brief_resolver_texture import resolve_texture
from brief.brief_formation_keys import project_formation_keys
from brief.brief_resolver_genre import GenreResolution, resolve_genre, resolved_harmonic_rhythm
from brief.brief_resolver_canon import resolve_canon_spec
from cadence.final_coverage import final_coverage_seat
from driver_scoring import scoring_from_formation
from brief.brief_canon_keys import canon_home_keys
from brief.brief_resolver_instrument import resolve_instrument
from brief.brief_resolver_affect import resolve_affect
from brief.brief_resolver_journey import resolve_journey
from brief.brief_resolver_metre import resolve_metre
from brief.brief_resolver_subject_draw import resolve_subject_draw
from brief.brief_resolver_subject_length import is_long_subject, resolve_subject_length
from brief.brief_resolver_tempo import resolve_tempo
from brief.brief_resolver_tune import resolve_tune
from brief.vector_resolver import resolve_vectors
from planner.key_planner import is_major
from planner.tempo_terms import tempo_term_names
from surface.surface_recipe import surface_recipe_from_block

logger = logging.getLogger(__name__)


def _resolve_flow_knobs(merged: dict) -> tuple[bool, str, bool, bool, str]:
    """The cadence / dance flow knobs read off the merged genre (defensive: external
    data). Returns (continuous_flow, final_family, bass_drone, confirm_key_seams,
    carry_interior_cadence, subject_rhythm_source).

    - continuous_flow (D017): a continuous idiom flows to one final cadence -- default
      it on from an inline idiom too, unless the YAML pins it.
    - final_family (cadence_redesign.md sec 6.2): which region of the final family this
      genre closes from. Defaults "authentic"; validated in cadence_select.draw_final.
    - bass_drone: the periodic bass option (byte-neutral default). `bass_idiom` was retired
      2026-09-15 with the spun_thread renderer (brief_resolver_genre._RETIRED_KNOBS).
    - subject_rhythm_source (canon_breathing_solution.md Stage A1): WHICH mined rhythm
      table the product-A subject composer draws its duration window, breath and close
      arrival from. A genre key only -- no CLI flag: the source is a property of the
      TREATMENT (a canon's material must be able to hold and to rest), not a per-run
      choice. A bad value throws with the two legal sources named."""
    continuous_flow = bool(
        merged.get("continuous_flow", merged.get("idiom") in CONTINUOUS_FLOW_IDIOMS)
    )
    final_family = str(merged.get("final_family", "authentic"))
    bass_drone = bool(merged.get("bass_drone", False))
    confirm_key_seams = bool(merged.get("confirm_key_seams", False))
    carry_interior_cadence = bool(merged.get("carry_interior_cadence", False))
    subject_rhythm_source = str(merged.get("subject_rhythm_source", SUBJECT_RHYTHM_DEFAULT))
    assert subject_rhythm_source in SUBJECT_RHYTHM_SOURCES, (
        f"subject_rhythm_source must be one of {list(SUBJECT_RHYTHM_SOURCES)}, got "
        f"{subject_rhythm_source!r}; fix the genre file"
    )
    return (continuous_flow, final_family, bass_drone,
            confirm_key_seams, carry_interior_cadence, subject_rhythm_source)


def _resolve_contract(*, merged: dict) -> str:
    """The genre's `contract:` (common.constants_two_voice_contract), the two-voice texture a
    device-schedule piece holds for its whole length (prelude_break_plan.md B1). A preset names
    one; absent, the swap dialogue -- the `prelude`'s own, which names it explicitly."""
    contract: object = merged.get("contract", CONTRACT_SWAP_DIALOGUE)
    assert contract in CONTRACTS_BUILT, (
        f"contract must be one of {sorted(CONTRACTS_BUILT)} (the built two-voice "
        f"contracts; the interlocked bass engine's line, prelude_break_plan.md step B1b, was retired "
        f"by ear 2026-09-16), got "
        f"{contract!r}; fix the genre file")
    return str(contract)


def _resolve_invertible(*, merged: dict, intricacy: str) -> bool:
    """The genre's `invertible:` flag (sg_engaging_subjects_solution.md 4.6): whether its countersubject
    is drawn from the invertible library frame or from the LINE frame, whose countersubjects were chosen
    for their line. Defensive: external data, so a non-boolean throws; and `false` admits only the rungs a
    line frame can answer -- `rich` and above query the tenth and twelfth, which it never selects for."""
    invertible: object = merged.get("invertible", True)
    assert isinstance(invertible, bool), (
        f"invertible must be true or false, got {invertible!r}; fix the genre file"
    )
    assert invertible or intricacy in (INTRICACY_SOLO, INTRICACY_ORDINARY), (
        f"invertible: false draws countersubjects chosen for their line, but intricacy {intricacy!r} "
        f"asks for double counterpoint at the tenth and twelfth; draw intricacy ordinary, or set "
        f"invertible: true"
    )
    return invertible


def _resolve_draw_chord_quality(merged: dict) -> bool:
    """The genre's `draw_chord_quality:` opt-in (#0384, planner_authority.md S11.7e): whether its harmonic grid
    DRAWS each diatonic slot's quality from the mined chord-quality table instead of taking the single triad the
    degree implies. Operator ruling 2026-09-15: extend the draw genre by genre, each as an ear A/B, the invention
    in a minor key first -- so it defaults false and no shipped genre sets it until its A/B is heard. Read by the
    imitative model (the prelude's device-schedule model draws unconditionally). Defensive: external data, so a
    non-boolean throws."""
    draw: object = merged.get("draw_chord_quality", False)
    assert isinstance(draw, bool), f"draw_chord_quality must be true or false, got {draw!r}; fix the genre file"
    return draw



# The certified double-counterpoint interval NUMBERS an exchange may be staged at (octave,
# tenth, twelfth) -- the values `invertible_at` carries. Module-private: only the device-schedule
# reader validates against it (certify.py's diatonic DCP_DISTANCES 7/9/11 map here).
_DEPLOY_EXCHANGE_INTERVALS: frozenset[int] = frozenset({8, 10, 12})
# The `duetto:` block's CLOSED key set (#0397): exactly the four knobs _resolve_duetto_schedule reads, its
# only reader. Any other key is refused, so a misspelt `deploy_exchang:` can no longer silently read as
# "no exchange".
_DUETTO_KEYS: frozenset[str] = frozenset({
    "deploy_exchange", "deploy_mirror_stretto", "pseudo_third_voice", "implied_polyphony",
})


def _resolve_duetto_schedule(*, merged: dict, source: str) -> tuple[tuple[int, ...], bool, bool, bool]:
    """The device-schedule knobs from the genre YAML's nested `duetto:` block
    (duetto_genre.md S1.2): (deploy_exchange, deploy_mirror_stretto, pseudo_third_voice,
    implied_polyphony). `duetto` is the block's SCHEMA key, read for EVERY genre, not a genre pick
    (M010) -- the duetto declares all four, and the INVENTION declares the first two since the
    operator's 2026-09-22 ruling (#0496 axis 1). An absent block -> byte-neutral defaults
    ((), False, False, False), so a genre without one is unaffected (additive proof S1.5).
    Defensive: the block is external data -- an undeclared key or a malformed knob throws with
    the fix named, never a truthy accident. `source` names the genre file (and its brief) for
    the message."""
    block: object = merged.get("duetto")
    if block is None:
        return (), False, False, False
    assert isinstance(block, dict), (
        f"genre `duetto:` block must be a mapping of device knobs, got "
        f"{type(block).__name__}; fix the genre file"
    )
    undeclared: list[str] = sorted(str(k) for k in set(block) - _DUETTO_KEYS)
    assert not undeclared, (
        f"{source}: the `duetto:` block sets undeclared key(s) {undeclared} -- a misspelling, or a "
        f"knob nothing reads. The keys it may carry: {sorted(_DUETTO_KEYS)}; fix the genre file"
    )
    raw_exchange: object = block.get("deploy_exchange", [])
    assert isinstance(raw_exchange, list) and all(
        isinstance(d, int) and d in _DEPLOY_EXCHANGE_INTERVALS for d in raw_exchange
    ), (
        f"duetto.deploy_exchange must be a list of certified interval numbers in "
        f"{sorted(_DEPLOY_EXCHANGE_INTERVALS)} (octave/tenth/twelfth), got {raw_exchange!r}"
    )
    deploy_mirror: object = block.get("deploy_mirror_stretto", False)
    assert isinstance(deploy_mirror, bool), (
        f"duetto.deploy_mirror_stretto must be a boolean (true/false), got {deploy_mirror!r}"
    )
    pseudo: object = block.get("pseudo_third_voice", False)
    assert isinstance(pseudo, bool), (
        f"duetto.pseudo_third_voice must be a boolean (true/false), got {pseudo!r}"
    )
    implied: object = block.get("implied_polyphony", False)
    assert isinstance(implied, bool), (
        f"duetto.implied_polyphony must be a boolean (true/false), got {implied!r}"
    )
    return tuple(raw_exchange), deploy_mirror, pseudo, implied


def _resolve_body_bars_range(raw: object) -> tuple[int, int] | None:
    """The genre's authored body range `body_bars_range: [lo, hi]` (formal_planner._genre_length_bounds), or None."""
    if raw is None:
        return None
    assert (isinstance(raw, list) and len(raw) == 2 and all(type(x) is int for x in raw)
            and 1 <= raw[0] <= raw[1]), (
        f"body_bars_range must be [lo, hi], two whole bar counts with 1 <= lo <= hi, got {raw!r}; fix the genre file")
    return raw[0], raw[1]


def resolve_genre_point(*, genres_dir: Path, brief: dict) -> tuple[dict, GenreResolution]:
    """The brief with its Occasion/Form/Idiom triple pinned, and the genre that triple loads.

    Pinned FIRST (genre_taxonomy.md S4): `genre` is a shorthand for a point, so expand it (or the
    explicit --occasion/--form/--idiom) into a resolved triple, and write the triple back onto the
    brief so the genre loader overlays the resolved Form (as `composition_model`) and Idiom onto
    the preset file. A copy -- the caller's dict is not mutated. Its own function so a genre is
    loaded ONE way, by `resolve` and by the roster-wide close-coverage check alike."""
    brief = dict(brief)
    vectors = resolve_vectors(brief=brief, genres_dir=genres_dir)
    brief["genre"], brief["variant"] = vectors.preset, vectors.variant
    brief["occasion"] = vectors.occasion
    brief["form"] = vectors.form
    if vectors.idiom is not None:
        brief["idiom"] = vectors.idiom
    return brief, resolve_genre(genres_dir=genres_dir, brief=brief)


def resolve(
    genres_dir: Path,
    affects_dir: Path,
    brief: dict,
) -> ResolvedBrief:
    """Load genre and affect files, overlay brief, and return a ResolvedBrief."""
    brief, genre = resolve_genre_point(genres_dir=genres_dir, brief=brief)
    merged = genre.merged
    # Where a nested block's refusal says the offending key came from (#0397): the merged dict is the
    # genre file with the brief overlaid, so either may have set it.
    genre_source: str = f"{brief['genre']}.yaml or its brief"
    instrument = resolve_instrument(merged=merged, voice_count=genre.voice_count)
    # The genre's PER-FORMATION keys (KB3.4; nvoice_parts.md S2.5): a keyboard prelude names its texture, register
    # slice and metre exclusions per formation, projected here on the consort's -- every later read is the projection.
    merged = project_formation_keys(merged=merged, formation=instrument.formation, source=genre_source)
    subject_modulates = bool(merged.get("subject_modulates", False))
    # The cadence / dance flow knobs (continuous_flow, final_family, bass_drone,
    # confirm_key_seams) and the subject composer's rhythm source -- read defensively off the
    # merged genre.
    (continuous_flow, final_family, bass_drone,
     confirm_key_seams, carry_interior_cadence,
     subject_rhythm_source) = _resolve_flow_knobs(merged)
    # The device schedule (duetto_genre.md S1.2): byte-neutral ((),False,False,False) for
    # every genre without a `duetto:` block.
    deploy_exchange, deploy_mirror_stretto, pseudo_third_voice, implied_polyphony = (
        _resolve_duetto_schedule(merged=merged, source=genre_source))
    # A LONG subject (longer than any its genre draws: an imported song phrase) exhibits no grail device
    # (operator 2026-10-05: "exchange is not mandatory if it lengthens the piece a lot"; "scarborough doesn't
    # need strettos, keep it short"). Its development is all-ground at the floor (#0495), where an exchange
    # panel costs a further statement-length key area and a stretto pile widens the far point's.
    long_subject: bool = is_long_subject(merged=merged)
    if long_subject:
        deploy_exchange, deploy_mirror_stretto = (), False
    opening_octave = int(merged.get("opening_octave", 4))

    # Step 2 -- Resolve affect.
    affect_name = brief.get("affect", merged["default_affect"])
    affect = resolve_affect(affects_dir=affects_dir, affect_name=affect_name)

    ground_degrees = _resolve_ground_degrees(merged)
    canon_lock = _resolve_canon_lock(merged=merged, ground_degrees=ground_degrees)
    journey = resolve_journey(
        merged=merged,
        brief=brief,
        model=genre.model,
        mode=affect.mode,
        key_set=canon_home_keys(lock=canon_lock, instrument=instrument, keys=affect.key_set, requested=brief.get("home_key")),
        knobs=genre.knobs,
        subject_modulates=subject_modulates,
    )

    # The composing METRE: the seed picks one of the genre's available mined metres (a prelude
    # is a different metre per seed, not always 4/4), or keeps the genre's declared metre where
    # its mine attests none (a minuet stays 3/4). Drawn HERE, before tempo, because #0065's bpm
    # derivation reads the metre; carried on ResolvedBrief.metre so the executor draws none (A005).
    # Only metres whose FINAL can be drawn are offered: the close is asked for with the same mode
    # derivation, surface policy and voice count `final_cadence_request` later uses.
    # A Form that follows a model piece composes in THAT piece's metre instead (`pinned_metre`,
    # cello_prelude.md S8.10); every other Form pins none and keeps the draw.
    base_subdivision: int = int(merged.get("base_subdivision", 16))
    model_metre: tuple[int, int] | None = genre.model.pinned_metre(
        merged=merged, seed=journey.seed, mode=journey.mode)
    # A Form that follows a model piece composes in THAT piece's metre, so a brief stating a
    # different one is not a pin this resolver can honour -- refused rather than dropped (#0478).
    assert model_metre is None or "metre" not in brief or tuple(brief["metre"]) == model_metre, (
        f"the brief states metre {list(brief['metre'])} and this Form composes in its model "
        f"piece's metre {model_metre[0]}/{model_metre[1]} (CompositionModel.pinned_metre): a "
        f"stated metre is pinned or refused, never silently dropped. Remove the key.")
    final_surface = genre.model.final_running_subdivision(
        rhythmic_archetype=affect.rhythmic_archetype, continuous_flow=continuous_flow,
        base_subdivision=base_subdivision)
    metre = model_metre or resolve_metre(
        merged=merged, brief=brief, seed=journey.seed,
        mode="major" if is_major(key=journey.home_key) else "minor",
        final_surface=final_surface, voice_count=genre.voice_count,
        authentic_frame=genre.model.final_frame_authentic(),
        seat=(None if instrument.binding is None or final_surface is None else
              final_coverage_seat(key=journey.home_key, scoring=scoring_from_formation(instrument.binding))),
    )

    engrave_metre, engrave_solo = _resolve_engrave(merged)

    # A genre (or a brief) may override the affect's tempo TERM without taking the rest of the
    # affect with it. The affect owns tempo INTENT by default and still does -- this is a
    # correction to that intent for one genre, not a bpm knob: #0065's derivation still supplies
    # the NUMBER from term + metre + density, so the same term lands differently in another
    # context and the flat-table failure that finding rejects stays rejected.
    #
    # Why it exists: `prelude_fortspinnung` carries Stolz, whose Allegro derives 130 in 4/4 at
    # this density, and the ear ruled that too fast at ~116 (operator, 2026-08-02). Retuning
    # Stolz itself would have moved canzona, toccata, rigaudon, fortspinnung and
    # fortspinnung_form, none of which were auditioned; redefining Allegretto would have been a
    # claim about the word rather than about this piece.
    tempo_term: str | None = merged.get("tempo_term") or affect.tempo_term
    assert tempo_term is None or tempo_term in tempo_term_names(), (
        f"genre/brief sets tempo_term {tempo_term!r}, which is not a tempo term; it must be one "
        f"of {sorted(tempo_term_names())}. The override names a TERM (the affect's own vocabulary), "
        f"never a bpm -- the number is derived from the term, the metre and the density."
    )
    tempo = resolve_tempo(
        merged=merged,
        metre=list(metre),
        tempo_term=tempo_term,
    )

    # The declared loan, from --borrow-mine only. `brief_resolver_genre._load_and_overlay`
    # refuses it in a genre FILE, which is where it must not appear (#0292 Q3).
    borrow_mine: str = str(brief.get("borrow_mine", "") or "")

    # The intricacy rung the DCP subject draw filters to (the --intricacy flag overrides
    # the genre YAML `intricacy:`; default `ordinary` = any legal subject). Defensive:
    # external data, so a bad value throws with the legal ladder named.
    intricacy: str = str(brief.get("intricacy") or merged.get("intricacy", INTRICACY_DEFAULT))
    assert intricacy in INTRICACY_LEVELS, (
        f"intricacy must be one of {list(INTRICACY_LEVELS)} (ascending), got {intricacy!r}; "
        f"fix the genre file or the --intricacy flag"
    )

    # The unmined-genre refusal (#0292), scoped to realizer == "vm": a genre that never
    # reaches the VM is not in its scope, and an unscoped check would refuse all four dances.
    # Tested against the OCCASION, not the preset name (vm_migration.md S5.6b D3): the mine's
    # stamp names the slice's occasion, and `brief["genre"]` is the preset FILENAME -- which
    # is why it is passed too, for the message that names the file to edit.
    assert_mined_or_borrowed(
        genre=str(brief["genre"]), occasion=genre.occasion,
        schedule_type=str(merged.get("schedule_type", "")),
        realizer=str(merged.get("realizer", "legacy")), borrow_mine=borrow_mine,
    )
    tune_name: str | None = resolve_tune(brief)

    resolved: ResolvedBrief = ResolvedBrief(
        genre=brief["genre"], variant=brief["variant"],
        occasion=genre.occasion,
        idiom=genre.idiom,
        ground_degrees=ground_degrees,
        canon=canon_lock,
        canon_spec=resolve_canon_spec(
            merged=merged, genres_dir=genres_dir, metre=metre,
            voice_count=genre.voice_count, instrument=instrument,
        ),
        composition_model=genre.composition_model,
        schedule_type=str(merged.get("schedule_type", "")),
        register_slice=str(merged.get("register_slice", "")),
        device_grammar=slice_name(merged=merged, key="device_grammar"),
        cadence_vocabulary=slice_name(merged=merged, key="cadence_vocabulary"),
        plan_models=str(merged.get("plan_models", "")),
        line_engine=str(merged.get("line_engine", "")),
        walk_grammar=slice_name(merged=merged, key="walk_grammar"),
        body_max_root_run=int(merged.get("body_max_root_run", 2)),
        body_bars_range=_resolve_body_bars_range(merged.get("body_bars_range")),
        cell_source=str(merged.get("cell_source", "mined")),
        cell_kind=str(merged.get("cell_kind", "figure")),
        schedule_r=(None if merged.get("schedule_r") is None else float(merged["schedule_r"])),
        schedule_lambda=float(merged.get("schedule_lambda", 1.0)),
        schedule_mold=(None if merged.get("schedule_mold") is None else int(merged["schedule_mold"])),
        realizer=str(merged.get("realizer", "legacy")),
        borrow_mine=borrow_mine,
        base_subdivision=base_subdivision,
        surface=surface_recipe_from_block(block=merged.get("surface"), source=genre_source),
        figure_family=genre.figure_family,
        affect=affect_name,
        mode=journey.mode,
        home_key=journey.home_key,
        subject_key_path=journey.subject_key_path,
        answer_key_path=journey.answer_key_path,
        archetype=journey.archetype,
        metre=metre,
        engrave_metre=engrave_metre,
        engrave_solo=engrave_solo,
        voice_count=genre.voice_count,
        thematic_voices=genre.thematic_voices,
        subject_length_bars=resolve_subject_length(
            merged=merged, brief=brief, seed=journey.seed, declared=genre.knobs.subject_length_bars),
        inversion_distances=list(genre.knobs.inversion_distances),
        stretto=NO_STRETTO if long_subject else genre.knobs.stretto,
        opening_degree=genre.knobs.opening_degree,
        harmonic_rhythm=resolved_harmonic_rhythm(declared=genre.harmonic_rhythm, metre=metre),
        scope=genre.scope,
        opening_octave=opening_octave,
        subject_modulates=subject_modulates,
        continuous_flow=continuous_flow,
        metric_feint=_metric_feint(merged),
        ornamentation=_ornamentation(merged),
        playback_tempo_bpm=_playback_tempo(brief),
        duration_seconds=_duration_seconds(brief),
        final_family=final_family,
        bass_drone=bass_drone,
        confirm_key_seams=confirm_key_seams,
        carry_interior_cadence=carry_interior_cadence,
        draw_chord_quality=_resolve_draw_chord_quality(merged),
        episode_sequences=resolve_episode_sequences(merged),
        woven_idioms=resolve_woven_idioms(merged),
        answer_interval=journey.answer_interval,
        exordium=journey.exordium_name,
        consort=instrument.consort,
        consort_layout=instrument.layout,
        title=brief.get("title", merged.get("title")),
        lead_strategy=genre.lead_strategy,
        seed=journey.seed,
        rhythmic_archetype=affect.rhythmic_archetype,
        humanisation_intensity=tempo.humanisation_intensity,
        tempo_bpm=tempo.tempo_bpm,
        tempo_term=tempo_term,
        # A pinned DCP subject (the `--subject <stem>` flag), passed straight
        # through to DcpSubjectSource. None (the default) for every normal brief.
        subject_stem=(str(brief["subject_stem"]) if brief.get("subject_stem") else None),
        **resolve_subject_draw(brief),
        # A given tune, read from its source (the cantus variation Form's; partite_genre.md S13).
        tune=tune_name,
        intricacy=intricacy,
        subject_rhythm_source=subject_rhythm_source,
        invertible=_resolve_invertible(merged=merged, intricacy=intricacy),
        contract=_resolve_contract(merged=merged),
        # The texture preset: required on a spun-path Form, refused elsewhere, and agreeing with the
        # brief's voice count and contract (brief_resolver_texture).
        texture=resolve_texture(merged=merged, composition_model=genre.composition_model,
                                voice_count=genre.voice_count, contract=_resolve_contract(merged=merged),
                                formation=instrument.formation),
        deploy_exchange=deploy_exchange,
        deploy_mirror_stretto=deploy_mirror_stretto,
        pseudo_third_voice=pseudo_third_voice,
        implied_polyphony=implied_polyphony,
    )
    assert_scoring_compatible(brief=resolved, binding=instrument.binding)
    # A `.brief` records the seed's own derivations beside its inputs (brief_dump), so a brief
    # that carries them is verified against this resolution rather than obeyed (#0506).
    assert_recorded_agree(brief=brief, resolved=resolved)
    return resolved


def _resolve_engrave(merged: dict) -> tuple[tuple[int, int] | None, bool]:
    """The two NOTATION-ONLY render flags (split from resolve, M008): `engrave_metre` re-bars the
    whole-note compose bar onto a finer engraved metre (a solo perpetuo reads 2/4, not the cut-time
    the seed drew), and `engrave_solo` puts every voice on ONE staff whose clef the part's own
    register chooses (a solo instrument, not a keyboard grand staff; output/staff_clef.py). Both
    default off, so a genre naming neither is byte-identical. Defensive: engrave_metre must be a
    two-int list whose bar evenly subdivides the compose bar (build_score_source asserts the integer
    ratio)."""
    raw = merged.get("engrave_metre")
    engrave_metre = None if raw is None else (int(raw[0]), int(raw[1]))
    assert engrave_metre is None or (
        isinstance(raw, list) and len(raw) == 2
        and engrave_metre[1] in PIECE_VALID_METRE_DENOMINATORS
    ), (
        f"engrave_metre {raw!r} must be a two-int list with denominator in "
        f"{sorted(PIECE_VALID_METRE_DENOMINATORS)}"
    )
    return engrave_metre, bool(merged.get("engrave_solo", False))


def _resolve_canon_lock(
    *, merged: dict, ground_degrees: tuple[int, ...],
) -> CanonLock | None:
    """The genre's dux/comes lock from its YAML `canon:` block, validated against
    the ground it must lock to (canon.canon_lock). None when the genre declares no
    block -- every non-canon genre, untouched."""
    block: object = merged.get("canon")
    if block is None:
        return None
    # Only a v1 block (exactly the two lock scalars) yields a CanonLock; a v2 block or a
    # preset is the general engine's, read into `canon_spec` instead (design section 11).
    # The v1 CanonLock path -- and the register step's `brief.canon` guard -- stay untouched.
    if not (isinstance(block, dict) and set(block) == {"distance_bars", "interval_semitones"}):
        return None
    return lock_from_block(block=block, ground_len=len(ground_degrees))


def _resolve_ground_degrees(merged: dict) -> tuple[int, ...]:
    """The variation ground degrees from the genre YAML `ground:` field (one root
    degree per bar), defaulting to the chaconne's harmonic ground so a genre that
    declares none is byte-identical. Defensive: a `ground` must be a non-empty list
    of ints in 1..7 (external data is faulty until proven otherwise)."""
    raw: object = merged.get("ground", GROUND_DEGREES)
    ground: tuple[int, ...] = tuple(raw)
    assert ground and all(isinstance(d, int) and 1 <= d <= 7 for d in ground), (
        f"genre `ground` must be a non-empty list of degrees in 1..7, got {raw!r}"
    )
    return ground


def _metric_feint(merged: dict) -> bool:
    enabled = merged.get("metric_feint", False)
    assert type(enabled) is bool, "metric_feint must be true or false"
    return enabled


def _duration_seconds(brief: dict) -> int | None:
    value = brief.get("duration_seconds")
    assert value is None or (type(value) is int and value > 0), (
        "duration_seconds must be a positive integer")
    return value


def _playback_tempo(brief: dict) -> int | None:
    tempo = brief.get("playback_tempo_bpm")
    assert tempo is None or (type(tempo) is int and tempo > 0), (
        "playback_tempo_bpm must be a positive integer")
    return tempo


def _ornamentation(merged: dict) -> str:
    rate = merged.get("ornamentation", "plain")
    assert rate in ("plain", "moderate", "ornate"), "ornamentation must be plain, moderate or ornate"
    return rate
