"""Mine a slice's ENTRY FLOOR: how low the lower voice goes when it leads an entry (#0414).

    python tools/research/mine_entry_register.py --db <canonical.db> --slice <name>

Writes `data/mined/<slice>/entry_register.yaml`. For every two-voice movement of the staged slice,
each EXACT entry (`analysis.form.entry_population`) that the LOWER voice leads is read over the
opening of its own statement -- the notes that voice STRIKES from the entry for one bar of the
movement's metre, or for one subject length (`analysis.form.subject_length_read`) when the subject
is shorter -- and its lowest note is taken. `lower_led_entry_floor` is the lowest of those: the
floor Bach himself writes when his bass opens a statement.

Why that window, measured: a bar alone reaches past a short subject into whatever follows it --
BWV 772's last head restatement (bar 21, a half-bar subject) then reports the final cadence's C2
(36) as an entry note; the whole subject alone reaches through a long one -- BWV 802's six-bar
subject reports a C2 five bars on, and BWV 773's two-bar subject its closing bass. The planner's
imitative entries state a one-bar subject in the invention and the duetto, so the first bar of
Bach's statement is the like-for-like read. Inventions 38 (BWV 781 bar 28), Duetti 41 (BWV
803). A work with no stated subject length is counted out by name.

It exists because the entry planner's lead is seated inside the left hand's PLANNING floor
(`tessitura_low`, a soft L003 hint, `playability.md` S5), ranked above every other criterion, so a
bass subject that would VISIT below it for one note could never drop for its entry the way Bach's
does -- at a lower-voice-led entry his bass sits a median 1.5 semitones under its own home and his
partner holds its home (#0414, 2026-09-23). The coordinator's OD-C ruling of 2026-09-23 allows the
lead that visit, down to the floor this table states and never below the instrument.

NO PLANNER READS IT TODAY. #0414's pair decision read it (the lead yields first, down to this
floor; the partner second) and was built, measured and REVERTED the same day on its first follow-on
faults -- the moved voice leaped into and out of neighbours that seat themselves blind to it (a
transform rep, the certified exchange, a cadence). The table stays as the corpus fact the next
attempt starts from; #0414's 2026-09-23 section holds the measurement.

The upper voice is the actuator with the higher mean pitch (`movement_voices.mean_midi`): the
actuator ordinal is MIDI order and says nothing about register. A movement without exactly two
actuators, or without one metre, is counted out BY NAME.

A010: argv is read here through `analysis.io.tool_args`. Both flags are REQUIRED (L021); the out
path is DERIVED from `analysis.io.paths.mined_dir`, never taken from argv.
"""
# lawcheck: M008 a mining tool -- read, measure, render, one function each; the renderer sits
# beside the measurement it states so the two cannot drift.
import os
import sqlite3
import sys
from fractions import Fraction
from pathlib import Path

from analysis.form.entry_population import POPULATION_ROLES, bar_of, entries_from_rows
from analysis.form.subject_length_read import subject_lengths
from analysis.io.corpus_provenance import require_current_interpret, stamp_of
from analysis.io.mined_report import render_head, render_rows
from analysis.io.mined_slice import slice_movements, work_sort_key, works_to_movements
from analysis.io.movement_voices import mean_midi, metre_or_refusal, voice_rows
from analysis.io.paths import mined_dir
from analysis.io.tool_args import required_flag
from theory.metre import bar_length

_USAGE: str = "python tools/research/mine_entry_register.py --db <canonical.db> --slice <name>"
_THEME_SQL: str = ("SELECT off_lo, actuator, role, confidence FROM tTheme "
                   "WHERE movement = ? ORDER BY off_lo")
_OUT: str = "entry_register.yaml"


def _statement_floor(rows: list[tuple[Fraction, Fraction, int]], lo: Fraction,
                     hi: Fraction) -> int | None:
    """The lowest pitch the voice STRIKES in [lo, hi) -- its own statement, not a note held in
    from what came before -- or None when it strikes nothing there."""
    struck: list[int] = [midi for onset, _dur, midi in rows if lo <= onset < hi]
    return min(struck) if struck else None


def _movement(conn: sqlite3.Connection, *, work: str, movement: int,
              span: Fraction | None) -> tuple[list[list], str | None]:
    """(evidence rows `[work, bar, lowest]` for each lower-led exact entry, refusal or None)."""
    metre = metre_or_refusal(conn, movement)
    if isinstance(metre, str):
        return [], metre
    if span is None:
        return [], "no_subject_length"
    voices = voice_rows(conn, movement)
    if len(voices) != 2:
        return [], f"{len(voices)}_actuators"
    lower: str = min(voices, key=lambda label: mean_midi(voices[label]))
    bar: Fraction = bar_length(metre=metre)
    theme = [row for row in conn.execute(_THEME_SQL, (movement,)) if row[2] in POPULATION_ROLES]
    out: list[list] = []
    for entry in entries_from_rows(rows=theme, runs=(), bar_length=bar):
        if not entry.exact or entry.actuator is None or str(entry.actuator) != lower:
            continue
        floor = _statement_floor(voices[lower], entry.off_lo, entry.off_lo + min(bar, span))
        assert floor is not None, (
            f"{work}: the lower voice leads an entry at {entry.off_lo} and strikes nothing in its "
            f"statement -- the corpus labels an entry its notes do not state")
        out.append([work, bar_of(off_lo=entry.off_lo, bar_length=bar), floor])
    return out, None


def mine(*, db: Path, slice_name: str) -> dict:
    """Every lower-led exact entry of the staged slice, with its statement's lowest note."""
    assert db.is_file(), f"corpus DB not found: {db}; usage: {_USAGE}"
    conn = sqlite3.connect(f"file:{db}?mode=ro", uri=True)
    require_current_interpret(conn, str(db))
    by_work = works_to_movements(slice_movements(conn=conn, db=str(db), slice_name=slice_name))
    stamp = stamp_of(conn, str(db))
    spans = subject_lengths(slice_name=slice_name)
    evidence: list[list] = []
    refused: list[list[str]] = []
    for work in sorted(by_work, key=work_sort_key):
        rows, refusal = _movement(conn, work=work, movement=by_work[work],
                                  span=spans[work][0] if work in spans else None)
        evidence.extend(rows)
        if refusal is not None:
            refused.append([work, refusal])
    conn.close()
    assert evidence, (
        f"slice {slice_name!r}: no lower-voice-led exact entry in any two-voice movement, so it "
        f"states no entry floor -- mine a slice whose bass leads entries")
    return {"stamp": stamp, "evidence": evidence, "refused": refused, "n_works": len(by_work)}


def render(*, result: dict, slice_name: str) -> str:
    """The artefact, hand-rolled (never yaml.dump)."""
    evidence: list[list] = result["evidence"]
    floor: int = min(row[2] for row in evidence)
    lines: list[str] = render_head(
        rel_path=f"data/mined/{slice_name}/{_OUT}",
        purpose=["The ENTRY FLOOR: the lowest note the lower voice strikes as it opens the subject",
                 "at an entry it leads (exact entries only) -- how far Bach's bass drops for its",
                 "entry, below the left hand's planning floor (tessitura_low, a soft hint; OD-C",
                 "ruling 2026-09-23). No planner reads it yet: #0414's pair decision did, and was",
                 "reverted on its follow-on faults (2026-09-23)."],
        regenerate=f"python tools/research/mine_entry_register.py --db <canonical.db> --slice {slice_name}",
        stamp=result["stamp"],
        population={"slice": slice_name, "works_in_slice": result["n_works"],
                    "lower_led_entries": len(evidence), "works_refused": len(result["refused"])},
        caveats=["One bar from each entry, or one subject length (subject_length.yaml) when "
                 "that is shorter; only the notes the lower voice strikes in it.",
                 "The floor is the MINIMUM over the slice, a stated extreme, not a draw."])
    lines.append(f"lower_led_entry_floor: {floor}")
    lines.append("refused:" if result["refused"] else "refused: []")
    lines.extend(render_rows(result["refused"], indent=2))
    lines.append("evidence:  # [work, bar, lowest lower-voice midi]")
    lines.extend(render_rows(sorted(evidence, key=lambda row: (row[2], row[0], row[1])), indent=2))
    return "\n".join(lines) + "\n"


def main(argv: list[str]) -> int:
    """CLI entry taking argv without the program name (A010)."""
    db = Path(required_flag(argv, "--db", usage=_USAGE))
    slice_name = required_flag(argv, "--slice", usage=_USAGE)
    result = mine(db=db, slice_name=slice_name)
    out = os.path.join(mined_dir(slice_name), _OUT)
    with open(out, "w", encoding="ascii", newline="\n") as handle:
        handle.write(render(result=result, slice_name=slice_name))
    print(f"{out}: {len(result['evidence'])} lower-led entries, {len(result['refused'])} refused")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
