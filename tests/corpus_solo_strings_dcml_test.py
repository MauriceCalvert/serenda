"""The cello's comparator: a DCML score read in NOTATED order (`tools/corpus/solo_strings_audit_dcml.py`).

dcml_programme.md S5. Synthetic TSVs only -- the DCML corpus is external and never in the repository.
MUST-REJECT: a movement name that matches no DCML movement or two of them, and a missing table, each
refused with an assert. The falsifier for the design: a movement whose only repeat sign closes it is
read at its NOTATED length, never expanded -- a reader that walked DCML's `next` would double it.
"""
from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "corpus"))
from solo_strings_audit_dcml import dcml_name, read_dcml_comparator  # noqa: E402

_NAME = "BWV1007_05_MenuetI"


def _tsv(path: Path, header: list[str], rows: list[list[str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join("\t".join(r) for r in [header, *rows]) + "\n", encoding="utf-8")


def _movement(root: Path, name: str = _NAME) -> None:
    """A 3/4 movement: a crotchet pickup (mc 1), then two bars, a repeat over bars 1-2 (mc 2-3)."""
    _tsv(root / "measures" / f"{name}.measures.tsv",
         ["mc", "mn", "keysig", "timesig", "act_dur", "repeats", "next"],
         [["1", "0", "1", "3/4", "1/4", "firstMeasure", "2"],
          ["2", "1", "1", "3/4", "3/4", "start", "3"],
          ["3", "2", "1", "3/4", "3/4", "end", "2, -1"]])
    _tsv(root / "notes" / f"{name}.notes.tsv",
         ["mc", "mc_onset", "duration", "midi", "tied", "chord_id", "gracenote", "staff", "voice"],
         [["1", "0", "1/4", "50", "", "0", "", "1", "1"],
          ["2", "0", "1/4", "43", "", "1", "", "1", "1"],
          ["2", "0", "1/4", "59", "", "1", "", "1", "1"],
          ["2", "1/4", "1/16", "60", "", "2", "acciaccatura", "1", "1"],
          ["2", "1/2", "1/4", "57", "1", "3", "", "1", "1"],
          ["3", "0", "1/4", "57", "-1", "4", "", "1", "1"],
          ["3", "1/4", "1/2", "55", "", "5", "", "1", "1"]])
    _tsv(root / "chords" / f"{name}.chords.tsv", ["chord_id", "articulation"],
         [["1", "ornamentTrill"], ["3", ""], ["5", "staccato"]])


def check_the_score_is_read_in_notated_order(tmp_path: Path) -> None:
    _movement(tmp_path)
    score = read_dcml_comparator(tmp_path, _NAME)
    assert (score.pickup, score.first_bar, score.played) == (Fraction(1), Fraction(3), Fraction(7))
    notes = [(n.onset, n.end, n.pitch, n.ornaments) for n in score.notes]
    assert notes == [
        (Fraction(0), Fraction(1), 50, ()),
        (Fraction(1), Fraction(2), 43, ("ornamentTrill",)),      # the chord's ornament on every member
        (Fraction(1), Fraction(2), 59, ("ornamentTrill",)),
        (Fraction(2), Fraction(9, 4), 60, ("grace",)),
        (Fraction(3), Fraction(5), 57, ()),                     # tied across the bar line: ONE note
        (Fraction(5), Fraction(7), 55, ())]                     # staccato is not an ornament


def check_a_repeat_is_reported_never_expanded(tmp_path: Path) -> None:
    _movement(tmp_path)
    score = read_dcml_comparator(tmp_path, _NAME)
    assert score.repeat_spans == (Fraction(6),)                  # bars 1-2, start sign to end sign
    assert score.played == Fraction(7)                           # pickup + two bars, not 13 quarters
    assert score.metres == ("m0 3/4",) and score.fifths == (1,)


def check_a_movement_is_named_by_its_triple_or_refused(tmp_path: Path) -> None:
    _movement(tmp_path)
    assert dcml_name(tmp_path, "1007", 5) == _NAME
    with pytest.raises(AssertionError, match="want exactly one"):
        dcml_name(tmp_path, "1007", 6)
    _movement(tmp_path, "BWV1007_05_MenuetIbis")
    with pytest.raises(AssertionError, match="want exactly one"):
        dcml_name(tmp_path, "1007", 5)


def check_a_missing_table_is_refused(tmp_path: Path) -> None:
    _movement(tmp_path)
    (tmp_path / "chords" / f"{_NAME}.chords.tsv").unlink()
    with pytest.raises(AssertionError, match="no DCML table"):
        read_dcml_comparator(tmp_path, _NAME)
