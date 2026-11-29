"""Falsifiable checks for the interior-cadence artefact's shape.

One invariant is load-bearing outside this package: a reader finds the raw aggregate by
looking for EXACTLY ONE top-level line named `per_piece_count:`, `type_distribution:` or
`confirmed_area:` (`tools/research/mine_cello_prelude_arc._yaml_blocks`). The cleaned aggregate
repeats those names one level down, so they must stay indented -- a second top-level line
with any of them would break that reader silently.

The other is M010: a tool's output never names a genre. The emitter is slice-neutral, and
the word "prelude" must not appear in a document mined from the inventions.
"""
from __future__ import annotations

import yaml

from analysis.harmony.cadence_mine import aggregate
from analysis.harmony.cadence_mine_report import out_name, render
from analysis.io.corpus_provenance import CorpusStamp

_STAMP = CorpusStamp(schema="canonical", db_label="canonical.db",
                     derivations=("load@2.0.0@2026-09-17T15:23:02",))
_RAW = [("BWV 772", [(9, "PAC", 5, "V"), (18, "IAC", 4, "vi")]), ("BWV 773", [])]
_CLEAN = [("BWV 772", [(9, "PAC", 5, "V")]), ("BWV 773", [])]
_TOP_BLOCKS = ("per_piece_count", "type_distribution", "confirmed_area")


def _document() -> str:
    result = {"stamp": _STAMP, "slice_name": "inventions", "n_works": 15,
              "per_movement": _RAW, "cleaned_per_movement": _CLEAN, "skipped": [],
              "confidence_floor": 0.5,
              "regenerate": "python tools/research/mine_interior_cadence.py --slice inventions"}
    return render(result=result, agg=aggregate(per_movement=_RAW),
                  cleaned={"agg": aggregate(per_movement=_CLEAN),
                           "hygiene": {"dropped_duplicate": 0, "dropped_spacing": 0,
                                       "dropped_near_entry": 1, "dropped_in_sequence": 0},
                           "by_station": {"middle": {"PAC": 1}},
                           "per_movement": _CLEAN})


def check_exactly_one_top_level_line_carries_each_named_block() -> None:
    lines = _document().splitlines()
    for name in _TOP_BLOCKS:
        starts = [line for line in lines if line.startswith(f"{name}:")]
        assert len(starts) == 1, (name, starts)


def check_the_cleaned_aggregate_repeats_those_names_indented() -> None:
    lines = _document().splitlines()
    for name in _TOP_BLOCKS:
        assert any(line.startswith(f"  {name}:") for line in lines), name


def check_the_document_reads_back_as_yaml_with_both_series() -> None:
    doc = yaml.safe_load(_document())
    assert doc["raw"]["BWV 772"] == [[9, "PAC", 5, "V"], [18, "IAC", 4, "vi"]]
    assert doc["cleaned"]["per_work"]["BWV 772"] == [[9, "PAC", 5, "V"]]
    assert doc["cleaned"]["hygiene"]["dropped_near_entry"] == 1
    assert doc["cleaned"]["by_station"]["middle"] == {"PAC": 1}
    assert doc["population"]["raw_interior_cadences"] == 2
    assert doc["population"]["cleaned_interior_cadences"] == 1


def check_a_movement_with_no_interior_cadence_is_kept_as_an_empty_list() -> None:
    """The real datum: the piece Bach did NOT punctuate interiorly."""
    assert yaml.safe_load(_document())["raw"]["BWV 773"] == []


def check_the_emitter_names_no_genre() -> None:
    text = _document().lower()
    for word in ("prelude", "invention", "duetto", "sinfonia"):
        assert word not in text.replace("inventions", ""), word


def check_the_output_name_has_one_home() -> None:
    assert out_name() == "interior_cadence.yaml"
