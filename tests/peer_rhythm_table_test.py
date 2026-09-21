"""The peer-rhythm loader (`planner.peer_rhythm_table`): every field it validates, and one
malformed artefact per rule that it MUST reject.

A validator only earns trust from the rejections: a loader that never throws proves nothing,
so each `check_rejects_*` pairs a targeted corruption of an otherwise-valid artefact with the
assertion that the load fails on it. `check_valid_table_loads` and `check_shipped_artefact_loads`
are the other half -- the clean fixture and the real mined file must both pass, or the rejects
are only proving the loader is broken.
"""
from copy import deepcopy
from pathlib import Path

import pytest
import yaml

from common.constants import HULL_MIN_POPULATION
from planner.peer_rhythm_table import load_peer_rhythm_table

# A structurally-valid corpus stamp (exactly the three keys parse_corpus_stamp demands).
_STAMP: dict = {
    "schema": "canonical", "db_label": "canonical.db",
    "derivations": ["load@2.0.0@2026-08-03T17:58:17"],
}
# The shipped artefact: the clean fixture is synthetic, but the real mined file must load too.
# It is the STAGED mine output (peer_rhythm_source reads this, like quality_source; promotion
# into data/grammars/device_schedule/ is the post-audition act).
_ARTEFACT: Path = (
    Path(__file__).resolve().parents[1]
    / "data" / "mined" / "_corpus" / "peer_rhythm.yaml"
)


def _valid_raw() -> dict:
    """A minimal artefact that satisfies every rule: HULL_MIN_POPULATION density rows across
    two works, and two metre profiles whose rate lengths match their signatures."""
    densities = [
        {"catalog_number": "846" if i % 2 else "847", "ordinal": i, "metre": "4/4",
         "bars": 20, "density": 0.6, "equal_rate": 0.1,
         # The position CURVE is mandatory since the mine began emitting it: a row without
         # one predates that mine, and the loader refuses it rather than read the absence
         # as "no shape". Rising here so the fixture also satisfies `rising_shapes`.
         "curve": [0.4, 0.4, 0.5, 0.5, 0.7, 0.7, 0.9, 0.9]}
        for i in range(HULL_MIN_POPULATION + 4)
    ]
    return {
        "meta": {"corpus": deepcopy(_STAMP)},
        "density_population": densities,
        "metre_profiles": {
            "4/4": {"slots": 16, "bars": 3000, "rates": [0.5] * 16},
            "3/8": {"slots": 6, "bars": 2000, "rates": [0.8, 0.2, 0.6, 0.2, 0.7, 0.15]},
        },
    }


def _write(tmp_path: Path, raw: dict) -> Path:
    path = tmp_path / "peer_rhythm.yaml"
    path.write_text(yaml.safe_dump(raw), encoding="utf-8")
    return path


def check_valid_table_loads(tmp_path):
    table = load_peer_rhythm_table(path=_write(tmp_path, _valid_raw()))
    assert len(table.densities) == HULL_MIN_POPULATION + 4
    assert table.profile(metre="4/4").slots == 16
    assert table.profile(metre="3/8").rates[0] == 0.8
    # density_values is the ascending draw population.
    values = table.density_values()
    assert len(values) == len(table.densities) and list(values) == sorted(values)


def check_shipped_artefact_loads():
    if not _ARTEFACT.is_file():
        pytest.skip(f"mined artefact absent: {_ARTEFACT}")
    table = load_peer_rhythm_table(path=_ARTEFACT)
    # 251, not peer_rhythm_grammar.md section 2's 262: the 2026-09-21 re-mine refuses
    # solo-string sources (#0523), which took out 11 BWV 1002/1003/1004/1007 movements and
    # put nothing in. The count alone would not catch them coming back, so `check_shipped_
    # artefact_refuses_solo_strings` states the rule itself.
    assert len(table.densities) == 251
    assert table.profile(metre="4/4").slots == 16
    assert all(0.0 < v <= 1.0 for v in table.density_values())


def check_shipped_artefact_refuses_solo_strings():
    """No unaccompanied violin or cello work sits in the peer population (operator, #0523).

    The peer is the second voice of a CLAVIER dialogue. An unaccompanied string is one line whose
    double stops the encoding spreads across two actuators, so `actuators == 2` alone admits it --
    which is what `tools/mine_peer_rhythm.py`'s solo-string clause exists to stop. The works are
    named here rather than resolved from `tWork.scoring` because a test over the SHIPPED artefact
    has no corpus in front of it; the mine itself must never name a number (`selection_source`).
    BWV 1006 is deliberately absent from this list: the catalogue files it under `lute`.
    """
    if not _ARTEFACT.is_file():
        pytest.skip(f"mined artefact absent: {_ARTEFACT}")
    solo_string = {str(n) for n in (*range(1001, 1006), *range(1007, 1013))}
    table = load_peer_rhythm_table(path=_ARTEFACT)
    present = sorted({row.catalog_number for row in table.densities} & solo_string)
    assert not present, (
        f"the shipped peer-rhythm table holds unaccompanied string works {present}; the mine's "
        f"solo-string clause is not firing (tools/mine_peer_rhythm.py, #0523)")


def check_missing_metre_throws(tmp_path):
    table = load_peer_rhythm_table(path=_write(tmp_path, _valid_raw()))
    with pytest.raises(AssertionError, match="no mined peer-rhythm profile for metre"):
        table.profile(metre="7/8")


def check_rejects_absent_file(tmp_path):
    with pytest.raises(AssertionError, match="artefact not found"):
        load_peer_rhythm_table(path=tmp_path / "does_not_exist.yaml")


def check_rejects_missing_corpus_stamp(tmp_path):
    raw = _valid_raw()
    del raw["meta"]["corpus"]
    with pytest.raises(AssertionError, match="corpus stamp must be a mapping"):
        load_peer_rhythm_table(path=_write(tmp_path, raw))


def check_rejects_density_above_one(tmp_path):
    raw = _valid_raw()
    raw["density_population"][0]["density"] = 1.5
    with pytest.raises(AssertionError, match="density is 1.5"):
        load_peer_rhythm_table(path=_write(tmp_path, raw))


def check_rejects_zero_density(tmp_path):
    # The ratio interval is (0, 1]: a peer that never attacks is not a two-voice bar.
    raw = _valid_raw()
    raw["density_population"][0]["density"] = 0.0
    with pytest.raises(AssertionError, match=r"density is 0.0, outside \(0"):
        load_peer_rhythm_table(path=_write(tmp_path, raw))


def check_rejects_equal_rate_above_one(tmp_path):
    raw = _valid_raw()
    raw["density_population"][0]["equal_rate"] = 1.2
    with pytest.raises(AssertionError, match="equal_rate is 1.2"):
        load_peer_rhythm_table(path=_write(tmp_path, raw))


def check_rejects_too_small_population(tmp_path):
    raw = _valid_raw()
    raw["density_population"] = raw["density_population"][:2]
    with pytest.raises(AssertionError, match="HULL_MIN_POPULATION"):
        load_peer_rhythm_table(path=_write(tmp_path, raw))


def check_rejects_single_work_population(tmp_path):
    raw = _valid_raw()
    for row in raw["density_population"]:
        row["catalog_number"] = "846"
    with pytest.raises(AssertionError, match="one work"):
        load_peer_rhythm_table(path=_write(tmp_path, raw))


def check_rejects_profile_rate_count_mismatch(tmp_path):
    raw = _valid_raw()
    raw["metre_profiles"]["4/4"]["rates"] = [0.5] * 15
    with pytest.raises(AssertionError, match="rates must be a list of 16"):
        load_peer_rhythm_table(path=_write(tmp_path, raw))


def check_rejects_profile_slots_disagree(tmp_path):
    raw = _valid_raw()
    raw["metre_profiles"]["4/4"]["slots"] = 8
    with pytest.raises(AssertionError, match="declares 8 slots but the metre spans 16"):
        load_peer_rhythm_table(path=_write(tmp_path, raw))


def check_rejects_rate_out_of_range(tmp_path):
    raw = _valid_raw()
    raw["metre_profiles"]["4/4"]["rates"][3] = 1.4
    with pytest.raises(AssertionError, match="slot 3 is 1.4"):
        load_peer_rhythm_table(path=_write(tmp_path, raw))


def check_rejects_non_numeric_metre_key(tmp_path):
    raw = _valid_raw()
    raw["metre_profiles"]["4/foo"] = raw["metre_profiles"]["3/8"]
    with pytest.raises(AssertionError, match=r"is not 'num/den'"):
        load_peer_rhythm_table(path=_write(tmp_path, raw))
