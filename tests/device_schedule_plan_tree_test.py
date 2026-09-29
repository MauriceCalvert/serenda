"""End-to-end trace-tree tests for the device-schedule VM (device_schedule_executor.md S12).

Compose the prelude (form: device_schedule) seed 1000 with tracing ON and assert the .trace is a
legended, indented tree: root PIECE line, GRAMMAR/WALK/KEY leaves in order, one block per walked
device, the close block carrying the cadence tells, R.picardy declared but shown INACTIVE in a major
piece, and the FAULTS/SCORES footer that itemizes each fault. D003: the trace explains the run
without the source.
"""
import re
from fractions import Fraction
from pathlib import Path

from driver import compose
from tracer_faults import Fault
from tracer_tree import TraceNode, TraceTreeSink, legend


def _trace(tmp_path, seed=1000, key="C") -> str:
    # The five prelude type-genres were culled to the one `prelude` genre on the shared `preludes`
    # slice (M010); its device-schedule form is reached via form=device_schedule. Seed 1000 is not
    # fault-free -- which is the point of check_footer_itemizes_each_fault; the structural checks
    # below hold whatever the fault count.
    result = compose(
        brief_dict={"genre": "prelude", "form": "device_schedule", "schedule_type": "preludes",
                    "seed": seed, "home_key": key},
        output_dir=tmp_path, trace=True, humanise_profile=None,
    )
    return Path(result.trace_path).read_text(encoding="utf-8")


def check_trace_begins_with_the_legend(tmp_path):
    text = _trace(tmp_path)
    assert text.startswith("# Serenda device-schedule trace")
    assert "# LEGEND" in text


def check_trace_is_an_indented_tree(tmp_path):
    text = _trace(tmp_path)
    assert chr(0x2514) in text or chr(0x251C) in text, "no box-drawing connectors"
    # The root line names the loaded GRAMMAR, which is the mined SLICE. It read `fortspinnung`
    # until 2026-08-03, when the five prelude type files were replaced by the one `preludes`
    # slice the five genres now share -- the name changed, the line's job did not.
    assert "PIECE  preludes  C major" in text


def check_trace_children_are_grammar_walk_key_then_blocks_then_close(tmp_path):
    text = _trace(tmp_path)
    # GRAMMAR/WALK/KEY leaves precede the device blocks, which precede the close. (Device NAMES
    # also appear inside the WALK chain line, so order on the leaf headers, not the names.)
    assert text.index("GRAMMAR") < text.index("WALK") < text.index("KEY")
    assert text.index("KEY") < text.rindex("D.close")
    assert text.index("final PAC (home C)") > text.index("KEY")


def check_trace_has_one_block_per_walked_device(tmp_path):
    """One block per device the walk ACTUALLY took, read off the trace's own WALK chain.

    It used to list the four devices seed 1000 happened to walk under the grammar committed at
    the time (`D.pedal` among them). The grammar is a MINED artefact and a regeneration is free
    to move which devices a seed walks -- #0204's did, dropping `D.pedal` and gaining
    `D.modulate` -- so pinning them tested the artefact rather than the tracer. This is the
    predicate the check's own name states (#0230 pattern), and it is strictly stronger: it
    holds for every device walked, not for four named ones.
    """
    text = _trace(tmp_path)
    walk = next(ln for ln in text.splitlines() if "WALK" in ln)
    walked = re.findall(r"D\.[a-z.]+", walk)
    assert walked, f"the WALK line names no device: {walk}"
    body = text.replace(walk, "")
    for dev in walked:
        assert dev in body, f"{dev} is in the walk chain but has no block in the trace"


def check_close_block_carries_the_cadence_tells(tmp_path):
    """The close block renders its cadence `tells` field (S8.4, D003). WHICH tells a close
    carries is a seed/mined-cadence artefact -- the default running close is a RETRIEVED
    final, whose tells are empty ('(none)') because it draws its gesture from the corpus,
    not a template (cadence-retrieval ffc2cbe4). Pinning 'cadential-trill'/'suspension'
    tested the artefact rather than the tracer; the invariant the check's name states is
    that the tells field surfaces in the close block (#0204/#0230 pattern)."""
    lines = _trace(tmp_path).splitlines()
    close_i = next(i for i, ln in enumerate(lines) if "D.close" in ln)
    assert any("tells" in ln for ln in lines[close_i:]), (
        "the close block renders no tells field")


def check_picardy_declared_but_inactive_in_a_major_piece(tmp_path):
    text = _trace(tmp_path)
    assert "R.picardy{phase:close}" in text
    assert "inactive: major" in text


def check_global_rules_render_with_braces(tmp_path):
    text = _trace(tmp_path)
    assert "R.metricConsonance{global}" in text and "R.noParallels{global}" in text


def check_per_bar_leaf_count_matches_the_body_bars(tmp_path):
    """Every body bar emits exactly one `b<n>  F.<figure>` leaf and the close block emits none,
    so the leaves are CONTIGUOUS and each bar appears once -- whatever the body's length.

    It used to assert a bare 19, which was seed 1000's body under the grammar committed at the
    time. A regenerated grammar walks a different device chain and gives the piece a different
    length (#0204), so the constant tested the artefact rather than the invariant the check's
    own name states. A gap or a duplicate is the real defect and both still fail here.
    """
    text = _trace(tmp_path)
    numbers = [int(n) for n in re.findall(r"b(\d+)  F\.", text)]
    assert numbers, "no per-bar figure leaves at all"
    assert len(numbers) == len(set(numbers)), f"a bar emitted two leaves: {numbers}"
    assert sorted(numbers) == list(range(min(numbers), max(numbers) + 1)), (
        f"the per-bar leaves are not contiguous, so a body bar emitted none: {numbers}")


def check_footer_itemizes_each_fault(tmp_path):
    """End-to-end: the FAULTS footer names its count AND carries exactly one line per fault, so the
    whole compose->check->trace wiring puts the detail in the .trace (S8.4, D003). Robust to a
    regenerated grammar (it asserts count == itemized, whatever the count); the falsifiable >0 case
    is exercised by the unit check below."""
    text = _trace(tmp_path)
    footer = text[text.index("FAULTS"):]
    m = re.search(r"FAULTS  (\d+) error . (\d+) warning", footer)
    assert m, footer.splitlines()[0]
    total = int(m.group(1)) + int(m.group(2))
    itemized = re.findall(r"^  bar \d+( beat \S+)?: \[\w+\] \S+ -- ", footer, re.M)
    assert len(itemized) == total, (
        f"footer names {total} faults but itemizes {len(itemized)} lines:\n{footer}")


def check_footer_lists_one_line_per_fault():
    """Unit (no compose): the sink renders one line per fault under the count. The rejecting fixture
    is the old count-only footer -- these per-fault substrings were absent before S8.4."""
    sink = TraceTreeSink(TraceNode("PIECE  test  C major"), legend(labels=("soprano", "bass")))
    sink.set_faults(faults=[
        Fault(bar=3, beat=Fraction(1), category="parallel_perfect", message="G/D to A/E"),
        Fault(bar=7, beat=Fraction(2), category="unprepared_dissonance", message="m2 v0/v1", severity="warning"),
    ])
    sink.set_scores({"smoothness": 0.5})
    text = sink.render()
    assert f"FAULTS  1 error {chr(0x00B7)} 1 warning" in text
    assert "  bar 3: [error] parallel_perfect -- G/D to A/E" in text
    assert "  bar 7 beat 2: [warning] unprepared_dissonance -- m2 v0/v1" in text


def check_footer_with_no_faults_lists_none():
    """Unit: a clean piece's footer is the bare count line -- no fault lines between FAULTS and
    SCORES, and no spurious blank line."""
    sink = TraceTreeSink(TraceNode("PIECE  test  C major"), legend(labels=("soprano", "bass")))
    sink.set_faults(faults=[])
    sink.set_scores({"smoothness": 0.5})
    lines = sink.render().splitlines()
    fi = next(i for i, ln in enumerate(lines) if ln.startswith("FAULTS"))
    assert lines[fi].endswith("0 error " + chr(0x00B7) + " 0 warning")
    assert lines[fi + 1].startswith("SCORES"), "a clean piece must have no fault lines"
