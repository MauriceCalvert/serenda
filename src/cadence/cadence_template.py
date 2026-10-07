"""Cadence template model + loader -- data/cadences/templates.yaml entries.

A CadenceTemplate is the structural soprano+bass line of one cadence formula
for one metre, loaded and validated defensively from the YAML. The renderer
(cadence_renderer / cadence_render_pipeline) stamps it into absolute-time Notes.

The template is also the ONE authority for its cadence's harmonic rhythm: the
harmonic planner builds the cadence's grid slots from `bass_harmonic_rhythm`, and
the renderer refuses a grid that splits the stamp anywhere else (L017, #0393).

Split out of cadence_renderer for M008; the public names re-import back through
that facade so external callers resolve unchanged.
"""

import functools
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from common.constants import CADENCE_BROADENING_DURATIONS, CADENCE_TEMPLATE_FOR_TYPE
from common.domain import CadenceSpec
from theory.metre import bar_length
from theory.sg_constants import VALID_DURATIONS

# CADENCE_BROADENING_DURATIONS (the cadential full-bar broadenings on top of
# VALID_DURATIONS) is imported from common.constants -- hoisted there so the
# notation output layer validates against the same composed universe (A007).


@dataclass(frozen=True)
class CadenceVoiceLine:
    degrees:   tuple[int, ...]
    durations: tuple[Fraction, ...]


@dataclass(frozen=True)
class CadenceTemplate:
    name:    str
    bars:    int
    soprano: CadenceVoiceLine
    bass:    CadenceVoiceLine


@functools.cache
def load_cadence_template(
    templates_path: Path,
    name: str,
    metre: tuple[int, int],
) -> CadenceTemplate:
    """Load one (template, metre) entry, validating it defensively. Memoised: the result is frozen and the file is
    data, so one process parses each entry once (a plan read it 14 times, ~40% of the plan's time; measured
    2026-10-06, `docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md` S19)."""
    assert templates_path.exists(), f"Cadence templates not found: {templates_path}"
    with templates_path.open(encoding="ascii") as fh:
        data: dict = yaml.safe_load(fh)
    assert name in data, (
        f"Cadence template {name!r} not in {sorted(data)} ({templates_path})"
    )
    metre_key: str = f"{metre[0]}/{metre[1]}"
    entry: dict | None = data[name].get(metre_key)
    assert entry is not None, (
        f"Cadence template {name!r} has no {metre_key} variant; "
        f"available: {sorted(data[name])}"
    )

    bars: int = int(entry["bars"])
    assert bars >= 1, f"Template {name!r}: bars must be >= 1, got {bars}"
    bl: Fraction = bar_length(metre=metre)

    lines: dict[str, CadenceVoiceLine] = {}
    for voice_name in ("soprano", "bass"):
        v: dict = entry[voice_name]
        degrees: tuple[int, ...] = tuple(int(d) for d in v["degrees"])
        durations: tuple[Fraction, ...] = tuple(Fraction(s) for s in v["durations"])
        assert len(degrees) == len(durations), (
            f"Template {name!r} {voice_name}: {len(degrees)} degrees vs "
            f"{len(durations)} durations"
        )
        for d in degrees:
            assert 1 <= d <= 7, f"Template {name!r} {voice_name}: degree {d} out of range"
        for dur in durations:
            assert dur in VALID_DURATIONS or dur in CADENCE_BROADENING_DURATIONS, (
                f"Template {name!r} {voice_name}: duration {dur} not valid "
                f"(L006; cadential broadening allows {sorted(CADENCE_BROADENING_DURATIONS)})"
            )
        total: Fraction = sum(durations, Fraction(0))
        # A template may end SHORT, and the shortfall is a trailing REST -- the release
        # (#0490). Blind Bob on the carried interior arrival, twice: "the minim is cut off by
        # the barline and the semiquavers resume instantly, so the ear gets a pause in the
        # attack rate but never a release". A rest is the one thing a cadence could not say,
        # because this assertion demanded the voices fill the bar exactly. Now they may give
        # the tail back, and both voices falling silent together is the breath.
        # It must be a LEGAL duration, so a mistyped template still fails loudly rather than
        # silently shortening a close.
        release: Fraction = bl * bars - total
        assert total <= bl * bars and (
            release == 0 or release in VALID_DURATIONS or release in CADENCE_BROADENING_DURATIONS
        ), (
            f"Template {name!r} {voice_name}: durations sum to {total} against a bar of "
            f"{bl * bars} ({bars} bar(s) of {metre_key}); a template may end short, but the "
            f"{release} it gives back must be a legal rest value (L006)"
        )
        lines[voice_name] = CadenceVoiceLine(degrees=degrees, durations=durations)

    return CadenceTemplate(
        name=name,
        bars=bars,
        soprano=lines["soprano"],
        bass=lines["bass"],
    )


def stamp_template_name(*, spec: CadenceSpec) -> str:
    """The template a template cadence stamps: the one its spec names, else its type's default
    (`CADENCE_TEMPLATE_FOR_TYPE`). One reading for the renderer and the harmonic planner, so the
    grid is built from the very stamp the renderer plays (L017, #0393)."""
    return spec.template if spec.template is not None else CADENCE_TEMPLATE_FOR_TYPE[spec.cadence_type]


def bass_harmonic_rhythm(*, template: CadenceTemplate) -> tuple[Fraction, ...]:
    """The stamp's harmonic rhythm: the onsets, in whole notes from its first downbeat, at which its
    BASS moves to a new degree (#0393). A re-struck degree (composta's 5-5 across the barline) is one
    harmony held, so it adds no onset; the first onset is always 0.

    The bass is the reading because a two-voice cadence's harmony IS its bass clausula (4-5-1,
    6-5, 5-1): the soprano's passing and neighbour notes move inside a harmony, the bass moves
    between them."""
    onsets: list[Fraction] = []
    at: Fraction = Fraction(0)
    previous: int | None = None
    for degree, duration in zip(template.bass.degrees, template.bass.durations):
        if degree != previous:
            onsets.append(at)
        previous = degree
        at += duration
    return tuple(onsets)
