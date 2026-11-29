"""tools/research/probe_bar_repeats: the arch-trace extension and the fourth statistic (figure_memory.md S7.2, A.0 G31).

Falsifiers first (E007). Each reading is pinned on a hand-built compose (`.note`, `.trace`, `.brief` in a temp
folder) whose answer is worked out below, and every malformed trace the probe must refuse is refused: a trace in both
modes or neither, arch phases that do not tile the body, a phase bar with no downbeat harmony slot, a numeral the
canonical reader cannot read, and a fault-count line missing or doubled.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import probe_bar_repeats as pb  # noqa: E402

_BRIEF = "metre:\n- 4\n- 4\n"
_ARCH_FAULTS = "Faults: 1 error(s), 2 warning(s) (criterion 2 counts errors; D012 tiers)"
# Two bars of F major, both soprano-led: I then vi, then a bar of IV, bass-led (a hand-off at bar 3).
_ARCH = [
    "=== prelude_arch / Zaertlichkeit / F / 84 bpm ===",
    "L2p Phase HEAD: bars 1-2 in F roots [1, 6] (spun_dialogue, soprano-led)",
    "L2p Phase SPIN: bars 3-3 in F roots [4] (spun_dialogue, bass-led)",
    "L2h Harmony bar 1 F I T", "L2h Harmony bar 2 F vi T", "L2h Harmony bar 2+1/2 F V D", "L2h Harmony bar 3 F IV PD",
    _ARCH_FAULTS]
_LEAF = "\u2502  \u251c\u2500 "        # the tree's leaf glyphs, as escapes (L026: code stays ASCII)
_TREE = [f"{_LEAF}b1  F.subject  soprano-led  C:C T  -> spun_dialogue",
         f"{_LEAF}b2  F.subject  bass-led  C:G D  -> spun_dialogue   (hands to bass)",
         "FAULTS  0 error \u00b7 1 warning"]
# Bar 1 (v0) runs C5 E5 G5 B4; bar 2 (v0) opens on C5 (a step from B4); bar 3 opens on G5 (+8 over bar 2's last E5)
# but bar 3's figure is the BASS's: a hand-off, no barline move. v1 holds F3, D3, Bb2 on each downbeat.
_V0 = [(0, 72), (0.25, 76), (0.5, 79), (0.75, 71), (1, 72), (1.25, 74), (1.5, 72), (1.75, 76), (2, 79), (2.25, 77)]
_V1 = [(0, 53, 1), (1, 50, 1), (2, 46, 0.5), (2.5, 48, 0.5)]


def _compose(tmp: Path, trace: list[str]) -> Path:
    rows = ["offset,midi,duration,track,bar,beat,pitch"]
    rows += [f"{o},{m},0.25,0,{int(o) + 1},1.00,X" for o, m in _V0]
    rows += [f"{o},{m},{d},1,{int(o) + 1},1.00,X" for o, m, d in _V1]
    note = tmp / "prelude_arch_F_1.note"
    note.write_text("\n".join(rows) + "\n", encoding="utf-8")
    note.with_suffix(".brief").write_text(_BRIEF, encoding="utf-8")
    note.with_suffix(".trace").write_text("\n".join(trace) + "\n", encoding="utf-8")
    return note


def check_the_arch_trace_gives_bars_leads_families_and_canonical_roots(tmp_path: Path) -> None:
    piece = pb.read_piece(note=_compose(tmp_path, _ARCH))
    assert (piece.errors, piece.warnings) == (1, 2)
    assert {b: (t.fig_voice, t.family, t.chord, t.root_pc) for b, t in piece.traced.items()} == {
        1: (0, "spun_dialogue", "F:I", 5), 2: (0, "spun_dialogue", "F:vi", 2), 3: (1, "spun_dialogue", "F:IV", 10)}
    # F3 on F, D3 on D, Bb2 on Bb: every downbeat on its planned root, the sub-bar `2+1/2` slot never read.
    assert pb.bass_on_root(piece) == (3, 3)


def check_the_tree_trace_still_reads_as_before(tmp_path: Path) -> None:
    piece = pb.read_piece(note=_compose(tmp_path, _TREE))
    assert (piece.errors, piece.warnings) == (0, 1)
    assert {b: (t.fig_voice, t.root_pc) for b, t in piece.traced.items()} == {1: (0, 0), 2: (1, 7)}


def check_the_barline_move_reads_same_voice_seams_only(tmp_path: Path) -> None:
    piece = pb.read_piece(note=_compose(tmp_path, _ARCH))
    # bar 1 -> 2: |C5 - B4| = 1. Bar 2 -> 3 hands the figure to the bass: not a barline move.
    assert pb.barline_moves(piece) == [1]
    assert pb.barline_counts([1, 2, 3, 7, 8, 12]) == (6, 2, 2)    # <= 2: {1, 2}; F1's large (>= 8): {8, 12}


@pytest.mark.parametrize("trace", [
    _ARCH + _TREE[:1],                                                         # both modes
    [ln for ln in _ARCH if not ln.startswith("L2p")],                          # neither
    [ln.replace("bars 3-3", "bars 4-4") for ln in _ARCH],                      # phases leave bar 3 out
    [ln for ln in _ARCH if ln != "L2h Harmony bar 2 F vi T"],                  # a phase bar with no harmony slot
    [ln.replace("F IV PD", "F N6 PD") for ln in _ARCH],                        # a numeral the reader cannot read
    [ln for ln in _ARCH if not ln.startswith("Faults")],                       # no fault-count line
    _ARCH + [_ARCH_FAULTS],                                                    # two fault-count lines
    [ln.replace("bass-led", "alto-led") for ln in _ARCH],                      # a phase line it cannot read
])
def check_a_malformed_trace_is_refused(tmp_path: Path, trace: list[str]) -> None:
    with pytest.raises(AssertionError):
        pb.read_piece(note=_compose(tmp_path, trace))
