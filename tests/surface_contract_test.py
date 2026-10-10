"""Falsifiable fixtures for the surface algebra's construction contracts + recipe loader (S6/S2).

A validator that never rejects proves nothing (E007), so each construction contract ships a fixture it
MUST reject: an out-of-band melody note, a non-chord-tone accompaniment tone. The recipe loader ships
its own reject fixtures (a non-mapping, an undeclared key (#0397), a missing family). The dotted_compound
rhythm ships the bar-fill and lilt-present positives plus a simple-metre reject.
"""
from fractions import Fraction

import pytest

from surface.surface_contract import assert_accompaniment_chord_tones, assert_lead_in_band
from surface.surface_recipe import surface_recipe_from_block
from surface.surface_rhythm import dotted_compound
from surface.surface_types import SurfaceRecipe

from tests.surface_fixtures import (
    SICILIANO_BL, SICILIANO_METRE, melisma_plan, melody_led_spec, minimal_frame,
)
from common.domain import HarmonicGrid, HarmonicSlot


def _tonic_c_grid() -> HarmonicGrid:
    return HarmonicGrid(slots=(HarmonicSlot(
        start=Fraction(0), end=Fraction(4), local_key="C", function="T", numeral="I", root_pc=0,
        chord_pcs=frozenset({0, 4, 7}), raised_natural_pcs=frozenset(), is_dominant_prep=False,
    ),))


# ---- lead-in-band contract (positive + reject) ------------------------------------------

def check_lead_in_band_passes_for_a_singing_note() -> None:
    frame = minimal_frame(mel_low=60, mel_high=84)
    assert_lead_in_band(lead=[(Fraction(0), Fraction(1, 4), 72, 1)], frame=frame)   # C5, in band


def check_lead_out_of_band_is_rejected() -> None:
    frame = minimal_frame(mel_low=60, mel_high=84)
    with pytest.raises(AssertionError):
        assert_lead_in_band(lead=[(Fraction(0), Fraction(1, 4), 96, 1)], frame=frame)   # C7, above band


# ---- accompaniment-chord-tone contract (positive + reject) ------------------------------

def check_accompaniment_chord_tone_passes() -> None:
    assert_accompaniment_chord_tones(
        lower={1: [(Fraction(0), Fraction(1, 4), 67, 5)]}, grid=_tonic_c_grid(),   # G, a C-triad tone
    )


def check_accompaniment_non_chord_tone_is_rejected() -> None:
    with pytest.raises(AssertionError):
        assert_accompaniment_chord_tones(
            lower={1: [(Fraction(0), Fraction(1, 4), 62, 2)]}, grid=_tonic_c_grid(),   # D, not a C-triad tone
        )


# ---- recipe loader (positive + rejects) -------------------------------------------------

_VALID_BLOCK: dict = {
    "register": "keyboard_4voice", "rhythm": "dotted_compound", "deployment": "voice_led_cantabile",
    "accompaniment": "pulsing_triad", "voicing": "voice_led_veto", "grip": "none",
}


# The label the resolver passes: the genre file the merged dict came from, and its brief.
_SOURCE: str = "fixture.yaml or its brief"


def check_surface_recipe_loads_a_valid_block() -> None:
    recipe = surface_recipe_from_block(block=_VALID_BLOCK, source=_SOURCE)
    assert isinstance(recipe, SurfaceRecipe) and recipe.rhythm == "dotted_compound"


def check_surface_recipe_none_passes_through() -> None:
    # a genre without a surface block keeps bespoke
    assert surface_recipe_from_block(block=None, source=_SOURCE) is None


def check_surface_recipe_rejects_a_non_mapping() -> None:
    with pytest.raises(AssertionError):
        # a bare string is not a family mapping
        surface_recipe_from_block(block="dotted_compound", source=_SOURCE)


def check_surface_recipe_rejects_an_extra_undeclared_key() -> None:
    """REJECT (#0397): the five families plus a misspelt `voicng` -- a key no reader reads. The refusal
    names the file, the block, the key and the legal set."""
    with pytest.raises(AssertionError) as excinfo:
        surface_recipe_from_block(block={**_VALID_BLOCK, "voicng": "voice_led_veto"}, source=_SOURCE)
    message: str = str(excinfo.value)
    assert _SOURCE in message and "`surface:` block" in message, message
    assert "['voicng']" in message and "'voicing'" in message, message


def check_surface_recipe_names_a_misspelt_family_not_a_missing_one() -> None:
    """REJECT (#0397): `voicng` in place of `voicing` is reported as the undeclared key it is, before the
    missing-family check could hide the typo behind "missing ['voicing']"."""
    block: dict = {k: v for k, v in _VALID_BLOCK.items() if k != "voicing"} | {"voicng": "voice_led_veto"}
    with pytest.raises(AssertionError, match=r"undeclared key\(s\) \['voicng'\]"):
        surface_recipe_from_block(block=block, source=_SOURCE)


def check_surface_recipe_rejects_a_missing_family() -> None:
    with pytest.raises(AssertionError):
        # missing the other four families
        surface_recipe_from_block(block={"register": "keyboard_4voice"}, source=_SOURCE)


def check_surface_recipe_rejects_a_non_string_family_value() -> None:
    with pytest.raises(AssertionError, match="non-empty string"):
        # a family value must be a string
        surface_recipe_from_block(block={**_VALID_BLOCK, "rhythm": 123}, source=_SOURCE)


def check_surface_recipe_rejects_an_empty_family_value() -> None:
    with pytest.raises(AssertionError, match="non-empty string"):
        # a family value must be non-empty
        surface_recipe_from_block(block={**_VALID_BLOCK, "voicing": ""}, source=_SOURCE)


# ---- dotted_compound rhythm (positive + reject) -----------------------------------------

def check_dotted_compound_cells_fill_each_bar() -> None:
    spec = melody_led_spec(bars=8, plan=melisma_plan(bars=8))
    cells = dotted_compound(span=spec, frame=None, metre=SICILIANO_METRE, bl=SICILIANO_BL)
    assert all(sum(cell, Fraction(0)) == SICILIANO_BL for cell in cells)


def check_dotted_compound_carries_the_siciliano_lilt() -> None:
    spec = melody_led_spec(bars=8, plan=melisma_plan(bars=8))
    cells = dotted_compound(span=spec, frame=None, metre=SICILIANO_METRE, bl=SICILIANO_BL)
    assert any(Fraction(3, 16) in cell for cell in cells)   # the dotted-eighth is the lilt


def check_dotted_compound_rejects_a_simple_metre() -> None:
    spec = melody_led_spec(bars=4, plan=melisma_plan(bars=4))
    with pytest.raises(AssertionError):
        dotted_compound(span=spec, frame=None, metre=(4, 4), bl=Fraction(1))   # not compound-duple
