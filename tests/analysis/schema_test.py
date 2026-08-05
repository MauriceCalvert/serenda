"""Falsifiable tests for the output contract (analysis_harness.md move D).

Reduced 2026-07-28: the round-trip and reject-fixture checks loaded the committed Telemann
dossier JSONs, which were deleted with the corpus that produced them. Only the check that
needs no fixture survived. The fixtures below are SYNTHETIC, which is what that note asked
for -- a test whose fixture is a build artefact dies with that artefact.

What they hold is the #0277 shape: a result carries `coverage` and NOT `profiles`. Both
halves matter and they fail differently. A result without coverage cannot say it read 15 of
96 movements, so a sampled analysis reads as a complete one. A result still carrying
profiles is one whose per-movement payload came back through the caller by value, which is
the defect itself -- and it passes every other check in the tree, because it is a superset
of a valid result.
"""
from __future__ import annotations

from dataclasses import asdict

import pytest

from analysis.contract.contract_schema import load

_COVERAGE = {"roster": 96, "profiled": 15}
_VOCAB = [{"lens": "head_gesture", "summary": "s",
           "classes": [{"name": "c", "description": "d", "evidence": [1],
                        "plagiarism_note": "generic"}]}]
_FORM_VOCAB = [{"lens": "section_grammar", "summary": "s",
                "classes": [{"name": "c", "description": "d", "evidence": [1],
                             "note": "generic"}]}]
_PICK = {"archetype": "a", "why_distinct": "w", "home_key": "C", "mode": "major",
         "metre": "4/4", "tempo": 96, "exemplars": [1], "model_hint": "figuration"}


def _opening() -> dict:
    return {
        "coverage": dict(_COVERAGE),
        "taxonomy": {"archetypes": [{"name": "a", "defining_traits": ["t"], "members": [1],
                                     "exemplars": [1], "contrast_axis": "x"}],
                     "three_picks": [dict(_PICK), dict(_PICK), dict(_PICK)],
                     "rationale": "r"},
        "vocab": _VOCAB,
        "reuse": {"picks": [{"archetype": "a", "composition_model": "figuration",
                             "idioms": ["i"], "reused_verbatim": ["v"],
                             "minimal_new_code": "yaml", "sloc_estimate": 40,
                             "risks": "none"}],
                  "shared_notes": "n"},
        "verds": [{"archetype": "a", "verdict": "CONFIRMED", "evidence": "e",
                   "correction": ""}],
    }


def _form() -> dict:
    return {
        "coverage": dict(_COVERAGE),
        "taxonomy": {"form_types": [{"name": "binary", "traits": ["t"], "members": [1],
                                     "exemplars": [1]}],
                     "dominant_pattern": "p", "section_count_stats": "s", "rationale": "r"},
        "vocab": _FORM_VOCAB,
        "verds": [{"claim": "c", "verdict": "PARTIAL", "evidence": "e", "correction": ""}],
    }


_MAKE = {"opening": _opening, "form": _form}


def check_unknown_kind_throws() -> None:
    with pytest.raises(AssertionError):
        load("bogus", {})


class CheckAValidResultLoads:

    @pytest.mark.parametrize("kind", sorted(_MAKE))
    def check_it_round_trips_losslessly(self, kind: str) -> None:
        """Every field the workflow returns survives into the dataclass and back out. A
        lossy contract silently drops what a dossier then cannot render."""
        data = _MAKE[kind]()
        assert asdict(load(kind, data)) == data

    @pytest.mark.parametrize("kind", sorted(_MAKE))
    def check_coverage_states_what_was_read(self, kind: str) -> None:
        loaded = load(kind, _MAKE[kind]())
        assert (loaded.coverage.roster, loaded.coverage.profiled) == (96, 15)


class CheckADriftedResultIsRefused:

    @pytest.mark.parametrize("kind", sorted(_MAKE))
    def check_a_result_without_coverage_is_refused(self, kind: str) -> None:
        """A pre-#0277 result, and the reason this is a REJECT rather than a default: a
        missing coverage block defaulted to "complete" would report a 15-movement sample as
        an analysis of all 96, which is exactly the claim the block exists to bound."""
        data = _MAKE[kind]()
        data.pop("coverage")
        with pytest.raises(AssertionError, match="coverage"):
            load(kind, data)

    @pytest.mark.parametrize("kind", sorted(_MAKE))
    def check_half_a_coverage_block_is_refused(self, kind: str) -> None:
        data = _MAKE[kind]()
        data["coverage"].pop("profiled")
        with pytest.raises(AssertionError, match="profiled"):
            load(kind, data)

    @pytest.mark.parametrize("kind", sorted(_MAKE))
    def check_a_missing_taxonomy_field_is_refused(self, kind: str) -> None:
        data = _MAKE[kind]()
        data["taxonomy"].pop("rationale")
        with pytest.raises(AssertionError, match="rationale"):
            load(kind, data)

    def check_a_form_result_offered_as_an_opening_is_refused(self) -> None:
        """The two families share section NAMES and not fields, so the discriminator is the
        kind and it must actually discriminate."""
        with pytest.raises(AssertionError):
            load("opening", _form())

    @pytest.mark.parametrize("kind", sorted(_MAKE))
    def check_a_scalar_where_an_object_belongs_is_refused(self, kind: str) -> None:
        data = _MAKE[kind]()
        data["coverage"] = 15
        with pytest.raises(AssertionError, match="expected an object"):
            load(kind, data)
