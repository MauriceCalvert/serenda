"""Generic trace-tree serialiser tests (device_schedule_executor.md S8.4/S12).

Box-drawing correctness on a known small tree (exact string), 2-deep indentation, the legend
present, no trailing whitespace, and TraceNode frozen. The connectors are built from code points
via chr() so the source stays ASCII (L019).
"""
import dataclasses

import pytest

from tracer_tree import LEGEND, TraceNode, render_tree

_TEE = chr(0x251C) + chr(0x2500) + " "
_ELBOW = chr(0x2514) + chr(0x2500) + " "
_PIPE = chr(0x2502) + "  "
_GAP = "   "


def check_render_tree_exact_box_drawing():
    root = TraceNode(label="root", children=(
        TraceNode(label="a", children=(TraceNode(label="a1"),)),
        TraceNode(label="b"),
    ))
    expected = (
        "root\n"
        f"{_TEE}a\n"
        f"{_PIPE}{_ELBOW}a1\n"
        f"{_ELBOW}b\n"
    )
    assert render_tree(root) == expected


def check_render_tree_no_trailing_whitespace():
    root = TraceNode(label="root  ", children=(TraceNode(label="child"),))
    for line in render_tree(root).splitlines():
        assert line == line.rstrip(), f"trailing whitespace on {line!r}"


def check_render_tree_depth_two_indentation():
    root = TraceNode(label="P", children=(
        TraceNode(label="x", children=(TraceNode(label="y", children=(TraceNode(label="z"),)),)),
    ))
    lines = render_tree(root).splitlines()
    # the deepest leaf is indented under two "last child" columns then its elbow
    assert lines[-1] == f"{_GAP}{_GAP}{_ELBOW}z"


def check_legend_present_and_ascii_free_source_is_glyphful_output():
    assert LEGEND.startswith("# Serenda device-schedule trace")
    assert "LEGEND" in LEGEND
    assert chr(0x00B7) in LEGEND        # the middot renders at runtime


def check_trace_node_is_frozen():
    n = TraceNode(label="x")
    with pytest.raises(dataclasses.FrozenInstanceError):
        n.label = "y"          # type: ignore[misc]
