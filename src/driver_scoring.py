"""Scoring + tension-curve resolution for the composition driver.

Split out of ``driver`` (M008 size). Holds the genre/affect data-dir constants, THE scoring
builder -- `scoring_from_formation`, one Instrument per part of a formation binding (a
consort's, or the default binding of a genre that names none; docs/Tier3_Design/nvoice_parts.md
S2.3) -- and the derivation of the humanise profile from the binding's rows. ``driver`` re-imports
every public name below so external callers resolve them unchanged.
"""
from pathlib import Path

from brief.brief_resolver_affect import load_affect_data
from common.constants import _ROOT
from common.constants_formation import PART_BAND_OWN
from common.domain import Scoring
from common.domain_formation import PartSpec
from common.domain_formation_binding import FormationBinding
from common import voice_layout
from driver_capability import part_instrument

GENRES_DIR: Path = _ROOT / "data" / "genres"
AFFECTS_DIR: Path = _ROOT / "data" / "rhetoric" / "affects"

# The effective humanisation (render_mix spec section 2): one "instrument/style" for every
# voice, or -- when a binding's voices are different instruments -- one per voice, index-ordered.
HumaniseSpec = str | tuple[str, ...]


def resolve_tension_curve(brief_dict: dict, affect: str) -> str:
    """Brief field wins; otherwise the affect's default (ruling 4), read through the one validated affect
    read (#0397), so this reader refuses an undeclared affect key exactly as the brief resolver does."""
    if "tension_curve" in brief_dict:
        return str(brief_dict["tension_curve"])
    data: dict = load_affect_data(affects_dir=AFFECTS_DIR, affect_name=affect)
    assert "default_tension_curve" in data, (
        f"Affect {affect!r} has no default_tension_curve (ruling 4 requires one)"
    )
    return str(data["default_tension_curve"])


def scoring_from_formation(binding: FormationBinding) -> Scoring:
    """Score a formation binding: part i rides the actuator its row seats it on (the one
    builder, `driver_capability.part_instrument`), on the formation's body, planning in the
    body's union band (`band: body`: a keyboard's wandering hands) or its own (`band: own` on
    a multi-part body: a hand held for the piece, #0400). Every keyboard formation seats the
    foundation on the left hand and every other part on the right, as its consort rows name
    them. The preferences are the register layout by part count (#0156), kept computed (nvoice_parts.md
    S9.1 S01): the engraving tie-break they served reads the formation's body order since the
    parts core's K9a (`output.part_staff`).

    The `isinstance` gate is the machine-enforced A005 boundary: a render-bearing
    `ConsortMix` can never reach the scoring pass (render_mix spec S2.1, row 3)."""
    assert isinstance(binding, FormationBinding), (
        f"scoring_from_formation takes the planner-facing FormationBinding, not "
        f"{type(binding).__name__}; the loader split keeps render fields (level_db, pan, "
        f"mix...) out of scoring so they cannot perturb the engraved octave/compass "
        f"decisions (A005 boundary)")
    formation = binding.formation
    return Scoring(
        assignments={
            i: part_instrument(stem=row.instrument, actuators=row.actuators, body=part.body,
                               planning_body=_planning_key(binding=binding, part=part, actuators=row.actuators))
            for i, (part, row) in enumerate(zip(formation.parts, binding.rows))},
        preferences=voice_layout.dense(voice_count=len(formation.parts)).preferences(),
        formation=formation,
    )


def _planning_key(*, binding: FormationBinding, part: PartSpec, actuators: tuple[str, ...]) -> str:
    """The part's planning group (S2.3): `<body>/<actuator>` for a `band: own` part on a body of
    two or more parts, whose row must name the actuator it holds; empty otherwise (the body)."""
    if part.band != PART_BAND_OWN or len(binding.formation.body(part.body).order) < 2:
        return ""
    assert len(actuators) == 1, (
        f"formation {binding.formation.name!r} part {part.name!r}: a `band: own` part on a shared body holds ONE "
        f"actuator for the piece, got {list(actuators)}; name it in the consort row")
    return f"{part.body}/{actuators[0]}"


def _effective_humanise_profile(
    *, profiles: tuple[str, ...], profile: str | None
) -> HumaniseSpec | None:
    """The humanisation the binding actually renders through (operator ruling
    2026-08-24; the no-consort path since the parts core's K9b). Each binding row's
    `profile` (a consort's, render_mix spec section 2, or the default binding's,
    `data/formations/_defaults.yaml`) IS the humanise INSTRUMENT -- who plays determines
    how it is humanised -- so the instrument is DERIVED from *profiles* (the rows', in part
    order) and only the STYLE ('baroque', 'cantabile', ...) is the caller's: *profile* is a
    style, or an "instrument/style" whose instrument half is never read. So `--consort organ`
    humanises as organ automatically, with no matching `--humanise`: the binding is the
    single source of who plays, and the two can never disagree.

    A None `profile` is a mechanical render -- nothing to humanise, nothing to derive. When
    every voice shares one profile the result is that one "instrument/style", exactly as
    before. When the voices are different instruments each voice is humanised by its own
    (operator ruling 2026-09-15, per-voice humanisation): the result is one spec per voice,
    index-ordered, under the ONE style of the piece. A tuple therefore always names two or
    more different specs -- the single-profile case only ever travels as the string."""
    if profile is None:
        return None
    style: str = profile.rpartition("/")[2]
    assert style, (
        f"humanise profile {profile!r} names no style; give a style ('baroque') or 'instrument/style' "
        f"(the instrument is the binding's row profile either way)")
    specs: tuple[str, ...] = tuple(f"{instrument}/{style}" for instrument in profiles)
    if len(set(specs)) == 1:
        return specs[0]
    return specs
