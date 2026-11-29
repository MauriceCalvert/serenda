"""tools/research/nvoice_preregistration: the staged pre-registration reader, and every fault it must REFUSE.

Falsifiers first (E007). A reader with no reject fixtures is a reader that cannot be shown to check
anything: each accessor below is exercised on the fault it names, and the four live registrations are
loaded through the real tools' own key lists, so a file and the code that reads it cannot drift apart
silently. No corpus.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import nvoice_preregistration as pre  # noqa: E402

GOOD = """
schema: a_schema
version: 1
count: 2
label: hello
band: {low: 0.1, high: null, as_written: '<= .1'}
things:
- {name: one, kind: alpha}
- {name: two, kind: beta}
quoted: {x: '.5', y: 'nine of ten'}
"""
KEYS = ("schema", "version", "count", "label", "band", "things", "quoted")
THING_KEYS = ("name", "kind")


def _write(tmp_path: Path, text: str, name: str = pre.REGISTRATION_FILE) -> Path:
    (tmp_path / name).write_text(text, encoding="utf-8")
    return tmp_path


def _read(tmp_path: Path, text: str = GOOD, **kw) -> dict:
    return pre.read(_write(tmp_path, text), schema="a_schema", version=1, keys=KEYS, **kw)


def check_a_whole_registration_reads(tmp_path) -> None:
    body = _read(tmp_path)
    assert body["label"] == "hello" and body["count"] == 2
    assert pre.text(body, "label", where="x") == "hello"
    assert pre.number(body, "count", where="x") == 2.0
    assert pre.mapping(body, "quoted", where="x") == {"x": ".5", "y": "nine of ten"}
    assert pre.strings(body, "quoted", where="x") == {"x": ".5", "y": "nine of ten"}
    rows = pre.rows(body, "things", keys=THING_KEYS, where="x")
    assert [r["name"] for r in rows] == ["one", "two"], "rows must keep the FILE's order, which the staged rows carry"
    assert pre.bound(body["band"], "low", where="x") == 0.1
    assert pre.bound(body["band"], "high", where="x") is None, "null is the design's ONE-SIDED band, not a missing value"
    assert pre.one_of(rows[0], "kind", allowed=("alpha", "beta"), where="x") == "alpha"


def check_a_missing_registration_is_refused(tmp_path) -> None:
    with pytest.raises(AssertionError, match="no pre-registration"):
        pre.read(tmp_path, schema="a_schema", version=1, keys=KEYS)


def check_an_empty_registration_is_refused(tmp_path) -> None:
    with pytest.raises(AssertionError, match="is empty"):
        _read(tmp_path, "\n   \n")


def check_a_registration_that_is_not_a_mapping_is_refused(tmp_path) -> None:
    with pytest.raises(AssertionError, match="expected a mapping"):
        _read(tmp_path, "- one\n- two\n")


def check_an_unknown_key_is_refused(tmp_path) -> None:
    with pytest.raises(AssertionError, match=r"unknown keys \['extra'\]"):
        _read(tmp_path, GOOD + "extra: 1\n")


def check_a_missing_key_is_refused(tmp_path) -> None:
    with pytest.raises(AssertionError, match=r"missing keys \['label'\]"):
        _read(tmp_path, GOOD.replace("label: hello\n", ""))


def check_a_schema_this_code_does_not_implement_is_refused(tmp_path) -> None:
    with pytest.raises(AssertionError, match="this tool implements"):
        _read(tmp_path, GOOD.replace("schema: a_schema", "schema: another_schema"))


def check_a_version_this_code_does_not_implement_is_refused(tmp_path) -> None:
    with pytest.raises(AssertionError, match="this tool implements"):
        _read(tmp_path, GOOD.replace("version: 1", "version: 2"))


def check_a_block_of_the_wrong_shape_is_refused(tmp_path) -> None:
    body = _read(tmp_path)
    with pytest.raises(AssertionError, match="must be a list of rows"):
        pre.rows(body, "quoted", keys=THING_KEYS, where="x")
    with pytest.raises(AssertionError, match="must be a non-empty mapping"):
        pre.mapping(body, "things", where="x")
    with pytest.raises(AssertionError, match="must be a mapping"):
        pre.strings(body, "things", where="x")


def check_a_row_with_the_wrong_keys_is_refused(tmp_path) -> None:
    body = _read(tmp_path, GOOD.replace("{name: two, kind: beta}", "{name: two}"))
    with pytest.raises(AssertionError, match=r"things\[1\]: missing keys \['kind'\]"):
        pre.rows(body, "things", keys=THING_KEYS, where="x")


def check_a_design_value_that_is_not_text_is_refused(tmp_path) -> None:
    """A quoted design value is written as the DESIGN writes it ('.09/.32/.65, 5.38'); a bare number
    would read as something this tool could compare, which is the one thing it must not do."""
    body = _read(tmp_path, GOOD.replace("x: '.5'", "x: 0.5"))
    with pytest.raises(AssertionError, match=r"values \['x'\] are not text"):
        pre.strings(body, "quoted", where="x")


def check_a_non_numeric_bound_or_count_is_refused(tmp_path) -> None:
    body = _read(tmp_path, GOOD.replace("low: 0.1", "low: 'point one'").replace("count: 2", "count: two"))
    with pytest.raises(AssertionError, match="must be a number or null"):
        pre.bound(body["band"], "low", where="x")
    with pytest.raises(AssertionError, match="must be a number"):
        pre.number(body, "count", where="x")


def check_a_boolean_is_not_a_number(tmp_path) -> None:
    """`true` is an int in python and would pass a naive isinstance; a band bound of `true` is a typo."""
    body = _read(tmp_path, GOOD.replace("count: 2", "count: true").replace("low: 0.1", "low: true"))
    with pytest.raises(AssertionError, match="must be a number"):
        pre.number(body, "count", where="x")
    with pytest.raises(AssertionError, match="must be a number or null"):
        pre.bound(body["band"], "low", where="x")


def check_empty_text_is_refused(tmp_path) -> None:
    body = _read(tmp_path, GOOD.replace("label: hello", "label: ''"))
    with pytest.raises(AssertionError, match="must be non-empty text"):
        pre.text(body, "label", where="x")


def check_a_token_this_code_does_not_implement_is_refused(tmp_path) -> None:
    body = _read(tmp_path)
    row = pre.rows(body, "things", keys=THING_KEYS, where="x")[0]
    with pytest.raises(AssertionError, match="this tool implements"):
        pre.one_of(row, "kind", allowed=("beta", "gamma"), where="x")


def check_a_named_file_other_than_the_registration_is_read(tmp_path) -> None:
    """`file_name` is what lets the finals census keep its PRIOR under its own descriptor."""
    body = pre.read(_write(tmp_path, GOOD, "prior.yaml"), schema="a_schema", version=1, keys=KEYS,
                    file_name="prior.yaml")
    assert body["count"] == 2


def check_an_integer_is_neither_a_bool_nor_a_float(tmp_path) -> None:
    body = _read(tmp_path)
    assert pre.integer(body, "count", where="x") == 2
    for bad in ("count: true", "count: 2.0", "count: '2'"):
        with pytest.raises(AssertionError, match="must be an integer"):
            pre.integer(_read(tmp_path, GOOD.replace("count: 2", bad)), "count", where="x")


# --- the band verdict: the verdict follows the REGISTRATION, and nothing else ---------------------------

def _verdict(tmp_path: Path, text: str, value: float | None) -> str:
    band = _read(tmp_path, text)["band"]
    return pre.band_verdict(value, pre.bound(band, "low", where="x"), pre.bound(band, "high", where="x"))


def check_the_verdict_flips_when_the_registered_band_is_edited(tmp_path) -> None:
    """The same measured value, two registrations: the band is data, so editing it (and only that) flips
    the verdict. GOOD's band is the one-sided `>= 0.1`."""
    assert _verdict(tmp_path, GOOD, 0.3) == pre.IN_BAND
    assert _verdict(tmp_path, GOOD.replace("high: null", "high: 0.2"), 0.3) == pre.OUT_OF_BAND
    assert _verdict(tmp_path, GOOD.replace("low: 0.1", "low: 0.35"), 0.3) == pre.OUT_OF_BAND


def check_the_verdict_grants_the_slack_and_no_more() -> None:
    """The rule `mine_texture_grammar._band` executes: a bound is inclusive to within BAND_SLACK."""
    assert pre.band_verdict(0.05 + pre.BAND_SLACK / 2, None, 0.05) == pre.IN_BAND
    assert pre.band_verdict(0.05 + pre.BAND_SLACK * 2, None, 0.05) == pre.OUT_OF_BAND
    assert pre.band_verdict(1 - pre.BAND_SLACK / 2, 1, None) == pre.IN_BAND
    assert pre.band_verdict(0, None, 0) == pre.IN_BAND, "a zero band admits zero"
    assert pre.band_verdict(None, 0.3, 0.38) == pre.OUT_OF_BAND, "an unmeasured value is in no band"


def check_a_band_the_verdict_cannot_judge_is_refused() -> None:
    with pytest.raises(AssertionError, match="needs at least one bound"):
        pre.band_verdict(0.3, None, None)
    with pytest.raises(AssertionError, match="is empty"):
        pre.band_verdict(0.3, 0.4, 0.2)
    with pytest.raises(AssertionError, match="is not a measured number"):
        pre.band_verdict(True, 0.0, 1.0)
    with pytest.raises(AssertionError, match="is not a measured number"):
        pre.band_verdict("0.3", 0.0, 1.0)


# --- the LIVE registrations, read through the tools' own key lists ------------------------------------

def check_every_staged_registration_loads_through_its_own_tool() -> None:
    """The file and the code that reads it cannot drift apart without this failing: each tool's own
    loader runs, so an edited registration meets the tool's key check here rather than mid-run."""
    import mine_register_frame_ranks as fr  # noqa: E402
    import mine_sequence_trio as sq  # noqa: E402
    import mine_texture_grammar as tg  # noqa: E402
    import nvoice_finals_census as fc  # noqa: E402

    two, three = tg.registration(2), tg.registration(3)
    assert two.bands and three.bands and two.source_bands != three.source_bands
    assert [row[0] for row in two.tie_legal_design] == [("top", "bass"), ("bass", "top")]
    assert not three.downbeat_design and not three.tie_legal_design, "the N=3 design states no such rows"

    assert [r for r, _lo, _hi in fr.registration(2).home_band] == list(fr.RANK_NAMES[2])
    assert fr.registration(3).dock_band == "negative on >= 5 of 6 pieces"
    with pytest.raises(AssertionError, match="states no middle dock band"):
        fr.registration(2).dock_band

    # THE BANDS ARE DATA (#0524): the verdict follows the registration and nothing else.
    assert tg._band(0.34, two.bands["pooled_change"]) == pre.IN_BAND
    assert tg._band(0.34, (0.35, 0.40, ".35-.40")) == pre.OUT_OF_BAND
    assert tg._band(0.02, three.bands["palette_middle_T"]) == pre.IN_BAND, "a null low is a one-sided band"

    # The S0 N=2 PLAN census: its registration reads through the CLI's own reader (every definition token one
    # the census implements), and its live population builds every seed that registration speaks for.
    import census_nvoice_plans as cnp  # noqa: E402
    from nvoice_plan_population_load import load_plan_population  # noqa: E402
    plans = cnp.registration(cnp.DEFAULT_TOPIC)
    cnp.check_population(plans, load_plan_population(cnp.DEFAULT_TOPIC), where="live population")
    assert set(plans.bands) == set(cnp.BANDS) and set(plans.no_prior) == set(cnp.NO_PRIOR_KEYS)
    assert plans.trade_referent["q10"] <= plans.trade_referent["median"] <= plans.trade_referent["q90"]
    assert plans.p4_approved is None or set(plans.p4_approved) <= set(plans.referent_seeds), (
        "P4 approves referent seeds, or is null until the hearing is made (R10)")

    assert sorted(sq.preregistered(sq.TOPIC)) == ["E1", "E2", "E3", "E4", "E5"]
    prior = fc.prior_sec_3_4()
    assert prior[(3, "major", (3, 4))] == ("1027", "916")
    assert prior[(4, "major", (3, 8))] is None, "null is the design REFUSING the cell, not an absent cell"
    assert (2, "major", (4, 4)) not in prior, "sec 3.4's table states three and four voices only"
