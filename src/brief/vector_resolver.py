"""Resolve the Occasion / Form / Idiom vector triple (genre_taxonomy.md S3/S4).

`genre` is a named shorthand for one (occasion, form, idiom) point. This module
turns the raw brief -- a `genre` preset and/or explicit `--occasion/--form/--idiom`
overrides -- into a fully-pinned triple, using the legality matrix
(data/taxonomy/legality.yaml, A003) to:

  * infer an omitted Form from the resolved occasion's default (ruling S9.3),
  * seed-draw an omitted Idiom from the Form's legal set (ruling S1.7, A005:
    the draw is Random(seed) in the resolver and replayed in the executor),
  * throw with the legality in the message on an illegal occasion x Form pair or
    an idiom illegal for its Form (obvious-default-or-throw; no silent coercion).

Resolution / override order (last writer wins, monotonic, genre_taxonomy.md S4):
    occasion defaults  <  genre preset file  <  explicit --occasion/--form/--idiom
The brief dict handed in has the explicit-flag / brief-YAML layer already merged
(tools/compose.py builds it); the genre preset FILE is read here for its declared
occasion/form/idiom, and the occasion defaults come from the legality matrix.

The output triple is written back onto the brief (`genre` = the preset to load,
plus `occasion`/`form`/`idiom`) so the downstream genre loader overlays the
resolved Form and Idiom onto the preset file.
"""

from dataclasses import dataclass
from pathlib import Path
from random import Random

import yaml

from common.constants import (
    LEGALITY_PATH,
    VALID_IDIOMS,
    VALID_OCCASION_GROUPS,
)

# Decorrelates the idiom draw from the form/cadence/content streams (A005).
_SEED_IDIOM_SALT: int = 90210


@dataclass(frozen=True)
class ResolvedVectors:
    """The pinned triple + the genre preset that carries performance defaults."""

    preset: str            # data/genres/<preset>.genre.yaml to load for defaults
    occasion: str
    form: str
    idiom: str | None      # None only for a container Form (assembly) with no idiom


@dataclass(frozen=True)
class Legality:
    """The parsed, validated legality matrix (data/taxonomy/legality.yaml)."""

    occasions: dict[str, dict]
    forms: dict[str, dict]

    def default_form(self, occasion: str) -> str:
        return str(self._occasion(occasion)["default_form"])

    def legal_forms(self, occasion: str) -> list[str]:
        return list(self._occasion(occasion)["legal_forms"])

    def default_idiom(self, occasion: str) -> str | None:
        entry = self._occasion(occasion)
        return str(entry["default_idiom"]) if "default_idiom" in entry else None

    def preset(self, occasion: str) -> str:
        entry = self._occasion(occasion)
        return str(entry.get("preset", occasion))

    def legal_idioms(self, form: str) -> list[str]:
        assert form in self.forms, (
            f"Form {form!r} has no legal-idiom entry in {LEGALITY_PATH.name}; "
            f"known forms: {sorted(self.forms)}. Add a `forms:` entry or fix the "
            f"occasion's legal_forms."
        )
        return list(self.forms[form].get("legal_idioms", []))

    def _occasion(self, occasion: str) -> dict:
        assert occasion in self.occasions, (
            f"Unknown occasion {occasion!r}; known: {sorted(self.occasions)}. "
            f"Add it to {LEGALITY_PATH.name} (occasion -> group, default_form, "
            f"legal_forms)."
        )
        return self.occasions[occasion]


def load_legality(path: Path = LEGALITY_PATH) -> Legality:
    """Load and defensively validate the legality matrix (external data is
    faulty until proven otherwise)."""
    assert path.exists(), f"legality matrix not found: {path}"
    with path.open(encoding="utf-8") as fh:
        data: object = yaml.safe_load(fh)
    assert isinstance(data, dict), (
        f"{path.name} must be a mapping (occasions:/forms:), got {type(data).__name__}"
    )
    occasions: object = data.get("occasions")
    forms: object = data.get("forms")
    assert isinstance(occasions, dict) and occasions, (
        f"{path.name} must define a non-empty `occasions:` mapping"
    )
    assert isinstance(forms, dict) and forms, (
        f"{path.name} must define a non-empty `forms:` mapping"
    )
    _validate_matrix(occasions=occasions, forms=forms, path=path)
    return Legality(occasions=occasions, forms=forms)


def _validate_matrix(*, occasions: dict, forms: dict, path: Path) -> None:
    """Every occasion's group is known, its default_form is a legal_form, and
    every idiom named anywhere is in the closed vocabulary."""
    for name, entry in occasions.items():
        assert isinstance(entry, dict), f"{path.name}: occasion {name!r} must be a mapping"
        group: object = entry.get("group")
        assert group in VALID_OCCASION_GROUPS, (
            f"{path.name}: occasion {name!r} has group {group!r}; "
            f"valid groups: {sorted(VALID_OCCASION_GROUPS)}"
        )
        legal: object = entry.get("legal_forms")
        assert isinstance(legal, list) and legal, (
            f"{path.name}: occasion {name!r} needs a non-empty legal_forms list"
        )
        default_form: object = entry.get("default_form")
        assert default_form in legal, (
            f"{path.name}: occasion {name!r} default_form {default_form!r} is not "
            f"in its legal_forms {legal}"
        )
        idiom: object = entry.get("default_idiom")
        assert idiom is None or idiom in VALID_IDIOMS, (
            f"{path.name}: occasion {name!r} default_idiom {idiom!r} is not a known "
            f"idiom {sorted(VALID_IDIOMS)}"
        )
    for form_name, form_entry in forms.items():
        assert isinstance(form_entry, dict), f"{path.name}: form {form_name!r} must be a mapping"
        idioms: object = form_entry.get("legal_idioms", [])
        assert isinstance(idioms, list), (
            f"{path.name}: form {form_name!r} legal_idioms must be a list"
        )
        for idiom in idioms:
            assert idiom in VALID_IDIOMS, (
                f"{path.name}: form {form_name!r} lists unknown idiom {idiom!r}; "
                f"valid: {sorted(VALID_IDIOMS)}"
            )


def _load_preset(*, preset: str, genres_dir: Path, required: bool) -> dict:
    """The occasion/form/idiom (+ performance defaults) a genre preset file
    declares. A named `genre` MUST exist (required=True -> FileNotFoundError, the
    honest "unknown genre"); a bare `occasion` whose preset file is not built yet
    resolves its triple from the legality matrix (required=False -> {})."""
    path: Path = genres_dir / f"{preset}.genre.yaml"
    if not path.exists():
        if required:
            raise FileNotFoundError(path)
        return {}
    with path.open(encoding="utf-8") as fh:
        data: object = yaml.safe_load(fh)
    assert isinstance(data, dict), f"{path} must be a YAML mapping"
    return data


def resolve_vectors(
    *, brief: dict, genres_dir: Path, legality: Legality | None = None,
) -> ResolvedVectors:
    """Pin the (occasion, form, idiom) triple for a raw brief. Pure and
    deterministic per seed."""
    legality = legality if legality is not None else load_legality()

    has_genre: bool = "genre" in brief and brief["genre"] is not None
    has_occasion: bool = "occasion" in brief and brief["occasion"] is not None
    assert has_genre or has_occasion, (
        "brief must contain genre (a preset) or occasion to resolve the "
        "occasion/form/idiom vector triple"
    )

    # The preset supplies performance defaults + a declared triple. A named
    # `genre` must resolve to an existing file; a bare `occasion` uses that
    # occasion's preset (which may not be built yet -> legality-only defaults).
    if has_genre:
        preset: str = str(brief["genre"])
        pf: dict = _load_preset(preset=preset, genres_dir=genres_dir, required=True)
    else:
        preset = legality.preset(str(brief["occasion"]))
        pf = _load_preset(preset=preset, genres_dir=genres_dir, required=False)

    # Occasion: explicit flag > preset file's declared occasion. The genre file
    # is the source of truth for a preset whose name differs from its occasion
    # (e.g. `fortspinnung` -> occasion prelude).
    occasion: str = str(brief.get("occasion") or pf.get("occasion") or "").strip()
    assert occasion, (
        f"could not determine the occasion for preset {preset!r}: neither the "
        f"brief nor {preset}.genre.yaml declares `occasion`"
    )

    # Form: explicit > preset file > the occasion's default (ruling S9.3).
    form: str = str(
        brief.get("form") or pf.get("form") or legality.default_form(occasion)
    )
    legal_forms: list[str] = legality.legal_forms(occasion)
    assert form in legal_forms, (
        f"occasion {occasion!r} cannot take Form {form!r}. Legal Forms for "
        f"{occasion!r}: {legal_forms} (legality matrix {LEGALITY_PATH.name})."
    )

    idiom: str | None = _resolve_idiom(
        brief=brief, pf=pf, occasion=occasion, form=form, legality=legality,
    )
    return ResolvedVectors(preset=preset, occasion=occasion, form=form, idiom=idiom)


def _resolve_idiom(
    *, brief: dict, pf: dict, occasion: str, form: str, legality: Legality,
) -> str | None:
    """Pin the idiom: explicit > preset file > occasion default > seed-draw from
    the Form's legal set. Throws if the pinned idiom is unknown or illegal for
    the Form; a Form with an empty legal set (assembly) takes no idiom."""
    legal_idioms: list[str] = legality.legal_idioms(form)
    explicit: str | None = brief.get("idiom") or pf.get("idiom") or legality.default_idiom(occasion)

    if not legal_idioms:
        assert explicit is None, (
            f"Form {form!r} takes no idiom (it is a container), but idiom "
            f"{explicit!r} was requested"
        )
        return None

    if explicit is not None:
        assert explicit in VALID_IDIOMS, (
            f"unknown idiom {explicit!r}; known idioms: {sorted(VALID_IDIOMS)}"
        )
        assert explicit in legal_idioms, (
            f"idiom {explicit!r} is illegal for Form {form!r}. Legal idioms for "
            f"{form!r}: {sorted(legal_idioms)} (legality matrix {LEGALITY_PATH.name})."
        )
        return explicit

    # Seed-draw (A005): deterministic per seed, replayed in the executor.
    seed: int = int(brief.get("seed", 42))
    return Random(seed + _SEED_IDIOM_SALT).choice(sorted(legal_idioms))
