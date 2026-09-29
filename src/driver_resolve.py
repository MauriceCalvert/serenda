"""Resolve a piece's Scoring, render mix and humanise profile: the driver's first compose stage.

Split out of ``driver_pipeline`` (M008 size; nvoice_parts_build.md K1). A consort's FORMATION BINDING, or the
default binding of a genre that names none (``data/formations/_defaults.yaml``), is scored by
``driver_scoring.scoring_from_formation`` (docs/Tier3_Design/nvoice_parts.md S2.1, S2.3); the consort's render
half (``ConsortMix``) and the binding's humanise instruments (its rows' `profile:`) ride beside it, and so do the
binding itself and its placeholder parts, which the writer builds the piece's `.formation` sidecar from
(nvoice_parts.md S8.3, the parts core's K9c). ``driver`` imports these.
"""
from common.domain import (
    Instrument,
    ResolvedBrief,
    Scoring,
)
from common.domain_formation_binding import FormationBinding
from common.formation_binding import load_default_binding, load_default_profiles
from common.imitative_parts import vertical_order
from composition_model import get_model
from mix.consort import ConsortMix, consort_placeholders, load_consort

from driver_scoring import (
    HumaniseSpec,
    scoring_from_formation,
    _effective_humanise_profile,
)


def _resolve_scoring(
    *,
    brief: ResolvedBrief,
    humanise_profile: str | None,
) -> tuple[Scoring, ConsortMix | None, HumaniseSpec | None, FormationBinding, frozenset[int]]:
    """Resolve the piece's Scoring, the optional render mix, the EFFECTIVE humanise
    profile, and the binding with the part indices its consort marks `placeholder: true` (none
    without a consort) -- the two inputs of the `.formation` sidecar (nvoice_parts.md S8.3), carried
    to the writer so it re-loads nothing. A consort's planner-facing FORMATION BINDING drives the Scoring, while its
    render-facing ConsortMix is carried to the writer. A genre that names no consort composes on
    the DEFAULT binding (nvoice_parts.md S2.1): the planner half only, so it carries no mix
    (None) and the render path is unchanged. Its fixed voice count must be the default
    formation's part count (the voice-count ruling, S2.5).

    The binding also DERIVES the humanise instrument (operator ruling 2026-08-24; the default
    binding too since the parts core's K9b): each row's `profile` is who plays, so the effective
    humanise profile is `<row profile>/<style>` -- the caller's `humanise_profile` supplies only
    the style -- and, for a binding of different instruments, one such spec per voice (ruling
    2026-09-15). A consort's rows are its `ConsortMix.profiles`; the default binding's are its
    `_defaults.yaml` rows' (`common.formation_binding.load_default_profiles`), read the same way -- except that with
    no consort an explicit "instrument/style" stays the caller's, verbatim (design S2.1, S9.3); only a bare style
    takes the default rows' instrument."""
    consort_mix: ConsortMix | None = None
    placeholders: frozenset[int] = frozenset()
    if brief.consort is not None:
        binding, consort_mix = load_consort(
            brief.consort, voice_count=brief.voice_count)
        profiles: tuple[str, ...] = consort_mix.profiles
        placeholders = consort_placeholders(brief.consort)
    else:
        binding = _default_binding(brief=brief)
        profiles = load_default_profiles()
    scoring: Scoring = scoring_from_formation(binding)
    _assert_compass_overlap(brief=brief, scoring=scoring)
    # With no consort, an explicit "instrument/style" is the caller's, taken VERBATIM (design S2.1, S9.3: the
    # no-consort profile stays the caller's); a bare style -- the default since K9b -- takes its instrument from the
    # default binding's rows, as a consort's rows give theirs.
    verbatim: bool = brief.consort is None and humanise_profile is not None and "/" in humanise_profile
    effective_profile: HumaniseSpec | None = (humanise_profile if verbatim else
                                              _effective_humanise_profile(profiles=profiles, profile=humanise_profile))
    return scoring, consort_mix, effective_profile, binding, placeholders


def _default_binding(*, brief: ResolvedBrief) -> FormationBinding:
    """The binding of a genre that names no consort: the default, whose part count must be the
    genre's fixed voice count (hornpipe, invention, prelude_arch, sarabande all fix 2). Such a brief
    carries no instrumentation: the `instrumentation:` key is refused where the brief resolves."""
    assert brief.instrumentation is None, (
        f"genre {brief.genre}: a brief without a consort carries no instrumentation, got "
        f"{list(brief.instrumentation)}; name the players with `consort:` (nvoice_parts.md S9.5)")
    return load_default_binding(voice_count=brief.voice_count)


def _assert_compass_overlap(*, brief: ResolvedBrief, scoring: Scoring) -> None:
    """An interweaving grammar (the imitative Form's counterpoint) needs each pair of ADJACENT
    parts' instrument compass to overlap: the parts
    state the subject, trade it and cross, which is impossible if their registers do
    not share a band. Without overlap the parts are pinned into separate octaves
    and the generator is forced into parallel perfects (D013). Fail fast HERE,
    before generation, naming the offending pair -- rather than emit a piece the
    checker then rejects (and which no seed can rescue, because the compass, not the
    seed, is the constraint). A grammar that does not interweave declares
    `min_voice_overlap_semitones = 0` (the default) and is skipped.

    Adjacent = consecutive in the formation's vertical order (`imitative_parts.vertical_order`: part
    order ACROSS bodies, which every body's declared order must agree with until T1's home windows;
    docs/Tier3_Design/nvoice_parts.md S10.6 item 121), so two players' compasses are compared as a
    keyboard's two hands are."""
    need: int = get_model(brief.composition_model).min_voice_overlap_semitones
    if need <= 0:
        return
    assert scoring.formation is not None, (
        f"In genre {brief.genre}, the compass-overlap guard reads the parts' vertical order from the scoring's "
        f"formation, but the scoring carries none; score the piece through `scoring_from_formation`")
    order: tuple[int, ...] = vertical_order(scoring.formation, scoring.assignments)
    for hi, lo in zip(order, order[1:]):
        hi_voice: Instrument = scoring.assignments[hi]
        lo_voice: Instrument = scoring.assignments[lo]
        overlap: int = (
            min(hi_voice.sounding_high, lo_voice.sounding_high)
            - max(hi_voice.sounding_low, lo_voice.sounding_low)
        )
        assert overlap >= need, (
            f"In genre {brief.genre}, the voices' compass must overlap to fulfil "
            f"the grammar (interweaving counterpoint). "
            f"{hi_voice.name} ({hi_voice.sounding_low}-{hi_voice.sounding_high}) and "
            f"{lo_voice.name} ({lo_voice.sounding_low}-{lo_voice.sounding_high}) "
            f"only overlap by {overlap} semitones (need >= {need})."
        )
