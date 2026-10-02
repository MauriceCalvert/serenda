# lawcheck: M008 analysis tool -- M3c.3 (a): the library rows the unresolved-leading-note gate refuses, per frame
"""library_leading_note_census -- per 2-voice frame, every listed row (`subject_source_dcp_select._library_rows`) whose
home-key statement or second entry (as each SOUNDS, stored alterations included) carries a raised leading note
against its natural within a beat, resolving or not (M3c.3 (A)) (`counterpoint.false_relation.leading_note_relations`;
M3c.3 design_v2.md S1). A measurement, no write.

    .venv\\Scripts\\python.exe tools\\library_leading_note_census.py <library root> [--frames 4-4_1bar_bar_2v,...]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import yaml

from counterpoint.certify import second_entry_notes
from counterpoint.false_relation import leading_note_relations
from subject_generator.subject_dcp_render import pair_from_survivor
from subject_generator.subject_dcp_statement_gate import realise_statement_notes
from subject_source_dcp_select import _library_rows
from theory.metre import beat_length

FRAMES = ("4-4_1bar_bar_2v", "4-4_2bar_bar_2v", "4-4_1bar_bar_2v_line", "4-4_2bar_bar_2v_line")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("root", type=Path)
    ap.add_argument("--frames", default=",".join(FRAMES))
    ns = ap.parse_args(argv)
    for frame in ns.frames.split(","):
        path = ns.root / frame / "subject_prizes.yaml"
        manifest = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
        rows = minor = 0
        hits: list[str] = []
        for row in _library_rows(manifest=manifest, manifest_path=path):
            pair, _ = pair_from_survivor(row, manifest["frame"])
            rows += 1
            minor += pair.home_key.endswith("m")
            beat = beat_length(metre=pair.metre)
            home = realise_statement_notes(
                subject_degrees=pair.subject_degrees, subject_durations=pair.subject_durations,
                subject_pitch_levels=pair.subject_pitch_levels, cs_degrees=pair.cs1_degrees,
                cs_durations=pair.cs1_durations, cs_pitch_levels=pair.cs1_pitch_levels, key=pair.home_key,
                metre=pair.metre, subject_alteration=pair.subject_alteration, cs_alteration=pair.cs1_alteration)
            where = [w for w, notes in (("statement", home), ("answer", second_entry_notes(pair)))
                     if leading_note_relations(notes, beat)]
            if where:
                hits.append(f"{row.get('stem')} ({pair.home_key}: {'+'.join(where)})")
        print(f"{frame}: rows {rows} (minor {minor}), refused {len(hits)}")
        for h in hits:
            print(f"  {h}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
