"""F3 fixtures for the contrapuntal-function realiser family (the executor side
of the Texture function/role layer,
docs/Tier3_Design/contrapuntal_function_model.md section 3.4).

The load-bearing claims, each with a falsifiable fixture:

  * lead / follower reproduce TODAY's per-voice melodic cost exactly -- the
    `ThematicCost` oracle equals `solver_pair._voice_melodic_cost` called as
    `solve_episode_joint` calls it, swept over the input space (a wiring bug --
    wrong index, figure dropped, anti-planing leaked -- diverges);
  * walking prefers a chord tone on every attack -- and a profile that fails to
    is REJECTED by the loader (the falsifiable validator);
  * filler minimises motion and completes the chord;
  * the registry covers the whole FUNCTIONS vocabulary, and an unknown function
    is rejected;
  * the follower requires its FD-5 referential input (lead_material).
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from common.constants import (
    FILLER_FUNCTION,
    FOLLOWER_FUNCTION,
    FUNCTIONS,
    LEAD_FUNCTION,
    WALKING_FUNCTION,
)
from episode.episode_solver import (
    EpisodeKnot,
    PairVoiceInput,
    _voice_melodic_cost,
    load_solver_config,
)
from episode.function_realisers import (
    REALISERS,
    _TESSITURA_PULL_WEIGHT,
    DomainCell,
    FillerCost,
    MelodicCostOracle,
    RealiseRequest,
    RegisterPull,
    ThematicCost,
    VoiceContribution,
    WalkingCost,
    load_function_cost_profiles,
    realise,
)
from episode.solver_types import (
    SolverConfig,
    _build_grid,
    _compute_contour_targets,
    _pl_to_degree,
)

_TONIC_TRIAD: frozenset[int] = frozenset({1, 3, 5})


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


def _voice(
    *,
    n: int = 8,
    opening_degree: int = 1,
    octave: int = 1,
    chord: frozenset[int] = _TONIC_TRIAD,
    figure_targets: list[int | None] | None = None,
    final_degree: int = 1,
    final_pl: int = 0,
) -> PairVoiceInput:
    """A free quarter-note voice with chord tones at every cell and end-anchored
    knots -- the shape the joint solve consumes."""
    grid: list[tuple[Fraction, Fraction]] = [
        (Fraction(i, 4), Fraction(1, 4)) for i in range(n)
    ]
    knots: list[EpisodeKnot] = [
        EpisodeKnot(onset=Fraction(0), degree=opening_degree, pitch_level=0),
        EpisodeKnot(onset=Fraction(n - 1, 4), degree=final_degree, pitch_level=final_pl),
    ]
    return PairVoiceInput(
        rhythm_grid=grid, knots=knots, pl_low=-4, pl_high=5,
        opening_degree=opening_degree, is_above=True,
        base_pos=octave * 7 + (opening_degree - 1),
        chord_tones_per_beat=[chord for _ in range(n)],
        figure_targets=figure_targets,
    )


def _request(
    voice: PairVoiceInput,
    *,
    lead_material: object | None = None,
    tessitura_target: int | None = None,
) -> RealiseRequest:
    return RealiseRequest(
        voice=voice, metre=(4, 4), mode="major",
        config=load_solver_config(), lead_material=lead_material,
        tessitura_target=tessitura_target,
    )


def _reference_arrays(voice: PairVoiceInput, cfg: SolverConfig):
    """Independently reconstruct the per-position arrays the joint solve feeds
    `_voice_melodic_cost` -- the reference the realiser's `ThematicCost` must
    reproduce. Built here from the raw voice, NOT via the realiser, so a wiring
    bug in the realiser is genuinely caught."""
    grid_pos = _build_grid(
        rhythm_grid=voice.rhythm_grid, knots=voice.knots, metre=(4, 4),
        chord_tones_per_beat=voice.chord_tones_per_beat,
        leading_tone_per_beat=voice.leading_tone_per_beat,
    )
    lo = min([voice.pl_low] + [k.pitch_level for k in voice.knots])
    hi = max([voice.pl_high] + [k.pitch_level for k in voice.knots])
    contour = _compute_contour_targets(
        grid=grid_pos, pl_low=lo, pl_high=hi,
        contour_apex=voice.contour_apex, contour_apex_pos=voice.contour_apex_pos,
    )
    final = (
        None if (voice.knot_soft_last and voice.knot_window > 0)
        else (voice.final_pl if voice.final_pl is not None else grid_pos[-1].knot_pl)
    )
    return grid_pos, contour, final


# ---------------------------------------------------------------------------
# lead / follower reproduce today's per-voice cost (the byte-identity claim)
# ---------------------------------------------------------------------------

_SWEEP_PP: tuple[int | None, ...] = (None, -1, 0, 1)
_SWEEP_PV: tuple[int, ...] = (-1, 0, 1, 2)
_SWEEP_CC: tuple[int, ...] = (-2, -1, 0, 1, 2, 3)
_SWEEP_BEAT: tuple[str, ...] = ("weak", "moderate", "strong")
_SWEEP_PF: tuple[float, ...] = (0.2, 0.85)


def _assert_thematic_matches(cost_oracle: MelodicCostOracle, voice: PairVoiceInput) -> int:
    """Assert `cost_oracle` reproduces the joint solve's per-voice melodic cost
    over the swept input space. Takes the oracle (not the contribution) so the
    harness-is-live check can feed it a deliberately-wrong oracle and prove this
    sweep actually rejects a divergence."""
    cfg = load_solver_config()
    grid_pos, contour, final = _reference_arrays(voice, cfg)
    od = voice.opening_degree
    figure = voice.figure_targets
    compared = 0
    for gi in range(1, len(grid_pos) - 1):
        chord_g = grid_pos[gi].chord_tones
        lt_g = grid_pos[gi].leading_tone_degree
        fig_g = figure[gi] if figure is not None else None
        for beat in _SWEEP_BEAT:
            for pf in _SWEEP_PF:
                for pp in _SWEEP_PP:
                    for pv in _SWEEP_PV:
                        for cc in _SWEEP_CC:
                            ref = _voice_melodic_cost(
                                pp=pp, pv=pv, cc=cc, deg=_pl_to_degree(pl=cc, opening_degree=od),
                                beat=beat, phrase_frac=pf, final_pl=final,
                                chord_tones=chord_g, lt_deg=lt_g, figure_t=fig_g,
                                contour_t=contour[gi], cfg=cfg,
                                pp_deg=(_pl_to_degree(pl=pp, opening_degree=od) if pp is not None else None),
                                pv_deg=_pl_to_degree(pl=pv, opening_degree=od), mode="major",
                            )
                            got = cost_oracle(
                                grid_index=gi, prev_prev_pl=pp, prev_pl=pv,
                                curr_pl=cc, beat=beat, phrase_frac=pf,
                            )
                            assert got == ref, (
                                f"thematic cost diverged at gi={gi} pp={pp} pv={pv} "
                                f"cc={cc} beat={beat} pf={pf}: {got} != {ref}"
                            )
                            compared += 1
    return compared


def check_follower_cost_reproduces_voice_melodic_cost() -> None:
    """The follower contribution's cost is, term for term, today's per-voice
    melodic cost (contour fork: no figure targets)."""
    v = _voice()
    contribution = realise(
        function=FOLLOWER_FUNCTION, request=_request(v, lead_material=object()),
    )
    assert isinstance(contribution.cost, ThematicCost)
    assert _assert_thematic_matches(contribution.cost, v) > 0


def check_lead_cost_reproduces_voice_melodic_cost_with_figure() -> None:
    """The lead contribution reproduces the per-voice cost on the FIGURE fork
    too (figure target active supersedes contour, exactly as today)."""
    figure: list[int | None] = [None, 1, 2, 1, 0, -1, 2, None]
    v = _voice(figure_targets=figure)
    contribution = realise(function=LEAD_FUNCTION, request=_request(v))
    assert _assert_thematic_matches(contribution.cost, v) > 0


def check_thematic_equivalence_harness_is_live() -> None:
    """Falsifiability (CLAUDE.md testing rule): the equivalence sweep MUST
    reject a cost oracle that is wrong. Feed `_assert_thematic_matches` an oracle
    that is the real cost OFF BY ONE, and assert the sweep raises -- proving the
    harness has teeth and the passing checks above are not vacuous."""
    v = _voice()
    contribution = realise(function=LEAD_FUNCTION, request=_request(v))

    def wrong(
        *, grid_index: int, prev_prev_pl: int | None, prev_pl: int,
        curr_pl: int, beat: str, phrase_frac: float,
    ) -> float:
        return 1.0 + contribution.cost(
            grid_index=grid_index, prev_prev_pl=prev_prev_pl, prev_pl=prev_pl,
            curr_pl=curr_pl, beat=beat, phrase_frac=phrase_frac,
        )

    with pytest.raises(AssertionError, match="diverged"):
        _assert_thematic_matches(wrong, v)


# ---------------------------------------------------------------------------
# Structure of a contribution
# ---------------------------------------------------------------------------


def check_contribution_grid_and_domain_shapes() -> None:
    v = _voice(n=6)
    contribution = realise(function=LEAD_FUNCTION, request=_request(v))
    assert contribution.grid == tuple(v.rhythm_grid)
    assert len(contribution.domain) == len(v.rhythm_grid)
    for cell in contribution.domain:
        assert isinstance(cell, DomainCell)
    # End knots are singletons pinned to their skeleton pl; interior ranges free.
    assert contribution.domain[0].legal_pls == (0,)
    assert len(contribution.domain[2].legal_pls) > 1


# ---------------------------------------------------------------------------
# walking: a chord tone on every attack + directed step motion
# ---------------------------------------------------------------------------


def check_walking_prefers_a_chord_tone_on_attacks() -> None:
    """At an attack, with the same melodic step, a candidate landing on a chord
    tone costs strictly less than one landing off it (the defining walking
    behaviour, section 3.4)."""
    v = _voice()
    contribution = realise(function=WALKING_FUNCTION, request=_request(v))
    assert isinstance(contribution.cost, WalkingCost)
    # prev pl 0 (degree 1). cc=+2 -> degree 3 (chord); cc=-2 -> degree 6 (off).
    # Both a third away, so step terms cancel; only the chord-tone term differs.
    chord_cost = contribution.cost(
        grid_index=3, prev_prev_pl=None, prev_pl=0, curr_pl=2,
        beat="strong", phrase_frac=0.5,
    )
    off_cost = contribution.cost(
        grid_index=3, prev_prev_pl=None, prev_pl=0, curr_pl=-2,
        beat="strong", phrase_frac=0.5,
    )
    assert chord_cost < off_cost, (chord_cost, off_cost)


def check_walking_penalises_a_static_repeat() -> None:
    """A walking line MOVES: repeating the pitch costs more than stepping to an
    adjacent chord tone."""
    v = _voice()
    contribution = realise(function=WALKING_FUNCTION, request=_request(v))
    static = contribution.cost(
        grid_index=3, prev_prev_pl=None, prev_pl=2, curr_pl=2,
        beat="strong", phrase_frac=0.5,
    )
    step = contribution.cost(
        grid_index=3, prev_prev_pl=None, prev_pl=2, curr_pl=4,
        beat="strong", phrase_frac=0.5,
    )
    assert step < static, (step, static)


def check_walking_profile_without_chord_tone_pull_is_rejected(tmp_path) -> None:
    """The falsifiable validator: a walking profile that fails to prefer chord
    tones on attacks (chord_tone_attack = 0) is REJECTED by the loader. Drop the
    `positive` assertion and this stops failing."""
    bad = tmp_path / "functions.yaml"
    bad.write_text(
        "functions:\n"
        "  lead:     { realiser: lead,     thematic: true }\n"
        "  follower: { realiser: follower, thematic: true }\n"
        "  walking:\n"
        "    realiser: walking\n"
        "    thematic: false\n"
        "    cost: { chord_tone_attack: 0.0, static_penalty: 1.5, leap_penalty: 0.8 }\n"
        "  filler:\n"
        "    realiser: filler\n"
        "    thematic: false\n"
        "    cost: { motion_penalty: 1.0, chord_completion: 2.0 }\n",
        encoding="utf-8",
    )
    with pytest.raises(AssertionError, match="positive"):
        load_function_cost_profiles(path=bad)


def check_walking_profile_missing_a_weight_is_rejected(tmp_path) -> None:
    """A profile missing a required weight is rejected, not silently zeroed."""
    bad = tmp_path / "functions.yaml"
    bad.write_text(
        "functions:\n"
        "  lead:     { realiser: lead,     thematic: true }\n"
        "  follower: { realiser: follower, thematic: true }\n"
        "  walking:\n"
        "    realiser: walking\n"
        "    thematic: false\n"
        "    cost: { chord_tone_attack: 3.0 }\n"
        "  filler:\n"
        "    realiser: filler\n"
        "    thematic: false\n"
        "    cost: { motion_penalty: 1.0, chord_completion: 2.0 }\n",
        encoding="utf-8",
    )
    with pytest.raises(AssertionError, match="static_penalty"):
        load_function_cost_profiles(path=bad)


# ---------------------------------------------------------------------------
# filler: minimise motion + complete the chord
# ---------------------------------------------------------------------------


def check_filler_minimises_motion() -> None:
    """Holding (no motion) costs less than stepping away (both chord tones, so
    the chord term cancels and only the motion term differs)."""
    v = _voice()
    contribution = realise(function=FILLER_FUNCTION, request=_request(v))
    assert isinstance(contribution.cost, FillerCost)
    hold = contribution.cost(
        grid_index=3, prev_prev_pl=None, prev_pl=0, curr_pl=0,
        beat="weak", phrase_frac=0.5,
    )
    move = contribution.cost(
        grid_index=3, prev_prev_pl=None, prev_pl=0, curr_pl=2,
        beat="weak", phrase_frac=0.5,
    )
    assert hold < move, (hold, move)


def check_filler_completes_the_chord() -> None:
    """With the same step, a chord tone costs less than a non-chord tone."""
    v = _voice()
    contribution = realise(function=FILLER_FUNCTION, request=_request(v))
    chord = contribution.cost(
        grid_index=3, prev_prev_pl=None, prev_pl=0, curr_pl=2,
        beat="weak", phrase_frac=0.5,
    )
    off = contribution.cost(
        grid_index=3, prev_prev_pl=None, prev_pl=0, curr_pl=-2,
        beat="weak", phrase_frac=0.5,
    )
    assert chord < off, (chord, off)


def check_filler_profile_without_motion_pull_is_rejected(tmp_path) -> None:
    """A filler whose defining behaviour (minimise motion) is zeroed is
    rejected."""
    bad = tmp_path / "functions.yaml"
    bad.write_text(
        "functions:\n"
        "  lead:     { realiser: lead,     thematic: true }\n"
        "  follower: { realiser: follower, thematic: true }\n"
        "  walking:\n"
        "    realiser: walking\n"
        "    thematic: false\n"
        "    cost: { chord_tone_attack: 3.0, static_penalty: 1.5, leap_penalty: 0.8 }\n"
        "  filler:\n"
        "    realiser: filler\n"
        "    thematic: false\n"
        "    cost: { motion_penalty: 0.0, chord_completion: 2.0 }\n",
        encoding="utf-8",
    )
    with pytest.raises(AssertionError, match="positive"):
        load_function_cost_profiles(path=bad)


# ---------------------------------------------------------------------------
# The F5 tessitura register-pull (section 3.6)
# ---------------------------------------------------------------------------


def check_register_pull_is_inert_without_a_target() -> None:
    """No tessitura target -> no register_pull -> the oracle is the pre-F5 cost
    (the equivalence + degeneracy guards rest on this). The thematic-equivalence
    sweep is re-run here under the explicit `tessitura_target=None` request."""
    v = _voice()
    contribution = realise(function=LEAD_FUNCTION, request=_request(v))
    assert contribution.cost.register_pull is None
    assert _assert_thematic_matches(contribution.cost, v) > 0


def check_register_pull_adds_exactly_the_weighted_distance() -> None:
    """With a target set, the oracle is the no-target cost PLUS
    weight * |base_pos + curr_pl - target|, and nothing else -- a clean additive
    pull that vanishes exactly at the target."""
    v = _voice()  # base_pos = 1*7 + (1-1) = 7
    target = v.base_pos + 1
    none_c = realise(function=LEAD_FUNCTION, request=_request(v))
    pull_c = realise(
        function=LEAD_FUNCTION, request=_request(v, tessitura_target=target),
    )
    assert pull_c.cost.register_pull == RegisterPull(
        target=target, weight=_TESSITURA_PULL_WEIGHT,
    )
    for cc in (-2, 0, 1, 3):
        base = none_c.cost(
            grid_index=2, prev_prev_pl=None, prev_pl=0, curr_pl=cc,
            beat="weak", phrase_frac=0.5,
        )
        pulled = pull_c.cost(
            grid_index=2, prev_prev_pl=None, prev_pl=0, curr_pl=cc,
            beat="weak", phrase_frac=0.5,
        )
        extra = _TESSITURA_PULL_WEIGHT * abs((v.base_pos + cc) - target)
        assert pulled == base + extra, (cc, pulled, base, extra)
    # At the target the pull is zero -- the cost equals the no-target cost.
    at_target = target - v.base_pos
    assert pull_c.cost(
        grid_index=2, prev_prev_pl=None, prev_pl=0, curr_pl=at_target,
        beat="weak", phrase_frac=0.5,
    ) == none_c.cost(
        grid_index=2, prev_prev_pl=None, prev_pl=0, curr_pl=at_target,
        beat="weak", phrase_frac=0.5,
    )


def check_register_pull_corrects_a_filler_toward_the_gap() -> None:
    """A filler with a low gap target prefers the gap pitch over a high
    (lead-register) pitch MORE than it does without the target: the pull tilts
    the preference downward into the gap. The motion / chord terms cancel in the
    difference-of-differences, isolating the register pull (section 3.6)."""
    v = _voice()
    gap_target = v.base_pos + 1
    none_c = realise(function=FILLER_FUNCTION, request=_request(v))
    pull_c = realise(
        function=FILLER_FUNCTION, request=_request(v, tessitura_target=gap_target),
    )

    def cost(c: VoiceContribution, cc: int) -> float:
        return c.cost(
            grid_index=3, prev_prev_pl=None, prev_pl=2, curr_pl=cc,
            beat="weak", phrase_frac=0.5,
        )

    high, gap = 4, 1
    delta_pull = cost(pull_c, high) - cost(pull_c, gap)
    delta_none = cost(none_c, high) - cost(none_c, gap)
    assert delta_pull > delta_none, (delta_pull, delta_none)


def check_register_pull_applies_to_walking_too() -> None:
    """The pull is a shared term on every function (section 3.6): a walking
    contribution carries the register_pull when a target is set."""
    v = _voice()
    pull_c = realise(
        function=WALKING_FUNCTION,
        request=_request(v, tessitura_target=v.base_pos),
    )
    assert isinstance(pull_c.cost, WalkingCost)
    assert pull_c.cost.register_pull is not None


# ---------------------------------------------------------------------------
# The registry + dispatch (A001 / A003)
# ---------------------------------------------------------------------------


def check_registry_covers_the_whole_vocabulary() -> None:
    """The realiser registry must cover exactly FUNCTIONS -- a function added to
    one without the other is a drift the dispatch cannot resolve."""
    assert set(REALISERS) == set(FUNCTIONS)


def check_unknown_function_is_rejected() -> None:
    v = _voice()
    with pytest.raises(AssertionError, match="no realiser"):
        realise(function="noodle", request=_request(v))


def check_real_cost_profiles_load() -> None:
    """The shipped data/texture/functions.yaml profiles load and parse."""
    profiles = load_function_cost_profiles()
    assert profiles.walking.chord_tone_attack > 0.0
    assert profiles.filler.motion_penalty > 0.0


# ---------------------------------------------------------------------------
# The FD-5 referential-input contract + determinism
# ---------------------------------------------------------------------------


def check_follower_requires_lead_material() -> None:
    """The follower carries thematic material referentially: without the lead's
    motif as input it is rejected (FD-5)."""
    v = _voice()
    with pytest.raises(AssertionError, match="lead_material"):
        realise(function=FOLLOWER_FUNCTION, request=_request(v, lead_material=None))
    # With it present, the follower realises.
    ok = realise(function=FOLLOWER_FUNCTION, request=_request(v, lead_material=object()))
    assert isinstance(ok, VoiceContribution)


def check_lead_does_not_require_lead_material() -> None:
    """The lead carries its own material, so it needs no referential input."""
    v = _voice()
    ok = realise(function=LEAD_FUNCTION, request=_request(v))
    assert isinstance(ok, VoiceContribution)


def check_realiser_is_deterministic() -> None:
    """A005: a realiser is a pure function of its request -- two calls give the
    same cost (no RNG in the executor)."""
    v = _voice()
    a = realise(function=WALKING_FUNCTION, request=_request(v))
    b = realise(function=WALKING_FUNCTION, request=_request(v))
    for gi in (1, 2, 3):
        for cc in (-2, 0, 2):
            ca = a.cost(grid_index=gi, prev_prev_pl=None, prev_pl=0, curr_pl=cc,
                        beat="strong", phrase_frac=0.5)
            cb = b.cost(grid_index=gi, prev_prev_pl=None, prev_pl=0, curr_pl=cc,
                        beat="strong", phrase_frac=0.5)
            assert ca == cb
