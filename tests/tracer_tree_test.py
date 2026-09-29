"""Generic trace-tree serialiser tests (device_schedule_executor.md S8.4/S12).

Box-drawing correctness on a known small tree (exact string), 2-deep indentation, the legend
present and generated from the formation's labels (nvoice_parts.md S10.6 item 87), no trailing
whitespace, and TraceNode frozen. The connectors are built from code points via chr() so the source
stays ASCII (L019).
"""
import dataclasses

import pytest

from tracer_tree import TraceNode, TraceTreeSink, legend, render_tree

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
    text = legend(labels=("soprano", "bass"))
    assert text.startswith("# Serenda device-schedule trace")
    assert "LEGEND" in text
    assert chr(0x00B7) in text        # the middot renders at runtime


def check_the_legend_names_the_parts_by_their_labels():
    """Labels no rank table holds reach the `led` line, each with its place in part order; the index line counts
    the parts (the first upper, the last lower, any between inner)."""
    lines = legend(labels=("treble", "tenor", "ground")).splitlines()
    assert "(treble = high, tenor = mid, ground = low; a swap hands it over)" in lines[4]
    assert lines[7].startswith("#   v0 / v1 / v2 = upper / inner / lower voice   ")


def check_the_two_part_legend_is_the_one_the_trace_always_printed():
    """At keyboard_2 and duo_2 (soprano / bass) the two generated lines read as they always did."""
    lines = legend(labels=("soprano", "bass")).splitlines()
    assert lines[4] == "#   led  = which voice carries the running figure (soprano = high, bass = low; a swap hands it over)"
    assert lines[7].startswith("#   v0 / v1 = upper / lower voice   ")


def check_a_legend_of_fewer_than_two_parts_is_refused():
    """Must-reject: a figure handed between parts needs two of them."""
    with pytest.raises(AssertionError, match="fewer than two"):
        legend(labels=("soprano",))


def check_the_sink_renders_the_legend_it_is_handed():
    text = TraceTreeSink(TraceNode(label="root"), "# a legend\n").render()
    assert text.startswith("# a legend\nroot\n")


def check_trace_node_is_frozen():
    n = TraceNode(label="x")
    with pytest.raises(dataclasses.FrozenInstanceError):
        n.label = "y"          # type: ignore[misc]
