"""M3c.1: the metric class a library pair sounds in its own lines (`subject_generator.subject_dcp_class`).

Two committed rows of the invention's line frame are the fixtures (their subject and countersubject are frozen data,
not composed output): `subject_C_10_465` sounds octave members in every seat (its entries carried 28 members over two
composed pieces, M3 understand S3), `subject_C_10_459` none.
"""
from pathlib import Path
from types import SimpleNamespace

import yaml

from subject_generator.subject_dcp_class import pair_class_count
from subject_generator.subject_dcp_render import pair_from_survivor

_FRAME: Path = Path(__file__).resolve().parents[1] / "data" / "counterpoint" / "subjects" / "4-4_1bar_bar_2v_line"


def _count(stem: str) -> int:
    manifest = yaml.load((_FRAME / "subject_prizes.yaml").read_text(encoding="utf-8"), Loader=yaml.CSafeLoader)
    row = next(r for r in manifest["subjects"] + manifest.get("prizes", []) if r.get("stem") == stem)
    pair, _ = pair_from_survivor(row, manifest["frame"])
    other: str = "C" if pair.home_key.endswith("m") else "Am"
    return pair_class_count(pair=pair, brief=SimpleNamespace(home_key=pair.home_key, subject_key_path=[other]))


def check_a_row_whose_lines_sound_the_class_counts_it() -> None:
    """MUST REJECT (count above zero): the row whose octaves recur at every statement."""
    assert _count("subject_C_10_465") > 0


def check_a_clean_row_counts_nothing() -> None:
    """MUST PASS (zero): N2's C/1000 row, whose entries carry no member."""
    assert _count("subject_C_10_459") == 0


def check_an_arrival_heard_in_every_seat_counts_once() -> None:
    """The octaves of `subject_C_10_465` sound in the statement both ways, the derivative and the second entry: each
    arrival counts once, so the total stays at the row's distinct arrivals (2), not four times that."""
    assert _count("subject_C_10_465") == 2
