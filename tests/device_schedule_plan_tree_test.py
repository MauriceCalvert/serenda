"""End-to-end trace-tree tests for the device-schedule VM (device_schedule_executor.md S12).

Compose the fortspinnung seed 1000 with tracing ON and assert the .trace is a legended, indented
tree: root PIECE line, GRAMMAR/WALK/KEY leaves in order, one block per walked device, the close
block carrying the cadence tells, R.picardy declared but shown INACTIVE in a major piece, and the
FAULTS/SCORES footer. D003: the trace explains the run without the source.
"""
import re
from pathlib import Path

from driver import compose


def _trace(tmp_path, seed=1000, key="C") -> str:
    result = compose(
        brief_dict={"genre": "prelude_fortspinnung", "seed": seed, "home_key": key},
        output_dir=tmp_path, trace=True, humanise_profile=None,
    )
    assert not [f for f in result.faults if f.severity == "error"], "seed 1000 must compose 0-error"
    return Path(result.trace_path).read_text(encoding="utf-8")


def check_trace_begins_with_the_legend(tmp_path):
    text = _trace(tmp_path)
    assert text.startswith("# Serenda device-schedule trace")
    assert "# LEGEND" in text


def check_trace_is_an_indented_tree(tmp_path):
    text = _trace(tmp_path)
    assert chr(0x2514) in text or chr(0x251C) in text, "no box-drawing connectors"
    assert "PIECE  fortspinnung  C major" in text


def check_trace_children_are_grammar_walk_key_then_blocks_then_close(tmp_path):
    text = _trace(tmp_path)
    # GRAMMAR/WALK/KEY leaves precede the device blocks, which precede the close. (Device NAMES
    # also appear inside the WALK chain line, so order on the leaf headers, not the names.)
    assert text.index("GRAMMAR") < text.index("WALK") < text.index("KEY")
    assert text.index("KEY") < text.rindex("D.close")
    assert text.index("final PAC (home C)") > text.index("KEY")


def check_trace_has_one_block_per_walked_device(tmp_path):
    text = _trace(tmp_path)
    # seed 1000 walk: sequence.down, trade, sequence.down, pedal, close
    for dev in ("D.sequence.down", "D.trade", "D.pedal", "D.close"):
        assert dev in text, f"{dev} block missing from the trace"


def check_close_block_carries_the_cadence_tells(tmp_path):
    text = _trace(tmp_path)
    tells_line = next(ln for ln in text.splitlines() if "tells" in ln)
    assert "cadential-trill" in tells_line or "suspension" in tells_line, tells_line


def check_picardy_declared_but_inactive_in_a_major_piece(tmp_path):
    text = _trace(tmp_path)
    assert "R.picardy{phase:close}" in text
    assert "inactive: major" in text


def check_global_rules_render_with_braces(tmp_path):
    text = _trace(tmp_path)
    assert "R.metricConsonance{global}" in text and "R.noParallels{global}" in text


def check_per_bar_leaf_count_matches_the_body_bars(tmp_path):
    text = _trace(tmp_path)
    # every body bar emits one "b<n>  F.<figure>" leaf; the close block emits none.
    bar_leaves = re.findall(r"b\d+  F\.", text)
    # seed 1000 is 21 bars with a 2-bar close -> 19 body bars.
    assert len(bar_leaves) == 19, f"expected 19 per-bar leaves, got {len(bar_leaves)}"


def check_footer_reports_zero_errors(tmp_path):
    text = _trace(tmp_path)
    assert "FAULTS  0 error" in text and "SCORES" in text
