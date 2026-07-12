"""Falsifiable tests for the Occasion/Form/Idiom vector resolver.

genre_taxonomy.md Phase 0 mandates: the legality resolver MUST reject
(fugue, figuration), (minuet, variation), an unknown idiom, and an idiom illegal
for its form -- a resolver that never throws proves nothing (CLAUDE.md: a
validator ships with fixtures it must reject). These also pin the positive
behaviour: a genre preset expands to its triple, an omitted Form is inferred from
the occasion's default, and an omitted Idiom is seed-drawn deterministically.
"""

from pathlib import Path

import pytest

from brief.vector_resolver import load_legality, resolve_vectors
from common.constants import VALID_IDIOMS

_GENRES_DIR: Path = Path(__file__).resolve().parent.parent / "data" / "genres"


def _resolve(brief: dict):
    return resolve_vectors(brief=brief, genres_dir=_GENRES_DIR)


# --------------------------------------------------------------------------- #
# Rejections (each with a fixture the resolver must refuse)
# --------------------------------------------------------------------------- #
def check_rejects_illegal_occasion_form_pair_fugue_figuration() -> None:
    with pytest.raises(AssertionError, match="cannot take Form"):
        _resolve({"occasion": "fugue", "form": "figuration", "seed": 42})


def check_rejects_illegal_occasion_form_pair_minuet_variation() -> None:
    with pytest.raises(AssertionError, match="cannot take Form"):
        _resolve({"occasion": "minuet", "form": "variation", "seed": 42})


def check_rejects_unknown_idiom() -> None:
    with pytest.raises(AssertionError, match="unknown idiom"):
        _resolve({"occasion": "prelude", "idiom": "noodle", "seed": 42})


def check_rejects_idiom_illegal_for_form() -> None:
    # chromatic is not a legal idiom on the sectional Form (a prelude may take
    # sectional, but sectional admits only fortspinnung/scalar/chordal/pedal/bariolage).
    with pytest.raises(AssertionError, match="illegal for Form"):
        _resolve({"occasion": "prelude", "form": "sectional",
                  "idiom": "chromatic", "seed": 42})


def check_rejects_unknown_occasion() -> None:
    with pytest.raises(AssertionError, match="Unknown occasion"):
        _resolve({"occasion": "sonata", "seed": 42})


def check_rejects_neither_genre_nor_occasion() -> None:
    with pytest.raises(AssertionError, match="brief must contain genre"):
        _resolve({"seed": 42})


# --------------------------------------------------------------------------- #
# Positive behaviour (expansion, inference, seed-draw)
# --------------------------------------------------------------------------- #
def check_genre_preset_expands_to_triple() -> None:
    v = _resolve({"genre": "prelude", "seed": 42})
    assert (v.preset, v.occasion, v.form, v.idiom) == (
        "prelude", "prelude", "figuration", "broken_chord")


def check_fortspinnung_genre_is_prelude_figuration_fortspinnung() -> None:
    # The load-bearing migration: fortspinnung is an idiom on the figuration Form.
    v = _resolve({"genre": "fortspinnung", "seed": 42})
    assert (v.occasion, v.form, v.idiom) == ("prelude", "figuration", "fortspinnung")


def check_form_inferred_from_occasion_default() -> None:
    # --occasion prelude with no --form infers the occasion's default (figuration).
    v = _resolve({"occasion": "prelude", "seed": 42})
    assert v.form == "figuration"


def check_omitted_idiom_is_seed_drawn_from_legal_set() -> None:
    # chaconne pins no idiom; the resolver seed-draws from the variation Form's
    # legal set. Deterministic (same seed -> same draw) and always legal.
    legality = load_legality()
    legal = set(legality.legal_idioms("variation"))
    a = _resolve({"genre": "chaconne", "seed": 42})
    b = _resolve({"genre": "chaconne", "seed": 42})
    assert a.idiom == b.idiom, "seed-draw must be deterministic per seed"
    assert a.idiom in legal, "the drawn idiom must be legal for the Form"
    assert a.idiom in VALID_IDIOMS


def check_explicit_form_overrides_preset_default() -> None:
    # An explicit --idiom overrides the preset's pinned idiom (last writer wins).
    v = _resolve({"genre": "prelude", "idiom": "chromatic", "seed": 42})
    assert v.idiom == "chromatic"


def check_unknown_genre_preset_is_file_not_found() -> None:
    with pytest.raises(FileNotFoundError):
        _resolve({"genre": "nonexistent_preset", "seed": 42})
