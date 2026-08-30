# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""Compose a woven piece from a certified complex and write it for the ear (design nvoice_weave_realizer).

Pipeline entry for the dep-b weave realizer: build the complex, compile the itinerary (Step 2/3),
run the grammar-rest pass (Step 4), assert the surface is hard-fault clean (the E010 precondition),
report the perceptual measurements (Step 5), and write a .mid. This session composes the Example-A
complex; ``--from-library`` (once the dep-a library lands) will load a certified triple instead.
"""
import argparse
from pathlib import Path

from weave.weave_complex import example_a
from weave.weave_gate import gate_faults
from weave.weave_measure import measure
from weave.weave_note import to_notes
from weave.weave_plan import compose_and_gate
from weave.weave_render_midi import write_surface_midi
from weave.weave_rest_pass import grammar_rest_pass

_TARGETS: str = ("mined: rest ~10/voice, cells 6.75/5.75/2.75 (bass shortest), "
                 "dovetail 10-14%, lead-switch ~0.5, inner holds most, gaps top~7/bottom~12")


def main() -> None:
    parser = argparse.ArgumentParser(description="Compose a woven Example-A piece.")
    parser.add_argument("--out", required=True, help="output .mid path")
    parser.add_argument("--tempo", type=int, default=88, help="tempo (bpm)")
    args = parser.parse_args()

    cx = example_a()
    placed = grammar_rest_pass(cx=cx, placed=compose_and_gate(cx))
    faults = gate_faults(notes=to_notes(placed, cx.key), metre=cx.metre, compass=cx.compass)
    assert not faults, f"surface not clean after rest pass: {[(f.kind, str(f.onset)) for f in faults]}"

    stats = measure(placed, cx.metre, len(cx.lines))
    print(f"WOVEN: {len(placed)} notes, {stats['bars']} bars, 0 hard faults")
    print(f"  {_TARGETS}")
    for key in ("rest_pct", "cell_beats_median", "dovetail_all_attack_pct",
                "busiest_switch_per_bar", "subject_tenure_spans", "hold_share_pct",
                "median_midi", "top_pair_gap_median", "bottom_pair_gap_median", "apex_midi"):
        print(f"  {key}: {stats[key]}")

    out = Path(args.out)
    write_surface_midi(placed=placed, metre=cx.metre, key=cx.key, path=out, tempo_bpm=args.tempo)
    print(f"wrote {out} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
