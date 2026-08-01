"""Knob help is derived from MANUAL.md, never duplicated (#0068, A007).

These checks pin the one-source-of-truth contract: every knob the lab
emits resolves to exactly one manual paragraph, no anchor is an orphan,
no popup is blank or carries the retired generic fallback, and the four
historically mislabelled knobs no longer read as "weight vector" entries.

Each validator ships with a fixture it MUST reject -- a validator that has
never failed proves nothing. The negative fixtures build a tiny temporary
manual and assert the resolver/parse path raises on it.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

_ROOT: Path = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ROOT / "tools" / "lab"))

import lab_core  # noqa: E402

# The full audition cross-product: anchors must cover every (affect, genre) the lab can
# build, not just the default brief.
#
# READ FROM THE DATA, never listed here. This tuple was hand-written and included `full`;
# @f97b8050 purged the Full affect and deleted its YAML, the sweep did not reach this
# roster, and the coverage check went red on master asking the manifest builder for a file
# that no longer exists. A hand-written roster of a directory's contents is a copy that can
# only drift -- and what is under test is coverage of what the lab can ACTUALLY build,
# which is precisely what the directory states.
_AFFECT_DIR: Path = _ROOT / "data" / "rhetoric" / "affects"
_AFFECTS: tuple[str, ...] = tuple(sorted(p.stem for p in _AFFECT_DIR.glob("*.yaml")))
_GENRES: tuple[str, ...] = ("fugue", "invention")

assert _AFFECTS, (
    f"no affect YAMLs under {_AFFECT_DIR} -- the cross-product below would be empty and "
    f"every coverage check in this file would assert nothing at all")

# The retired generic scan fallback that mislabelled six knobs. Its em dash is written as
# a code point so the string stays the EXACT retired text while the source stays ASCII
# (L019); an approximation here would make the guards below compare against something that
# was never in the manual.
_OLD_FALLBACK: str = (
    "Pair-scoring weight vector entry \u2014 one quality's share of the "
    "verdict that ranks finished subject+CS pairs."
)


def _all_emitted_knobs() -> list[dict]:
    knobs: list[dict] = []
    for affect in _AFFECTS:
        for genre in _GENRES:
            m: dict = lab_core.build_manifest(affect=affect, genre=genre)
            for grp in m["groups"]:
                knobs.extend(grp["knobs"])
    return knobs


# ---------------------------------------------------------------------------
# Coverage: every emitted knob resolves to exactly one non-empty paragraph.
# ---------------------------------------------------------------------------


def check_coverage_every_knob_resolves() -> None:
    manual: dict[str, str] = lab_core.parse_manual()
    knobs: list[dict] = _all_emitted_knobs()
    assert knobs, "build_manifest emitted no knobs -- wiring is broken"
    for k in knobs:
        resolved: str = lab_core.resolve_desc(knob_id=k["id"], manual=manual)
        assert resolved == k["desc"], (
            f"build_manifest desc for {k['id']} disagrees with the resolver"
        )
        assert resolved.strip(), f"empty paragraph resolved for {k['id']}"


def check_coverage_rejects_unanchored_knob() -> None:
    # A manifest knob with no anchor must make resolve_desc throw -- the
    # failure path coverage relies on (negative fixture).
    manual: dict[str, str] = lab_core.parse_manual()
    bogus: str = "data/episode/solver_config.yaml::knob_with_no_anchor"
    assert bogus not in manual
    with pytest.raises(AssertionError):
        lab_core.resolve_desc(knob_id=bogus, manual=manual)


# ---------------------------------------------------------------------------
# No orphan anchors: every anchored id is a real knob in some manifest.
# ---------------------------------------------------------------------------


def _anchored_template_ids() -> set[str]:
    text: str = lab_core.MANUAL_PATH.read_text(encoding="utf-8")
    return set(re.findall(r"<!--\s*knob:\s*(\S+?)\s*-->", text))


def check_no_orphan_anchors() -> None:
    emitted_templates: set[str] = {
        lab_core._template_id(k["id"]) for k in _all_emitted_knobs()
    }
    for anchored in _anchored_template_ids():
        assert anchored in emitted_templates, (
            f"MANUAL.md anchors {anchored!r}, which no (affect, genre) "
            f"manifest emits -- a deleted/renamed knob left an orphan anchor"
        )


def check_orphan_anchor_fixture_is_detectable(tmp_path: Path) -> None:
    # Negative fixture: an anchor for a renamed key has no emitted knob, so
    # the orphan check (set membership) must report it absent.
    emitted_templates: set[str] = {
        lab_core._template_id(k["id"]) for k in _all_emitted_knobs()
    }
    deleted: str = "data/rules/sg_tunables.yaml::renamed_or_deleted_knob"
    assert deleted not in emitted_templates, (
        "the orphan-detection set membership must flag a deleted key"
    )


# ---------------------------------------------------------------------------
# No empty / placeholder desc.
# ---------------------------------------------------------------------------


def check_no_empty_or_placeholder_desc() -> None:
    for k in _all_emitted_knobs():
        desc: str = k["desc"]
        assert desc.strip(), f"{k['id']} has an empty desc"
        assert desc != _OLD_FALLBACK, (
            f"{k['id']} still carries the retired generic scan fallback"
        )
        assert "weight vector entry" not in desc, (
            f"{k['id']} still reads as the generic weight-vector fallback"
        )


def check_placeholder_validator_rejects_blank_and_generic() -> None:
    # Negative fixture: simulate the OLD states the fix removed -- a blank
    # desc (leading_tone_bonus) and the generic fallback
    # (line_span_soft_target) -- and assert the guard rejects each.
    def _guard(desc: str) -> None:
        assert desc.strip()
        assert desc != _OLD_FALLBACK
        assert "weight vector entry" not in desc

    with pytest.raises(AssertionError):
        _guard("")  # the old leading_tone_bonus state
    with pytest.raises(AssertionError):
        _guard(_OLD_FALLBACK)  # the old line_span_soft_target state


# ---------------------------------------------------------------------------
# Regression guard for the four known mislabels (#0068 repro).
# ---------------------------------------------------------------------------

# The knobs #0068 found mislabelled, minus `reject_crossed_minor_second`: the knob diet
# (2026-07-21) HARDENED that flag into a constant, so it is no longer a knob at all
# (src/theory/sg_constants.py:135, src/subject_generator/generate.py:103). This roster
# outlived it and asked the resolver for help on something the lab cannot emit -- the same
# stale-hand-written-roster drift as the affect list above. The check below now asserts
# each id is still EMITTED, so the next retirement fails here loudly instead of leaving a
# regression guard quietly guarding nothing.
_MISLABELLED_IDS: tuple[str, ...] = (
    "data/rules/sg_tunables.yaml::line_span_soft_target",
    "data/rules/sg_tunables.yaml::line_span_excess_penalty",
    "data/rules/sg_tunables.yaml::line_span_safety_ceiling",
)


def check_four_mislabels_not_weight_vector() -> None:
    manual: dict[str, str] = lab_core.parse_manual()
    emitted: set[str] = {k["id"] for k in _all_emitted_knobs()}
    for kid in _MISLABELLED_IDS:
        assert kid in emitted, (
            f"{kid} is no longer a knob the lab emits, so guarding its help proves "
            f"nothing -- drop it from _MISLABELLED_IDS (as the knob diet's "
            f"reject_crossed_minor_second was) rather than leaving a dead guard"
        )
        desc: str = lab_core.resolve_desc(knob_id=kid, manual=manual)
        assert "weight vector" not in desc, (
            f"{kid} still resolves to the wrong 'weight vector' help -- the "
            f"#0068 mislabel has regressed"
        )
        assert desc.strip(), f"{kid} resolved to an empty paragraph"


# ---------------------------------------------------------------------------
# Parser-level negative fixtures: a tiny crafted manual must be rejected.
# ---------------------------------------------------------------------------


def check_parse_manual_rejects_duplicate_anchor(tmp_path: Path) -> None:
    bad: Path = tmp_path / "dup.md"
    bad.write_text(
        "<!-- knob: a.yaml::x -->\n"
        "**x `(1)`** -- first paragraph.\n"
        "\n"
        "<!-- knob: a.yaml::x -->\n"
        "**x again `(1)`** -- second paragraph for the same id.\n",
        encoding="utf-8",
    )
    with pytest.raises(AssertionError):
        lab_core.parse_manual(path=bad)


def check_parse_manual_rejects_empty_paragraph(tmp_path: Path) -> None:
    bad: Path = tmp_path / "empty.md"
    # Anchor immediately followed by a heading -> no prose to capture.
    bad.write_text(
        "<!-- knob: a.yaml::x -->\n"
        "\n"
        "## next heading\n",
        encoding="utf-8",
    )
    with pytest.raises(AssertionError):
        lab_core.parse_manual(path=bad)


def check_parse_manual_strips_lead_in_and_emphasis(tmp_path: Path) -> None:
    # MANUAL.md separates a knob's label from its prose with a real EM DASH, so this
    # fixture must carry one or it does not exercise the lead-in strip at all. Written
    # as its code point: L019 keeps source ASCII, and L026's rule for accidentals is the
    # general one -- produce a glyph from a unicode escape, never type the literal.
    em: str = "\u2014"
    good: Path = tmp_path / "good.md"
    good.write_text(
        "<!-- knob: a.yaml::x -->\n"
        f"**fancy label `(7)`** *(show all {em} note)* {em} Real *prose* here with "
        f"an em dash {em} kept.\n",
        encoding="utf-8",
    )
    parsed: dict[str, str] = lab_core.parse_manual(path=good)
    text: str = parsed["a.yaml::x"]
    assert text.startswith("Real prose here"), text
    assert "fancy label" not in text, "leading bold label must be stripped"
    assert "show all" not in text, "italic qualifier must be stripped"
    assert "`" not in text and "*" not in text, "emphasis markers must be gone"
    assert f"{em} kept" in text, "em dashes inside the prose must survive"
