"""Falsifiable tests for the per-device SPAN mine (analysis.device.extract_span_bars).

`base_recipes.yaml` binds every device a hand-authored `span_bars` and no analysis had ever
falsified one; the ear falsified the first on 2026-08-03 (D.solo 6, giving seven unaccompanied
opening bars). This pass measures the length from the slice instead. The properties that must
hold, and the fixtures each one must reject, are below: the run reading rather than the envelope,
the ground device's residual, and the refusal to publish a point-marker detector as a duration.
"""
import pytest

from analysis.device.device_bars import run_lengths, span
from analysis.device.extract_span_bars import POINT_MARKER_DEVICES, mine, span_runs

# One synthetic slice: two pieces over a GROUND device (present nearly throughout) with EPISODES
# cut into it. Bars are the discovery's own string grammar.
_PIECES: list[dict] = [
    {"piece_id": 1, "mode": "major", "devices": [
        {"name": "D.trade", "bars": "1-20"},              # ground: covers 20 of 21
        {"name": "D.sequence.down", "bars": "4-6,14-16"},  # two 3-bar episodes, envelope 13
        {"name": "D.solo", "bars": "1"},
        {"name": "D.close", "bars": "21"}]},
    {"piece_id": 2, "mode": "minor", "devices": [
        {"name": "D.trade", "bars": "2-16"},
        {"name": "D.sequence.down", "bars": "8-12"},       # one 5-bar episode
        {"name": "D.solo", "bars": "1-2"},
        {"name": "D.close", "bars": "17"}]},
]
_MEMBERS: list[dict] = [
    {"piece_id": 1, "mode": "major", "bars": 21,
     "path": ["D.solo", "D.trade", "D.sequence.down", "D.close"]},
    {"piece_id": 2, "mode": "minor", "bars": 17,
     "path": ["D.solo", "D.trade", "D.sequence.down", "D.close"]},
]
_BASE: dict[str, int] = {"D.solo": 6, "D.trade": 4, "D.sequence.down": 6, "D.close": 2,
                         "D.imitate": 4, "D.sequence.up": 6, "D.modulate": 4, "D.pedal": 3}


def _mined():
    return mine(pieces=_PIECES, members=_MEMBERS, base_spans=_BASE)


def check_a_device_length_is_its_runs_not_its_envelope():
    """A device detected in two separate places runs each of them; it does not run the gap.
    Falsifiable on the fixture: D.sequence.down at bars 4-6 and 14-16 has an ENVELOPE of 13 bars
    (which is what `span` reports and what the path ordering correctly uses) and RUNS of 3 and 3.
    A mine reading the envelope would emit 13-ish here, and did emit up to 45 on the real slice."""
    entry = _PIECES[0]["devices"][1]
    assert span(entry) == (4, 16), "the envelope reading is unchanged -- the path ordering needs it"
    assert run_lengths(entry["bars"]) == [3, 3], "the run reading must see two three-bar episodes"
    assert _mined().spans["D.sequence.down"] == 3, (
        "the mined span must be the median RUN (3), never the envelope (13)")


def check_the_ground_device_takes_the_residual_not_its_own_runs():
    """The ground is detected across nearly the whole piece, so its own run length is the piece,
    not a section -- under a partition model its span is what the episodes leave. Falsifiable: the
    fixture's D.trade runs are 20 and 15 bars, and the mined span is neither. Piece 1 leaves
    21 - (solo 1 + seq 3 + close 2) = 15; piece 2 leaves 17 - 6 = 11; median_low = 11."""
    out = _mined()
    assert out.ground == "D.trade", f"the ground must be the near-total device, got {out.ground}"
    assert run_lengths(_PIECES[0]["devices"][0]["bars"]) == [20], "the ground's own run is the piece"
    assert out.spans["D.trade"] == 11, (
        f"the ground's span is the median residual (11), got {out.spans['D.trade']}")


def check_a_point_marker_detector_is_never_published_as_a_duration():
    """D.imitate and D.close have detectors that report WHERE, not HOW LONG, so their run lengths
    are constants of the detector. Falsifiable on the fixture: D.close is present in both pieces
    with runs of exactly 1 bar, and a mine that emitted medians blindly would state span_bars 1 --
    halving the shipped cadence and calling a detector's shape a measurement."""
    out = _mined()
    assert "D.close" in POINT_MARKER_DEVICES
    assert "D.close" not in out.spans, "a point-marker device must not be emitted at all"
    assert any("NOT MINED" in line and "D.close" in line for line in out.report), (
        "the report must SAY the device was declined, not silently omit it")


def check_a_ground_with_no_room_left_is_declined_not_invented():
    """Where no member leaves the ground a bar -- its episodes already fill every path --
    there is no residual to take a median of. The ground is DECLINED, exactly as a
    point-marker device is, and keeps its base recipe. Falsifiable: clamping the residual to 1
    would emit `D.trade: 1` here, publishing the clamp as a measurement."""
    packed = [{"piece_id": 3, "mode": "major", "devices": [
        {"name": "D.trade", "bars": "1-10"},               # ground: the whole movement
        {"name": "D.sequence.down", "bars": "2-4"},        # 3 + 3 + 2 + the base D.close 2 = 10,
        {"name": "D.sequence.up", "bars": "6-8"},          # which fills all 10 bars and leaves
        {"name": "D.modulate", "bars": "9-10"},            # the ground 0
        {"name": "D.close", "bars": "10"}]}]
    tight = [{"piece_id": 3, "mode": "major", "bars": 10, "path": [
        "D.trade", "D.sequence.down", "D.sequence.up", "D.modulate", "D.close"]}]
    out = mine(pieces=packed, members=tight, base_spans=_BASE)
    assert out.ground == "D.trade"
    assert "D.trade" not in out.spans, "a ground with no residual must not be given a span"
    assert any("GROUND, NOT MINED" in line for line in out.report), (
        "the report must say the ground was declined, not silently omit it")


def check_two_ground_devices_are_refused():
    """The residual has no unique home when two devices both cover the piece, and picking the
    larger would invent the answer. The rejecting fixture: a slice whose D.imitate is detected
    throughout as well must fail loud naming both."""
    doubled = [dict(p, devices=p["devices"] + [{"name": "D.imitate", "bars": "1-16"}])
               for p in _PIECES]
    with pytest.raises(AssertionError, match="D.imitate, D.trade"):
        mine(pieces=doubled, members=_MEMBERS, base_spans=_BASE)


def check_span_runs_is_the_histogram_the_median_is_taken_from():
    """`span_runs` is the population a panel DRAWS from, and `mine` takes its medians from it,
    so the two cannot describe different populations. Falsifiable on the fixture: the
    sequence's runs are 3, 3 (piece 1) and 5 (piece 2), the solo's 1 and 2; the ground (D.trade)
    and the point marker (D.close) are absent, because neither is an episode length."""
    runs = span_runs(pieces=_PIECES, members=_MEMBERS)
    assert runs == {"D.sequence.down": {3: 2, 5: 1}, "D.solo": {1: 1, 2: 1}}, runs
    spans = _mined().spans
    for name, histogram in runs.items():
        lengths = sorted(length for length, n in histogram.items() for _ in range(n))
        assert spans[name] == lengths[(len(lengths) - 1) // 2], (name, histogram, spans[name])


def check_span_runs_reads_members_only():
    """The must-reject: a piece that is not a member (no core path, so `build_grammar` never
    hands it to `mine`) must not reach the histogram. Piece 2 dropped from the members takes its
    5-bar sequence and its 2-bar solo with it."""
    runs = span_runs(pieces=_PIECES, members=_MEMBERS[:1])
    assert runs == {"D.sequence.down": {3: 2}, "D.solo": {1: 1}}, runs
