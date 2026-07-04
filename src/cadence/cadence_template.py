"""Cadence template model + loader -- data/cadences/templates.yaml entries.

A CadenceTemplate is the structural soprano+bass line of one cadence formula
for one metre, loaded and validated defensively from the YAML. The renderer
(cadence_renderer / cadence_render_pipeline) stamps it into absolute-time Notes.

Split out of cadence_renderer for M008; the public names re-import back through
that facade so external callers resolve unchanged.
"""

from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path

import yaml

from common.constants import CADENCE_BROADENING_DURATIONS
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


def load_cadence_template(
    templates_path: Path,
    name: str,
    metre: tuple[int, int],
) -> CadenceTemplate:
    """Load one (template, metre) entry, validating it defensively."""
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
        assert total == bl * bars, (
            f"Template {name!r} {voice_name}: durations sum to {total}, "
            f"expected {bl * bars} ({bars} bar(s) of {metre_key})"
        )
        lines[voice_name] = CadenceVoiceLine(degrees=degrees, durations=durations)

    return CadenceTemplate(
        name=name,
        bars=bars,
        soprano=lines["soprano"],
        bass=lines["bass"],
    )
