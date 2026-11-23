"""The Occasion x Form x Idiom legality matrix (data/taxonomy/legality.yaml, A003).

The matrix is DATA, never an `if` chain: which Forms an occasion may take, which
idioms a Form admits, and each occasion's defaults all live in YAML so adding one
stays a YAML edit (A003; genre_taxonomy.md S3). This module owns loading it, validating
it defensively (external data is faulty until proven otherwise), and answering
questions about it. It does NOT resolve anything -- turning a raw brief into a
pinned triple is `vector_resolver.py`, which reads the matrix through here.

Split out of `vector_resolver.py` on 2026-08-16: that module had grown to 93
statements against M008's cap of 80 by holding both ideas, and the seam between
"what the matrix says" and "what this brief resolves to" is where it wanted to
come apart. A Form's roster may legitimately be EMPTY -- `assembly` is a container
over movements and `device_schedule` owns its surface below the axis (#0306) -- so
`legal_idioms` returning `[]` is an answer, not a missing entry.
"""

from dataclasses import dataclass
from pathlib import Path

import yaml

from common.constants import (
    LEGALITY_PATH,
    VALID_IDIOMS,
    VALID_OCCASION_GROUPS,
)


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

    def idiom_choices(self, occasion: str, form: str) -> list[str]:
        entry = self._occasion(occasion)
        legal = self.legal_idioms(form)
        if form != entry["default_form"] or "draw_idioms" not in entry:
            return legal
        palette = entry["draw_idioms"]
        assert isinstance(palette, list) and palette and all(idiom in legal for idiom in palette), (
            f"{LEGALITY_PATH.name}: {occasion} draw_idioms must list idioms admitted by {form}: {legal}")
        assert len(set(palette)) == len(palette), f"{LEGALITY_PATH.name}: duplicate {occasion} draw idioms"
        assert "default_idiom" not in entry, f"{LEGALITY_PATH.name}: {occasion} has both a pinned and drawn default"
        return list(palette)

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
            f"legal_forms) once its data/genres/ preset exists. The occasions retired "
            f"2026-09-15 (#0375) are listed in that file's header, with how to restore one."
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
