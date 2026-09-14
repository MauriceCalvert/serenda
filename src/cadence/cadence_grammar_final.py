"""final_family.yaml loading + validation (cadence_redesign.md sec 7.1).

Defensive parse of the FINAL-cadence family into the frozen `FinalFamily` model
(assume the YAML is faulty), including the sec 7.8 loader guard that a family must
offer the 1-7-1 neighbour close. Split out of `cadence_grammar` for M008;
`load_final_family` is re-exported from `cadence.cadence_grammar`.
"""

from pathlib import Path

import yaml

from cadence.cadence_grammar_model import (
    FinalFamily,
    FinalProfile,
    SopranoClose,
    _FUNCTIONS,
    _LANDINGS,
    _MODES,
)
from common.constants import (
    CADENCE_SUSPENSION_TYPES,
    CADENCE_VOICING_OCTAVE,
    CADENCE_VOICING_TENTH,
    CADENCE_WEIGHT_FULL,
    CADENCE_WEIGHT_GRAND,
)

_FAMILY_CACHE: dict[str, FinalFamily] = {}


def load_final_family(path: Path) -> FinalFamily:
    """Load and validate the final family, caching by path."""
    key: str = str(path)
    if key in _FAMILY_CACHE:
        return _FAMILY_CACHE[key]

    assert path.exists(), f"Final-family grammar not found: {path}"
    with path.open(encoding="ascii") as fh:
        data: object = yaml.safe_load(fh)
    assert isinstance(data, dict), f"Final family {path}: top level must be a mapping"
    for required in ("soprano_menu", "bass_menu", "voicing_weights", "picardy_major_pct", "profiles"):
        assert required in data, f"Final family {path}: missing top-level key {required!r}"

    soprano_by_landing: dict[int, tuple[SopranoClose, ...]] = _parse_soprano_menu(
        data["soprano_menu"], path,
    )
    voicing_weights: dict[str, int] = _parse_voicing(data["voicing_weights"], path)
    picardy: int = int(data["picardy_major_pct"])
    assert 0 <= picardy <= 100, (
        f"Final family {path}: picardy_major_pct {picardy} out of [0, 100]"
    )
    profiles: dict[str, FinalProfile] = _parse_profiles(data["profiles"], path)

    family: FinalFamily = FinalFamily(
        soprano_by_landing=soprano_by_landing,
        voicing_weights=voicing_weights,
        picardy_major_pct=picardy,
        profiles=profiles,
    )
    _FAMILY_CACHE[key] = family
    return family


def _parse_soprano_menu(raw: object, path: Path) -> dict[int, tuple[SopranoClose, ...]]:
    assert isinstance(raw, dict), f"Final family {path}: soprano_menu must be a mapping"
    out: dict[int, tuple[SopranoClose, ...]] = {}
    for land_key, entries in raw.items():
        assert land_key in _LANDINGS, (
            f"Final family {path}: unknown soprano_menu key {land_key!r}; "
            f"known: {sorted(_LANDINGS)}"
        )
        landing: int = _LANDINGS[land_key]
        assert isinstance(entries, list) and entries, (
            f"Final family {path}: soprano_menu {land_key!r} must be a non-empty list"
        )
        closes: list[SopranoClose] = []
        for e in entries:
            assert isinstance(e, dict) and "close" in e and "template" in e, (
                f"Final family {path}: soprano_menu {land_key!r} entry needs close+template"
            )
            modes: frozenset[str] = frozenset(str(m) for m in e.get("modes", ["major", "minor"]))
            assert modes and modes <= _MODES, (
                f"Final family {path}: close {e['close']!r} modes {sorted(modes)} not in {sorted(_MODES)}"
            )
            weight: str = str(e["weight"])
            assert weight in (CADENCE_WEIGHT_FULL, CADENCE_WEIGHT_GRAND), (
                f"Final family {path}: close {e['close']!r} weight {weight!r} must be "
                f"{CADENCE_WEIGHT_FULL!r} or {CADENCE_WEIGHT_GRAND!r} (a final is never light)"
            )
            suspension: bool = bool(e.get("suspension", False))
            figure: str | None = None if e.get("figure") is None else str(e["figure"])
            assert figure is None or figure in CADENCE_SUSPENSION_TYPES, (
                f"Final family {path}: close {e['close']!r} declares figure {figure!r}; "
                f"expected one of {sorted(CADENCE_SUSPENSION_TYPES)}"
            )
            assert figure is None or suspension, (
                f"Final family {path}: close {e['close']!r} declares figure {figure!r} but "
                f"suspension is false -- a declared figure is only sounded when a suspension "
                f"is drawn, so the two disagree; set suspension: true or drop the figure"
            )
            closes.append(SopranoClose(
                close=str(e["close"]), template=str(e["template"]), modes=modes,
                suspension=suspension, weight=weight, landing=landing, figure=figure,
            ))
        out[landing] = tuple(closes)
    # sec 7.8 loader guard: the perfect-neighbour close (1-7-1, the commonest Bach
    # close) must exist -- guards against silently dropping it again (sec 4.6).
    land1: tuple[SopranoClose, ...] = out.get(1, ())
    assert any(c.close == "neighbour" for c in land1), (
        f"Final family {path}: the land_1 menu must offer the 'neighbour' (1-7-1) close "
        f"-- the single most common Bach final (cadence_redesign.md sec 4.6)"
    )
    return out


def _parse_voicing(raw: object, path: Path) -> dict[str, int]:
    assert isinstance(raw, dict), f"Final family {path}: voicing_weights must be a mapping"
    out: dict[str, int] = {}
    for k, v in raw.items():
        assert str(k) in (CADENCE_VOICING_OCTAVE, CADENCE_VOICING_TENTH), (
            f"Final family {path}: voicing {k!r} must be octave or tenth"
        )
        w: int = int(v)
        assert w >= 0, f"Final family {path}: voicing {k!r} weight {w} negative"
        out[str(k)] = w
    assert out.get(CADENCE_VOICING_OCTAVE, 0) > 0, (
        f"Final family {path}: the octave voicing must carry positive weight "
        f"(the perfect close is the corpus majority, sec 4.5)"
    )
    return out


def _parse_profiles(raw: object, path: Path) -> dict[str, FinalProfile]:
    assert isinstance(raw, dict), f"Final family {path}: profiles must be a mapping"
    out: dict[str, FinalProfile] = {}
    for name, spec in raw.items():
        assert isinstance(spec, dict) and "functions" in spec, (
            f"Final family {path}: profile {name!r} needs a functions map"
        )
        funcs_raw: object = spec["functions"]
        assert isinstance(funcs_raw, dict) and funcs_raw, (
            f"Final family {path}: profile {name!r} functions must be a non-empty map"
        )
        funcs: dict[str, int] = {}
        for fn, w in funcs_raw.items():
            assert str(fn) in _FUNCTIONS, (
                f"Final family {path}: profile {name!r} unknown function {fn!r}; "
                f"known: {sorted(_FUNCTIONS)}"
            )
            funcs[str(fn)] = int(w)
        assert funcs.get("authentic", 0) > 0, (
            f"Final family {path}: profile {name!r} must weight the authentic close "
            f"(~91% of finals; half/phrygian are an attacca minority, sec 4.2)"
        )
        grand_pct: int = int(spec.get("grand_pct", 0))
        assert 0 <= grand_pct <= 100, (
            f"Final family {path}: profile {name!r} grand_pct {grand_pct} out of [0, 100]"
        )
        out[str(name)] = FinalProfile(functions=funcs, grand_pct=grand_pct)
    assert "authentic" in out, (
        f"Final family {path}: the default profile 'authentic' must be defined"
    )
    return out
