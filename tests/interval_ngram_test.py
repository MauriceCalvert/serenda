"""Plagiarism gate tests (E007: every rule is exercised by a fixture it must
reject and one it must pass). Fixtures are fabricated micro-files under
tests/fixtures/plagiarism/ -- the unit tests never touch samples_full.

Calibration coverage: the planted mixed-rhythm quote (+3 semitones, durations
doubled) FAILS as a unique-source 8-pair window; a 13-note uniform phrase
unique to one witness FAILS at the 12-pair uniform bar; the same-length
phrase planted in TWO witness files PASSES as generic (2 groups); a 9-note
uniform excerpt PASSES (below the uniform bar); the head-quote fixture proves
the head rule ignores ratios. Figuration machinery (all planted UNIQUELY in
one witness, so only the whitelist can save them): an octave-rocking pedal,
a paired-note ascent, and an edge-leap scale sweep PASS, while a melodic
phrase with an INTERIOR leap still FAILS -- the edge tolerance never eats
interior leaps.
"""

from fractions import Fraction
from pathlib import Path

import pytest

from checker.figuration_whitelist import is_whitelisted
from checker.interval_ngram import (
    IntervalPair, ScanReport, UNIFORM_NGRAM_WINDOW, WitnessIndexes,
    _window_grams, build_witness_indexes, encode_pairs, find_head_quotes,
    find_window_matches, witness_group,
)
from checker.note_stream_reader import NoteRow, VoiceRows, read_voices
from tools.plagiarism_scan import load_witnesses, main

_WITNESS_DIR: Path = Path(__file__).parent / "fixtures" / "plagiarism" / "witness"
_GENERATED: Path = Path(__file__).parent / "fixtures" / "plagiarism" / "generated"

_WITNESSES: dict[str, VoiceRows] = load_witnesses(directory=_WITNESS_DIR)
_INDEXES: WitnessIndexes = build_witness_indexes(witnesses=_WITNESSES)


def check_reader_serves_both_dialects() -> None:
    witness: VoiceRows = _WITNESSES["witness_micro"]
    assert list(witness) == [500] and len(witness[500]) == 117
    row_175: NoteRow = next(r for r in witness[500] if r.onset == Fraction(7, 4))
    assert row_175.bar == 2, "metre-derived bar must override the broken column"
    generated: VoiceRows = read_voices(path=_GENERATED / "fresh.note")
    assert list(generated) == [0, 1], "engine dialect: one entry per track"
    assert generated[1][4].bar == 2, "headerless dialect trusts the bar column"


def check_encode_pairs_is_exact() -> None:
    rows: list[NoteRow] = [
        NoteRow(onset=Fraction(0), midi=60, duration=Fraction(3, 32), bar=1),
        NoteRow(onset=Fraction(3, 32), midi=67, duration=Fraction(1, 32), bar=1),
        NoteRow(onset=Fraction(1, 8), midi=64, duration=Fraction(1, 4), bar=1),
    ]
    assert encode_pairs(rows=rows) == (
        IntervalPair(interval=7, ratio=Fraction(1, 3)),
        IntervalPair(interval=-3, ratio=Fraction(8, 1)),
    )


def check_whitelist_scope() -> None:
    assert (is_whitelisted(intervals=(2, 2, 1, 2, 2, 2, 1, 2))          # plain scale
            and is_whitelisted(intervals=(-3, -4, -5, -3, -4, -5, -4, -3)))  # arpeggio
    assert (is_whitelisted(intervals=(0, 2, 0, 2, 0, 1, 0, 2))          # paired ascent
            and is_whitelisted(intervals=(12, 2, 2, 1, 2, 2, 2, -12))   # edge leaps
            and is_whitelisted(intervals=(12, -12, 12, -12, 12, -12, 12, -12)))  # 2 pitches
    assert not is_whitelisted(intervals=(2, 2, 2, 7, 2, 2, 1, 2)), \
        "an INTERIOR leap disqualifies: melody, not machinery"
    assert not is_whitelisted(intervals=(12, 12, 2, 1, 2, 2, 1, 12)), \
        "3 edge leaps exceed the 2-interval drop budget"
    assert not is_whitelisted(intervals=(1, 2, 3, 1, 2, 3, 1, 2)), "mixed step+triad"


def check_witness_grouping() -> None:
    assert witness_group(stem="1256_Keyboard_Concerto") == witness_group(
        stem="1697_Violin_Concerto"), "BWV1054/BWV1042 are one movement"
    assert witness_group(stem="1252_Keyboard_Concerto") == "1252_Keyboard_Concerto"


def check_planted_mixed_quote_fails() -> None:
    report: ScanReport = find_window_matches(
        voices=read_voices(path=_GENERATED / "quote_planted.note"), indexes=_INDEXES)
    assert len(report.quotes) == 1, "exactly the planted window must match"
    match = report.quotes[0]
    assert (match.voice, match.bar, match.onset, match.pairs) == (1, 3, Fraction(2), 8)
    assert match.groups == ("witness_micro",), "unique source"
    assert (match.location.bar, match.location.onset) == (3, Fraction(2))


def check_fresh_material_passes() -> None:
    voices: VoiceRows = read_voices(path=_GENERATED / "fresh.note")
    report: ScanReport = find_window_matches(voices=voices, indexes=_INDEXES)
    assert report.quotes == () and report.generics == ()
    assert find_head_quotes(voices=voices, indexes=_INDEXES) == []


def check_figuration_machinery_passes_but_stays_indexed() -> None:
    for stem in ("scale_run", "pedal_rock", "paired_scale", "octave_sweep"):
        voices: VoiceRows = read_voices(path=_GENERATED / f"{stem}.note")
        hits = [gram for _, gram in
                _window_grams(rows=voices[0], size=UNIFORM_NGRAM_WINDOW)
                if gram in _INDEXES.uniform]
        assert hits, f"{stem}: must be IN the witness index (else this proves nothing)"
        assert all(is_whitelisted(intervals=tuple(p.interval for p in g))
                   for g in hits), stem
        assert find_window_matches(voices=voices, indexes=_INDEXES).quotes == (), stem


def check_interior_leap_melody_still_fails() -> None:
    report: ScanReport = find_window_matches(
        voices=read_voices(path=_GENERATED / "interior_leap.note"), indexes=_INDEXES)
    assert len(report.quotes) == 2, "edge tolerance must never eat interior leaps"
    assert all(q.pairs == 12 and q.groups == ("witness_micro",) for q in report.quotes)


def check_uniform_rule_needs_thirteen_notes() -> None:
    long_report: ScanReport = find_window_matches(
        voices=read_voices(path=_GENERATED / "uniform_quote.note"), indexes=_INDEXES)
    assert len(long_report.quotes) == 2, "13+ uniform notes -> unique-source FAIL"
    assert all(q.pairs == UNIFORM_NGRAM_WINDOW and q.groups == ("witness_micro",)
               for q in long_report.quotes)
    short_report: ScanReport = find_window_matches(
        voices=read_voices(path=_GENERATED / "uniform_short.note"), indexes=_INDEXES)
    assert short_report.quotes == () and short_report.generics == (), \
        "9 uniform notes are below the 12-interval uniform bar"


def check_two_group_window_is_generic() -> None:
    report: ScanReport = find_window_matches(
        voices=read_voices(path=_GENERATED / "uniform_generic.note"), indexes=_INDEXES)
    assert report.quotes == (), "a 2-group window must not fail"
    assert len(report.generics) == 2
    assert report.generics[0].groups == ("witness_micro", "witness_micro2")


def check_head_quote_fails_on_intervals_alone() -> None:
    voices: VoiceRows = read_voices(path=_GENERATED / "head_quote.note")
    heads = find_head_quotes(voices=voices, indexes=_INDEXES)
    assert len(heads) == 2, "two overlapping 6-interval grams match the head"
    assert (heads[0].voice, heads[0].bar) == (0, 1)
    assert heads[0].location.witness == "witness_micro" and heads[0].location.bar == 1
    assert find_window_matches(voices=voices, indexes=_INDEXES).quotes == (), \
        "ratios differ, so only the head rule may fire"


def check_missing_or_empty_witness_dir_throws(tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="is missing"):
        load_witnesses(directory=tmp_path / "absent")
    with pytest.raises(AssertionError, match="no .note files"):
        load_witnesses(directory=tmp_path)


def check_cli_exit_codes() -> None:
    witness_arg: list[str] = ["--witnesses", str(_WITNESS_DIR)]
    assert main(argv=[str(_GENERATED / "quote_planted.note")] + witness_arg) == 1
    assert main(argv=[str(_GENERATED / "interior_leap.note")] + witness_arg) == 1
    assert main(argv=[str(_GENERATED / "fresh.note"),
                      str(_GENERATED / "pedal_rock.note"),
                      str(_GENERATED / "octave_sweep.note"),
                      str(_GENERATED / "uniform_generic.note")] + witness_arg) == 0
