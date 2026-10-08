"""A DCML Scarlatti source names its Kirkpatrick identity (dcml_programme.md S7): `dcml_k001_01.mid`.

Falsifiers first (E007): a K name outside the DCML family, and a DCML name that is neither the bwv
nor the K style, must be REFUSED -- the K catalogue exists in this corpus only through the DCML
transcription, so a played file can never claim it.
"""
from __future__ import annotations

import pytest

from corpus.tools.canonical.source_names import MovementRules, parse_source_name

_RULES = MovementRules(letter_series=frozenset(), word_ordinals=(), multi_movement_titles=(),
                       marker_junk=(), marker_terminator=(), confidence={"letter_series": 1.0,
                       "filename_suffix": 1.0}, label_kinds=(), max_label_windows=96)


def check_a_dcml_k_name_parses_as_its_kirkpatrick_identity() -> None:
    name = parse_source_name("x/dcml_k096_01.mid", rules=_RULES)
    assert (name.catalog, name.number, name.letter, name.ordinal) == ("K", "96", "", 1)


def check_a_dcml_bwv_name_still_parses_as_bwv() -> None:
    name = parse_source_name("x/dcml_bwv0806_09.mid", rules=_RULES)
    assert (name.catalog, name.number, name.ordinal) == ("BWV", "806", 9)


@pytest.mark.parametrize("path", ["x/dcml_kk1_01.mid", "x/dcml_sonata.mid", "x/dcml_k1.mid"])
def check_a_dcml_name_of_no_known_style_is_refused(path: str) -> None:
    with pytest.raises(AssertionError):
        parse_source_name(path, rules=_RULES)


def check_a_k_name_outside_the_dcml_family_claims_no_kirkpatrick_identity() -> None:
    assert parse_source_name("x/k096_01.mid", rules=_RULES).catalog != "K"
