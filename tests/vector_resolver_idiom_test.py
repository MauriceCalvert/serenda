"""The Idiom axis on a Form that admits none (#0306).

`device_schedule` owns its surface below the axis -- the device ISA stamps a figure
family on every span -- so it admits no idiom, exactly as the `assembly` container
does. Two behaviours follow, and they are deliberately DIFFERENT:

  * a REQUEST (the brief's `--idiom`, or the genre preset file's `idiom:` key) names
    the idiom for this piece, so on such a Form it is refused, loudly;
  * an occasion's `default_idiom` is INHERITED and Form-blind -- `invention` defaults
    to `dialogue` for its imitative Form and is legal on `device_schedule` too -- so
    there it simply drops.

The counter-fixtures are the two ways this can regress: refusing the inherited
default (which would make the invention uncomposable), and silently accepting the
request (which is the inert axis #0306 closed).

A RETIRED idiom (#0375, operator ruling 2026-09-15: the seven no live Form admitted, six since
`arioso` returned on the sectional Form 2026-10-08) is
refused with its reason wherever it is requested -- an inline --idiom above all -- never
reported as a bare unknown name and never resolved.
"""
from pathlib import Path

import pytest

from brief.legality_matrix import Legality
from brief.vector_resolver import _RETIRED_IDIOMS, resolve_vectors
from common.constants import _ROOT, VALID_IDIOMS

# A synthetic matrix, not the shipped one: the point under test is the RULE, and a
# test reading data/taxonomy/legality.yaml would pass or fail on today's rosters.
_IDIOMLESS_FORM: str = "surface_owned_elsewhere"
_IDIOM_FORM: str = "surface_on_the_axis"


def _legality() -> Legality:
    return Legality(
        occasions={
            # Inherits a default_idiom, yet is legal on BOTH Forms -- the invention's shape.
            "twoformed": {
                "group": "imitative", "default_form": _IDIOM_FORM,
                "legal_forms": [_IDIOM_FORM, _IDIOMLESS_FORM],
                "default_idiom": "dialogue",
            },
            # Inherits nothing -- the prelude's shape.
            "plain": {
                "group": "free", "default_form": _IDIOMLESS_FORM,
                "legal_forms": [_IDIOMLESS_FORM],
            },
        },
        forms={
            _IDIOM_FORM: {"legal_idioms": ["dialogue"]},
            _IDIOMLESS_FORM: {"legal_idioms": []},
        },
    )


def _resolve(brief: dict, genres_dir: Path):
    return resolve_vectors(brief=brief, genres_dir=genres_dir, legality=_legality())


class CheckAFormThatAdmitsNoIdiom:
    def check_an_inherited_occasion_default_drops(self, tmp_path: Path) -> None:
        """`twoformed` defaults to `dialogue`, but not on the Form that takes none."""
        got = _resolve({"occasion": "twoformed", "form": _IDIOMLESS_FORM}, tmp_path)
        assert got.idiom is None, (
            "an occasion default is Form-blind; it must drop where the Form admits "
            f"no idiom, not survive as {got.idiom!r}"
        )

    def check_the_same_default_still_applies_on_the_form_that_takes_one(
        self, tmp_path: Path,
    ) -> None:
        """The counter-fixture: dropping it everywhere would be the other bug."""
        got = _resolve({"occasion": "twoformed", "form": _IDIOM_FORM}, tmp_path)
        assert got.idiom == "dialogue"

    def check_an_idiom_requested_in_the_brief_is_refused(self, tmp_path: Path) -> None:
        """MUST REJECT: `--idiom X` on such a Form asked for something unreachable."""
        with pytest.raises(AssertionError) as excinfo:
            _resolve(
                {"occasion": "plain", "form": _IDIOMLESS_FORM, "idiom": "dialogue"},
                tmp_path,
            )
        message = str(excinfo.value)
        assert "takes no idiom" in message and "dialogue" in message, message

    def check_an_idiom_declared_by_the_preset_file_is_refused(
        self, tmp_path: Path,
    ) -> None:
        """MUST REJECT: the genre YAML is a request too -- this is the exact state
        `prelude.yaml` was in, declaring `idiom: broken_chord` over a piece whose
        every span was stamped `spun_dialogue` or `pedal`."""
        (tmp_path / "plain.yaml").write_text(
            f"occasion: plain\nform: {_IDIOMLESS_FORM}\nidiom: dialogue\n",
            encoding="utf-8",
        )
        with pytest.raises(AssertionError) as excinfo:
            _resolve({"genre": "plain"}, tmp_path)
        assert "takes no idiom" in str(excinfo.value), excinfo.value

    def check_no_idiom_anywhere_resolves_clean(self, tmp_path: Path) -> None:
        (tmp_path / "plain.yaml").write_text(
            f"occasion: plain\nform: {_IDIOMLESS_FORM}\n", encoding="utf-8",
        )
        got = _resolve({"genre": "plain"}, tmp_path)
        assert (got.occasion, got.form, got.idiom) == ("plain", _IDIOMLESS_FORM, None)


class CheckARetiredIdiom:
    @pytest.mark.parametrize("idiom", sorted(_RETIRED_IDIOMS))
    def check_an_inline_retired_idiom_is_refused_with_its_reason(
        self, idiom: str, tmp_path: Path,
    ) -> None:
        """MUST REJECT x7: `--idiom <retired>` on a Form that takes idioms is refused naming the idiom
        AND where it went -- not the generic unknown-idiom message, and not silently resolved."""
        with pytest.raises(AssertionError) as excinfo:
            _resolve({"occasion": "twoformed", "form": _IDIOM_FORM, "idiom": idiom}, tmp_path)
        message = str(excinfo.value)
        assert f"idiom {idiom!r} is RETIRED" in message, message
        assert _RETIRED_IDIOMS[idiom] in message, message

    def check_the_shipped_invention_refuses_a_retired_idiom(self) -> None:
        """MUST REJECT on the shipped matrix and preset: `--genre invention --idiom fortspinnung`."""
        with pytest.raises(AssertionError, match="'fortspinnung' is RETIRED"):
            resolve_vectors(
                brief={"genre": "invention", "idiom": "fortspinnung"},
                genres_dir=_ROOT / "data" / "genres",
            )

    def check_no_retired_idiom_is_still_valid(self) -> None:
        """CONTROL: a retired idiom cannot also be vocabulary, or the refusal would shadow a live one."""
        assert _RETIRED_IDIOMS, "no retired idioms -- the refusal fixtures above test nothing"
        assert not set(_RETIRED_IDIOMS) & VALID_IDIOMS, sorted(set(_RETIRED_IDIOMS) & VALID_IDIOMS)
