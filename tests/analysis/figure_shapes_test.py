"""Falsifiable guards for the figure PARTITION classifier (figure_shapes) -- the item-1 attributor
and item-3 DETECT figure layer. Positive+negative x technical+musical (E004), plus the two fixtures
the design critique demanded: the near-boundary reject (a scale label on an arpeggio cell keeps
nothing) and the partition-consistency check (no note double-claimed -- v1's bug)."""
from __future__ import annotations

from analysis.device.decorated_read import Tok
from analysis.device.figure_gates import partition_ok
from analysis.device.figure_shapes import classify


def _t(midi: int, rhy: int = 16, chord: bool = True, susp: bool = False) -> Tok:
    return Tok(midi=midi, deg="1", rhy_denom=rhy, dotted=False, chordtone=chord, susp=susp, flags="=")


def _cell(midis, rhy=16, chord=True):
    return tuple(_t(m, rhy, chord) for m in midis)


def check_stepwise_run_is_scale() -> None:                       # positive technical
    out = classify(_cell([60, 62, 64, 65, 67]))                  # C D E F G, 16ths
    assert sum(len(r) for r in out.get("F.scale", [])) == 5
    assert not out.get("F.arpeggio")


def check_chord_leaps_are_arpeggio_not_scale() -> None:          # negative technical + near-boundary
    out = classify(_cell([60, 64, 67, 72, 76]))                  # C E G C E, chord-tone leaps
    assert sum(len(r) for r in out.get("F.arpeggio", [])) == 5
    assert not out.get("F.scale"), "a scale LABEL on this cell must keep nothing (self_keep 0)"


def check_drone_is_not_figuration() -> None:                     # negative musical
    out = classify(_cell([60, 60, 60, 60, 60]))                  # a repeated pitch
    assert not out.get("F.scale") and not out.get("F.arpeggio"), "a drone must not read as a scale"


def check_wide_axis_is_osc_axis() -> None:                       # positive musical: bariolage housed
    out = classify(_cell([79, 75, 79, 77, 79, 72]))              # axis 79 vs moving wide partners
    assert out.get("F.osc_axis"), "wide-interval bariolage must be housed, not rejected (critique H2)"


def check_frame_and_figuration_partition() -> None:              # partition, no double-claim
    toks = (_t(60, 2), _t(64, 2)) + _cell([67, 72, 76, 67, 72, 76])   # 2 held frame + 16th ripple
    out = classify(toks)
    assert partition_ok(out, len(toks)), "every note claimed exactly once (v1 double-attributed)"
    assert sum(len(r) for r in out.get("F.hold", [])) == 2       # the frame goes to hold, not arpeggio


def check_partition_ok_rejects_a_double_claim() -> None:         # the gate's reject fixture
    a, b = _t(60), _t(62)
    bad = {"F.scale": [[a, b]], "F.arpeggio": [[b]]}             # b claimed twice
    assert not partition_ok(bad, 2), "partition_ok must reject an overlapping classify output"


def check_noncontiguous_arpeggio_is_one_run() -> None:          # #0293 run-grouping source-fix
    """A 3-note arpeggio claimed over NON-contiguous token indices (0,2,4 -- two held frame tones
    fall between the chord tones) must emit as ONE run of 3. The emit-by-contiguity bug (fixed at
    source in `classify`, which now returns the groups the claim passes built) split it into three
    length-1 fragments -- this fixture REJECTS that behaviour."""
    h1, h2 = _t(48, rhy=4), _t(50, rhy=4)                        # two distinct quarter-note frame tones
    out = classify((_t(60), h1, _t(64), h2, _t(67)))            # C _ E _ G, the C/E/G are 16ths
    assert len(out.get("F.arpeggio", [])) == 1, "the arpeggio must be a single run, not fragments"
    assert len(out["F.arpeggio"][0]) == 3, "one run of THREE notes (#0293), not three of one"
    assert partition_ok(out, 5), "still a clean partition -- every note claimed exactly once"
