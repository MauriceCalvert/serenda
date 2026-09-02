"""Fixtures for the unmined-genre refusal gate (T5, #0292).

Four rejects per E007, and the scoping fixture that keeps the gate off the dances. The gate's
whole purpose is that a piece cannot quietly compose on another slice's numbers, so every
fixture here is about something being REFUSED -- except the two that prove the refusal does
not over-reach.
"""
from __future__ import annotations

from pathlib import Path

import pytest

from brief.brief_mined_gate import assert_mined_or_borrowed
from device_schedule.device_schedule_grammar_attribution import (
    GRAMMARS_DIR,
    Attribution,
    describes,
    overlay_path,
    read_attribution,
)

_PRELUDES = "preludes"
_INVENTIONS = "inventions"


class CheckAttributionStamps:
    def check_every_promoted_grammar_names_its_slice_AND_genre(self) -> None:
        """Both conjuncts must be readable, or the criterion cannot be evaluated at all --
        which was the state of the tree before T5: the stamps carried `slice` and no `genre`."""
        for name in (_PRELUDES, _INVENTIONS):
            got = read_attribution(GRAMMARS_DIR / f"{name}.yaml")
            assert got is not None, f"{name}.yaml carries no readable meta: stamp"
            assert got.slice_name and got.genre, got

    def check_the_shared_fallback_is_stamped_as_the_preludes_mine(self) -> None:
        """THE load-bearing datum. Until T5 this file carried no stamp at all, which is why it
        could serve five genres it does not describe without anyone noticing."""
        got = read_attribution(GRAMMARS_DIR / "figure_recipes.yaml")
        assert got is not None, "the shared fallback must say whose numbers it holds"
        assert (got.slice_name, got.genre) == (_PRELUDES, "prelude"), got

    def check_describes_needs_BOTH_slice_and_occasion(self) -> None:
        """It is the OCCASION conjunct the shared fallback cannot satisfy for the other five --
        S5.3b calls that the whole defect, so a slice-only match must not pass."""
        # `Attribution.genre` is named for the YAML key it mirrors (`meta.genre`); that key
        # holds the slice's OCCASION, which is what `describes` compares against.
        stamp = Attribution(slice_name=_PRELUDES, genre="prelude")
        assert describes(stamp, slice_name=_PRELUDES, occasion="prelude")
        assert not describes(stamp, slice_name=_PRELUDES, occasion="minuet"), (
            "matching the slice while the occasion differs is exactly the misattribution")
        assert not describes(None, slice_name=_PRELUDES, occasion="prelude")

    def check_the_conjunct_is_the_OCCASION_not_the_preset_name(self) -> None:
        """The stamp is written by a mine run (`--name preludes --genre prelude`) and names the
        OCCASION of the corpus slice; `brief.genre` is the preset FILENAME (`vector_resolver`
        sets it from `vectors.preset`). The two coincide for every preset whose name is its own
        occasion, which is every genre shipped today -- so this was latent, not wrong.

        It stops coinciding as soon as one occasion carries a SECOND preset, which is the case
        this fixture pins: a prelude-occasion preset under any other name is DESCRIBED by the
        preludes mine, while a dance declaring the same slice still is not."""
        stamp = Attribution(slice_name=_PRELUDES, genre="prelude")
        assert describes(stamp, slice_name=_PRELUDES, occasion="prelude"), (
            "a second preset of the prelude occasion IS described by the preludes mine")
        assert not describes(stamp, slice_name=_PRELUDES, occasion="sarabande"), (
            "widening to the occasion must not admit a dance that declares the prelude slice")


class CheckRefusals:
    def check_vm_genre_with_an_unattributed_overlay_is_REJECTED(self) -> None:
        """REJECT fixture 1: a genre at realizer: vm whose overlay is not its own."""
        with pytest.raises(ValueError, match="not its own"):
            assert_mined_or_borrowed(genre="minuet", occasion="minuet", schedule_type="", realizer="vm",
                                     borrow_mine="")

    def check_the_refusal_names_the_fix_not_just_the_fault(self) -> None:
        """L021: the message must make the fix obvious -- which file to edit, which slices
        exist, and that --borrow-mine is the declared alternative."""
        with pytest.raises(ValueError) as caught:
            assert_mined_or_borrowed(genre="minuet", occasion="minuet", schedule_type="", realizer="vm",
                                     borrow_mine="")
        text = str(caught.value)
        assert "data/genres/minuet.yaml" in text and "--borrow-mine" in text, text
        assert "realizer: legacy" in text, text

    def check_a_genre_whose_overlay_IS_its_own_passes(self) -> None:
        """The prelude's slice grammar is attributed to it, so the gate is silent."""
        assert_mined_or_borrowed(genre="prelude", occasion="prelude", schedule_type=_PRELUDES, realizer="vm",
                                 borrow_mine="")
        assert_mined_or_borrowed(genre="invention", occasion="invention", schedule_type=_INVENTIONS, realizer="vm",
                                 borrow_mine="")


class CheckScoping:
    def check_a_legacy_dance_COMPOSES_and_the_same_dance_at_vm_is_refused(self) -> None:
        """The scoping fixture, and it is load-bearing: the dances are unmined BY DEFINITION
        (D1) and compose on the legacy route. An unscoped check refuses all four and breaks
        invariant 4 at this task's own gate."""
        for dance in ("minuet", "bourree", "sarabande", "hornpipe"):
            assert_mined_or_borrowed(genre=dance, occasion=dance, schedule_type="", realizer="legacy",
                                     borrow_mine="")     # silent: never reaches the VM
            with pytest.raises(ValueError):
                assert_mined_or_borrowed(genre=dance, occasion=dance, schedule_type="", realizer="vm",
                                         borrow_mine="")


class CheckBorrowHatch:
    def check_a_declared_borrow_passes_the_gate(self) -> None:
        """REJECT fixture 3's first half: the hatch composes rather than refusing."""
        assert_mined_or_borrowed(genre="minuet", occasion="minuet", schedule_type="", realizer="vm",
                                 borrow_mine=_PRELUDES)

    def check_the_hatch_names_the_LENDER_not_a_permission(self) -> None:
        """#0292 Q3: `--borrow-mine <slice>` makes the operator state WHOSE numbers, which
        turns a silent default into an assertion. The gate therefore takes a SLICE NAME, and
        the name it is given is what reaches the trace -- a boolean could not carry it."""
        for lender in (_PRELUDES, _INVENTIONS):
            assert_mined_or_borrowed(genre="minuet", occasion="minuet", schedule_type="", realizer="vm",
                                     borrow_mine=lender)
        # The empty string is "no loan", not "a loan from nobody": it must still refuse.
        with pytest.raises(ValueError):
            assert_mined_or_borrowed(genre="minuet", occasion="minuet", schedule_type="", realizer="vm",
                                     borrow_mine="")

    def check_borrow_mine_is_refused_in_a_genre_FILE(self) -> None:
        """REJECT fixture 4: a borrow is a development act, so declaring it in a genre YAML
        must fail -- otherwise the loan becomes permanent by accident, which is today's
        silent-fallback defect with an extra step."""
        from brief.brief_resolver_genre import _load_and_overlay
        genres = Path("tests/fixtures/genres_borrow")
        genres.mkdir(parents=True, exist_ok=True)
        (genres / "borrowed.yaml").write_text(
            "name: borrowed\noccasion: prelude\nform: figuration\nidiom: broken_chord\n"
            "metre: [4, 4]\nvoice_count: 2\nborrow_mine: preludes\n", encoding="utf-8")
        with pytest.raises(AssertionError, match="development act"):
            _load_and_overlay(genres_dir=genres, brief={"genre": "borrowed"})


class CheckOneResolver:
    def check_the_gate_and_the_executor_resolve_the_SAME_overlay(self) -> None:
        """A007: a gate that computed the path differently from the loader could refuse one
        file while another was rendered. Both call `grammar_attribution.overlay_path`."""
        from composition_model.device_schedule_vm_route import _overlay_path
        for schedule_type in ("", _PRELUDES, _INVENTIONS):
            assert _overlay_path(schedule_type=schedule_type) == overlay_path(
                schedule_type=schedule_type)
