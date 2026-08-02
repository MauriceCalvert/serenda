"""Guards for the `.note` reader and its metre recovery.

The engine writes a HEADERLESS `.note` (`subject_writer_midi.write_note`,
`exordium_buildmid._write_note`): no `## key value` block, so no metre. The metre is
nonetheless present, encoded redundantly across (offset, bar, beat) by the writer's own
`bar = int(onset/bar_length) + 1`, and recovering it is decoding rather than guessing.

Which makes the reject fixtures the point. A recovery that cannot be wrong is a
recovery that will silently mis-bar a file, so every check below that ends in a throw is
load-bearing: a contradictory bar column, a caller-supplied metre that does not explain
the rows, a file with nothing past bar 1. `verify` runs on EVERY row whichever source
supplied the metre, so a wrong answer is impossible to accept quietly.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from analysis.io.note_metre import Metre, bar_span, beat_span, recover, verify
from analysis.io.note_reader import load_note, parse_text

# A headerless engine bar of semiquavers in 4/4: offset, midi, duration, track, bar, beat.
_ENGINE = "offset,midi,duration,track,bar,beat,pitch\n" + "\n".join(
    f"{k / 16:g},{60 + (k % 4)},0.0625,0,{k // 16 + 1},{(k % 16) / 4 + 1:.2f},C4"
    for k in range(64))
# The samples dialect: a `## key value` header and the wider column set.
_SAMPLES = ("## sourceFile E:\\x.mid\n## timenum 3\n## timeden 8\n"
            "offset,midi,duration,track,length,bar,beat,pitch,lyric\n" + "\n".join(
                f"{k * 0.125:g},{60 + k % 3},0.125,0,,{k // 3 + 1},{k % 3 + 1:.2f},C4,"
                for k in range(24)))


def _write(tmp_path, text: str, name: str = "x.note") -> str:
    path = tmp_path / name
    path.write_text(text, encoding="ascii")
    return str(path)


def _marks(text: str) -> list:
    _header, rows = parse_text(text)
    return [(Fraction(r["offset"]), int(r["bar"]), float(r["beat"])) for r in rows]


# --------------------------------------------------------------- recovery

def check_the_headerless_engine_metre_is_recovered() -> None:
    """The whole point: a file that states no metre still yields one, exactly."""
    assert recover(_marks(_ENGINE)) == Metre(num=4, den=4)


def check_a_compound_metre_is_recovered_too() -> None:
    """Nothing here assumes 4/4 -- the denominator comes from the beat column."""
    marks = [(Fraction(k, 8), k // 3 + 1, float(k % 3 + 1)) for k in range(24)]
    assert recover(marks) == Metre(num=3, den=8)


def check_bar_span_is_the_tightest_length_the_bars_admit() -> None:
    assert bar_span(_marks(_ENGINE)) == Fraction(1)


def check_beat_span_reads_the_denominator() -> None:
    assert beat_span(_marks(_ENGINE)) == pytest.approx(0.25)


# --------------------------------------------------------------- reject fixtures

def check_a_contradictory_bar_column_is_refused() -> None:
    """REJECT: bars that no single length explains must throw, not pick one."""
    marks = [(Fraction(0), 1, 1.0), (Fraction(1), 2, 1.0), (Fraction(2), 9, 1.0)]
    with pytest.raises(AssertionError, match="self-contradictory"):
        bar_span(marks)


def check_a_file_that_never_leaves_bar_one_is_refused() -> None:
    """REJECT: with no second bar there is no length to derive, and guessing one would
    mis-bar everything downstream."""
    with pytest.raises(AssertionError, match="every row sits in bar 1"):
        bar_span([(Fraction(k, 16), 1, 1.0) for k in range(8)])


def check_a_wrong_caller_metre_is_refused(tmp_path) -> None:
    """REJECT, and the important one: an EXPLICIT metre is verified like any other. A
    caller who passes 3/4 for a 4/4 file is told, rather than silently analysing music
    barred wrongly."""
    with pytest.raises(AssertionError, match="puts offset"):
        load_note(_write(tmp_path, _ENGINE), metre=(3, 4))


def check_verify_accepts_the_metre_it_recovered(tmp_path) -> None:
    marks = _marks(_ENGINE)
    verify(marks, recover(marks))


def check_a_missing_column_is_refused(tmp_path) -> None:
    with pytest.raises(AssertionError, match="lacks columns"):
        load_note(_write(tmp_path, "offset,midi\n0,60"))


def check_an_empty_file_is_refused(tmp_path) -> None:
    with pytest.raises(AssertionError, match="no note rows"):
        load_note(_write(tmp_path, "offset,midi,duration,track,bar,beat,pitch"))


def check_a_missing_file_is_refused() -> None:
    with pytest.raises(AssertionError, match="is not a file"):
        load_note("nowhere/at/all.note")


# --------------------------------------------------------------- the piece it returns

def check_both_dialects_load(tmp_path) -> None:
    """One reader, two dialects: the samples header supplies its own metre, the engine
    file has its recovered, and both come back as the harness's own Piece."""
    engine = load_note(_write(tmp_path, _ENGINE, "e.note"))
    samples = load_note(_write(tmp_path, _SAMPLES, "s.note"))
    assert (engine.header["timenum"], engine.header["timeden"]) == ("4", "4")
    assert (samples.header["timenum"], samples.header["timeden"]) == ("3", "8")
    assert len(engine.rows) == 64 and len(samples.rows) == 24


def check_offsets_are_exact_not_floated(tmp_path) -> None:
    """Offsets are parsed as Fractions of the written text, so the bar arithmetic
    carries no accumulated float error across a long piece."""
    piece = load_note(_write(tmp_path, _ENGINE))
    assert piece.rows[1].offset == 0.0625
    assert piece.rows[16].bar == 2


def check_the_header_states_the_resolved_metre(tmp_path) -> None:
    """Whatever the file said, the header the harness sees carries the VERIFIED metre --
    so a downstream digest reading `timenum` can never disagree with the bars."""
    piece = load_note(_write(tmp_path, _ENGINE), metre=(4, 4))
    assert piece.header["timenum"] == "4" and piece.header["timeden"] == "4"
