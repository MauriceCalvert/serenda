"""Tests for `planner.tempo_terms` -- the tempo-word table as data (data/rhetoric/tempo_terms.yaml).

The shipped file must load, its words must be the closed set the resolver validates against, and the slow
end must carry the ear-set values (operator 2026-09-17). Every malformed shape the loader guards is a fixture
it must REJECT: the file is external data.
"""
from pathlib import Path

import pytest
import yaml

from planner.tempo_terms import load_tempo_terms, tempo_term_names

_VALID: dict = {
    "reference_notes_per_quarter": 2,
    "reference_notes_per_compound_beat": 6,
    "terms": {"Grave": 54, "Andante": 84, "Allegro": 132},
    "alla_breve_floor": {"half_bpm": 32, "term": "Andante"},
}


def _write(tmp_path: Path, data: object) -> Path:
    path = tmp_path / "tempo_terms.yaml"
    path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")
    return path


def check_the_shipped_table_loads_slowest_first_with_the_ear_set_slow_end() -> None:
    table = load_tempo_terms()
    assert [w for w, _b in table.words][:5] == ["Grave", "Largo", "Larghetto", "Adagio", "Andante"]
    assert (table.bpm("Grave"), table.bpm("Largo"), table.bpm("Larghetto"), table.bpm("Adagio")) == (
        54, 60, 67, 75), "the operator's Grave (dotted quarter 36) and the equal-ratio steps to Andante"
    assert table.bpm("Andante") == 84 and table.alla_breve_term == "Andante"
    assert "Presto" in tempo_term_names() and "Sprightly" not in tempo_term_names()


def check_a_valid_fixture_loads(tmp_path: Path) -> None:
    table = load_tempo_terms(_write(tmp_path, _VALID))
    assert table.words == (("Grave", 54), ("Andante", 84), ("Allegro", 132))
    assert table.reference_notes_per_quarter == 2.0
    assert table.reference_notes_per_compound_beat == 6.0
    assert table.alla_breve_half_bpm == 32


@pytest.mark.parametrize("broken, match", [
    ({**_VALID, "terms": {"Andante": 84, "Grave": 54}}, "slowest first"),
    ({**_VALID, "terms": {"Grave": 54, "Andante": 54}}, "slowest first"),
    ({**_VALID, "terms": {"Grave": 54.5, "Andante": 84}}, "positive integer"),
    ({**_VALID, "terms": {"Grave": 0, "Andante": 84}}, "positive integer"),
    ({**_VALID, "reference_notes_per_quarter": 0}, "reference_notes_per_quarter"),
    ({**_VALID, "reference_notes_per_compound_beat": 0}, "reference_notes_per_compound_beat"),
    ({**_VALID, "alla_breve_floor": {"half_bpm": 32, "term": "Vivace"}}, "alla_breve_floor"),
    ({**_VALID, "alla_breve_floor": {"half_bpm": 32}}, "alla_breve_floor"),
    ({**_VALID, "tempo_bpm": 96}, "exactly the keys"),
    ({k: v for k, v in _VALID.items() if k != "terms"}, "exactly the keys"),
])
def check_a_malformed_table_is_refused(tmp_path: Path, broken: dict, match: str) -> None:
    """REJECT each malformed shape, naming what to fix."""
    with pytest.raises(AssertionError, match=match):
        load_tempo_terms(_write(tmp_path, broken))
