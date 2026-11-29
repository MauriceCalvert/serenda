"""tools/research/mine_sequence_trio: the R15 per-bar readers, the chain and idiom tests, and their refusals.

Falsifiers first (E007): every validator is shown REJECTING a malformed input; every reader is shown both finding the
idiom it names on a hand-built bar and NOT finding it on the near miss. No corpus: pieces are assembled from TickNotes
through nvoice_corpus's own stream and bar geometry.
"""
from __future__ import annotations

import dataclasses
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mine_sequence_trio as st  # noqa: E402
import nvoice_corpus as nc  # noqa: E402

_PPQ = 480
_WHOLE = 4 * _PPQ
KEY = nc.MovementKey("BWV", "9999", 1)
OTHER = nc.MovementKey("BWV", "9998", 1)
SIXTEENTH = 1 / 16


def _stream(source: int, notes: list[tuple[float, float, int]]) -> nc.Stream:
    rows = [nc.TickNote(off, round(off * _WHOLE), round((off + dur) * _WHOLE), pitch, None) for off, dur, pitch in notes]
    return nc.stream_of(source, rows, _PPQ)


def _piece(voices: list[list[tuple[float, float, int]]], metre: tuple[int, int] = (4, 4)) -> nc.NVoicePiece:
    piece, _, _ = nc._assemble(KEY, 1, nc.FAMILY_STREAMS, metre, [_stream(i + 1, v) for i, v in enumerate(voices)])
    return piece


def _runner(bars: int, pitches: list[int]) -> list[tuple[float, float, int]]:
    return [(b + i * SIXTEENTH, SIXTEENTH, pitches[i % len(pitches)]) for b in range(bars) for i in range(16)]


def _suspension_trio() -> nc.NVoicePiece:
    """Top runs; the middle holds Bb3 over a C3 bass into beat 3 (a 7th) and steps to A3 (a 6th)."""
    middle = [(b + o, d, p) for b in range(2) for o, d, p in ((0.0, 0.25, 55), (0.25, 0.375, 58), (0.625, 0.375, 57))]
    return _piece([_runner(2, [72, 74, 76, 77, 79, 77, 76, 74]), middle, [(0.0, 1.0, 48), (1.0, 1.0, 48)]])


def _crossed_bass_trio() -> nc.NVoicePiece:
    """The same 7-6, with the register bass CROSSED above the middle at the beat: the bass leaps to C4 for the second
    half bar, so the middle's Bb3 lies 2 semitones under it and makes a 7th ABOVE it."""
    middle = [(b + o, d, p) for b in range(2) for o, d, p in ((0.0, 0.25, 55), (0.25, 0.375, 58), (0.625, 0.375, 57))]
    bass = [(b + o, 0.5, p) for b in range(2) for o, p in ((0.0, 48), (0.5, 60))]
    return _piece([_runner(2, [72, 74, 76, 77, 79, 77, 76, 74]), middle, bass])


def _shadow_trio() -> nc.NVoicePiece:
    """Top runs a rising scale; the middle strikes every other runner note a sixth below, moving with it."""
    runner = [72, 74, 76, 77, 79, 81, 83, 84, 86, 84, 83, 81, 79, 77, 76, 74]
    middle = [(b + i * 2 * SIXTEENTH, 2 * SIXTEENTH, runner[2 * i] - 8 - (runner[2 * i] % 12 in (4, 11)))
              for b in range(2) for i in range(8)]
    return _piece([_runner(2, runner), middle, [(0.0, 1.0, 48), (1.0, 1.0, 48)]])


# ---- validators refuse -------------------------------------------------------------------------------------------

def check_pair_motion_refuses_a_misaligned_voice_bar() -> None:
    good = _suspension_trio().bars[0][1]
    bad = nc.VoiceBar(onsets=(0.0, 0.25), pitches=(55,), coverage=1.0, median=55.0, lo=55, hi=55, unit_share=0.0,
                      onset_role=nc.ROLE_COMPANION, runner=False, role=nc.ROLE_COMPANION)
    with pytest.raises(AssertionError):
        st.pair_motion(good, bad)


def check_span_class_refuses_a_row_or_bar_without_length() -> None:
    for span, bar_len in ((0.0, 1.0), (-0.25, 1.0), (0.25, 0.0)):
        with pytest.raises(AssertionError):
            st.span_class(span, bar_len)


def check_share_and_idiom_test_refuse_hits_beyond_n() -> None:
    with pytest.raises(AssertionError):
        st.share(5, 4)
    with pytest.raises(AssertionError):
        st.IdiomTest("a", 5, 4, 0, 10)
    with pytest.raises(AssertionError):
        st.IdiomTest("a", 1, 4, -1, 10)


def check_measure_bar_refuses_four_voices() -> None:
    four = _piece([_runner(2, [84, 86]), [(0.0, 2.0, 72)], [(0.0, 2.0, 60)], [(0.0, 2.0, 48)]])
    with pytest.raises(AssertionError):
        st.measure_bar(four, (nc.chord_window(0.0, 2.0, 0, "major"),), 0, st.STRATUM_SEQUENCE)


def check_require_windows_refuses_empty_or_unordered_rows() -> None:
    with pytest.raises(AssertionError):
        st.require_windows(KEY, ())
    with pytest.raises(AssertionError):
        st.require_windows(KEY, (nc.chord_window(0.5, 0.5, 0, "major"), nc.chord_window(0.0, 0.5, 7, "major")))
    assert len(st.require_windows(KEY, (nc.chord_window(0.0, 1.0, 0, "major"),))) == 1


def check_chains_refuses_bars_of_two_movements() -> None:
    bars = [_trio_bar(KEY, 0, ()), _trio_bar(OTHER, 0, ())]
    with pytest.raises(AssertionError):
        st.chains(bars)


# ---- readers find the idiom, and not its near miss ------------------------------------------------------------------

def check_strong_beats_follow_head_metre() -> None:
    assert st.strong_beats(_suspension_trio(), 1) == (1.0, 1.5)
    six_eight = _piece([_runner(1, [72, 74, 76])[:12], [(0.0, 0.75, 55)], [(0.0, 0.75, 48)]], metre=(6, 8))
    assert st.strong_beats(six_eight, 0) == (0.0, 0.375)


def check_a_prepared_seventh_resolving_to_a_sixth_is_a_7_6_suspension() -> None:
    notes = [n for n in st.beat_notes(_suspension_trio(), 0) if n.rank == 1]
    beat3 = next(n for n in notes if abs(n.at - 0.5) < nc.EPS)
    assert (beat3.bass_kind, beat3.prepared, beat3.textbook) == ("7th", st.PREP_HELD, "7-6")
    downbeat = next(n for n in notes if abs(n.at) < nc.EPS)
    assert downbeat.bass_kind is None and downbeat.textbook is None


def check_a_struck_seventh_is_not_a_suspension() -> None:
    middle = [(b + o, d, p) for b in range(2) for o, d, p in ((0.0, 0.5, 55), (0.5, 0.125, 58), (0.625, 0.375, 57))]
    piece = _piece([_runner(2, [72, 74, 76, 77]), middle, [(0.0, 1.0, 48), (1.0, 1.0, 48)]])
    beat3 = next(n for n in st.beat_notes(piece, 0) if n.rank == 1 and abs(n.at - 0.5) < nc.EPS)
    assert beat3.bass_kind == "7th" and beat3.prepared == st.PREP_STRUCK and beat3.textbook is None


def check_the_bass_figure_is_directed_and_the_mutual_judgements_are_not() -> None:
    """`class_above` reads the interval a note makes ABOVE the bass (the suspension figure's own definition);
    `sounding_class` reads what two notes sound. abs() alone inverted the figure on a crossing."""
    assert (st.class_above(58, 60), st.sounding_class(58, 60)) == (10, 2)
    assert (st.class_above(60, 58), st.sounding_class(60, 58)) == (2, 2)
    assert (st.class_above(72, 60), st.sounding_class(72, 60)) == (0, 0)
    assert (st.class_above(65, 60), st.class_above(60, 65)) == (5, 7)   # a fourth up is a fifth down


def check_a_seventh_above_a_crossed_bass_is_still_a_7_6() -> None:
    beat3 = next(n for n in st.beat_notes(_crossed_bass_trio(), 0) if n.rank == 1 and abs(n.at - 0.5) < nc.EPS)
    assert (beat3.bass_kind, beat3.prepared, beat3.textbook) == ("7th", st.PREP_HELD, "7-6")
    assert not beat3.other_resolution


def check_pair_motion_counts_parallel_sixths_and_shadow_reads_them() -> None:
    piece = _shadow_trio()
    motion = st.pair_motion(piece.bars[0][0], piece.bars[0][1])
    assert motion.coattacks == 8 and motion.pairs == 7 and motion.parallel >= 4
    assert st.shadows(motion, voice_is_upper=False)
    held = _suspension_trio()
    assert not st.shadows(st.pair_motion(held.bars[0][0], held.bars[0][1]), voice_is_upper=False)


def check_contrary_motion_in_sixths_is_not_parallel() -> None:
    upper = nc.VoiceBar(onsets=(0.0, 0.125, 0.25), pitches=(72, 74, 72), coverage=1.0, median=72.0, lo=72, hi=74,
                        unit_share=0.0, onset_role=nc.ROLE_COMPANION, runner=False, role=nc.ROLE_COMPANION)
    lower = nc.VoiceBar(onsets=(0.0, 0.125, 0.25), pitches=(63, 65, 63), coverage=1.0, median=63.0, lo=63, hi=65,
                        unit_share=0.0, onset_role=nc.ROLE_COMPANION, runner=False, role=nc.ROLE_COMPANION)
    assert st.pair_motion(upper, lower).parallel == 2
    contrary = nc.VoiceBar(onsets=(0.0, 0.125, 0.25), pitches=(63, 62, 63), coverage=1.0, median=63.0, lo=62, hi=63,
                           unit_share=0.0, onset_role=nc.ROLE_COMPANION, runner=False, role=nc.ROLE_COMPANION)
    assert st.pair_motion(upper, contrary).parallel == 0


def check_runner_lean_finds_a_prepared_dissonance_against_the_runner() -> None:
    bass = [(b + o, d, p) for b in range(2) for o, d, p in ((0.0, 0.625, 50), (0.625, 0.375, 48))]
    piece = _piece([_runner(2, [72]), [(b + o, 0.25, 64) for b in range(2) for o in (0.0, 0.25, 0.5, 0.75)], bass])
    assert st.runner_lean(piece, 0, 2, 0)
    plain = [(b + o, 0.5, 48) for b in range(2) for o in (0.0, 0.5)]
    piece2 = _piece([_runner(2, [72]), [(b + o, 0.25, 64) for b in range(2) for o in (0.0, 0.25, 0.5, 0.75)], plain])
    assert not st.runner_lean(piece2, 0, 2, 0)


def check_measure_bar_reads_root_seventh_and_middle_class() -> None:
    piece = _suspension_trio()
    windows = (nc.chord_window(0.0, 0.5, 0, "major"), nc.chord_window(0.5, 0.5, 0, "dom7"),
               nc.chord_window(1.0, 1.0, 0, "major"))
    bar = st.measure_bar(piece, windows, 0, st.STRATUM_SEQUENCE)
    assert bar.config == "top" and bar.principal == 2 and bar.secondaries == (1,)
    assert bar.root_downbeat is True and bar.root_time == (1.0, 1.0)
    seventh = [s for s in bar.sevenths if s.carriers]
    assert len(seventh) == 1 and seventh[0].span_class == st.SPAN_HALF and seventh[0].carriers[0][:2] == (1, st.PREP_HELD)
    assert st.middle_class(bar) == st.MIDDLE_INDEPENDENT
    assert st.signatures(bar) == {"a": False, "b": False, "c": True}
    shadow_bar = st.measure_bar(_shadow_trio(), windows, 0, st.STRATUM_SEQUENCE)
    assert st.middle_class(shadow_bar) == st.MIDDLE_SHADOW and st.signatures(shadow_bar)["b"]


def _trio_bar(key: nc.MovementKey, bar: int, beats: tuple[st.BeatNote, ...]) -> st.TrioBar:
    return st.TrioBar(key=key, bar=bar, stratum=st.STRATUM_SEQUENCE, config="top", runner=0, principal=2,
                      secondaries=(1,), roles=("R", "C", "H"), pairs={}, shadow={1: False, 2: False},
                      lean={1: False, 2: False}, root_downbeat=True, root_time=(1.0, 1.0),
                      strong=(bar + 0.0, bar + 0.5), beats=beats, observed_beats=2, sevenths=())


def _suspension(bar: int, at: float) -> st.BeatNote:
    return st.BeatNote(rank=1, at=bar + at, bass_kind="7th", prepared=st.PREP_HELD, textbook="7-6",
                       other_resolution=False, length=0.5)


def check_chains_link_consecutive_strong_beats_only() -> None:
    bars = [_trio_bar(KEY, 0, (_suspension(0, 0.5),)), _trio_bar(KEY, 1, (_suspension(1, 0.0),)),
            _trio_bar(KEY, 3, (_suspension(3, 0.5),))]
    found = st.chains(bars)
    assert (KEY, 0, 1, 0.5) in found and (KEY, 1, 1, 1.0) in found
    assert (KEY, 3, 1, 3.5) not in found


def check_stratum_of_splits_sequence_baseline_and_excluded() -> None:
    assert st.stratum_of("D.sequence.down") == st.STRATUM_SEQUENCE
    assert st.stratum_of("D.trade") == st.STRATUM_BASELINE and st.stratum_of("") == st.STRATUM_BASELINE
    assert st.stratum_of("D.pedal") is None and st.stratum_of("D.close") is None


def check_the_se_does_not_collapse_at_a_share_of_zero_or_one() -> None:
    """The plain binomial SE is 0 at p in {0, 1}, where every positive difference cleared 2 SE at any n. The
    Agresti-Coull SE is positive there, so one hit out of one no longer beats a busy baseline."""
    assert st.IdiomTest("x", 0, 20, 0, 20).se > 0 and st.IdiomTest("x", 20, 20, 0, 20).se > 0
    assert not st.IdiomTest("thin", 1, 1, 6, 10).supported     # plain SE 0: difference .4 > 0 read as supported
    assert st.IdiomTest("wide", 5, 5, 0, 10).supported          # a real gap still clears the bound
    assert st.IdiomTest("x", 0, 20, 0, 20).record()["se_rule"] == "agresti_coull"


def check_strict_signatures_read_r15s_option_text_and_the_registered_ones_do_not() -> None:
    """b asks the bass to HOLD the root, c asks for a CHAIN: the registered signatures ask less, and the strict
    reading is measured beside them (R15 is owed; neither reading is re-decided here)."""
    shadowing = dataclasses.replace(_trio_bar(KEY, 0, (_suspension(0, 0.5),)), shadow={1: True, 2: False})
    struck_root = dataclasses.replace(shadowing, roles=(nc.ROLE_RUNNER, nc.ROLE_COMPANION, nc.ROLE_COMPANION))
    assert st.signatures(struck_root)["b"] and st.signatures(struck_root)["c"]
    strict = st.strict_signatures(struck_root, set())
    assert not strict[f"b{st.STRICT_SUFFIX}"] and not strict[f"c{st.STRICT_SUFFIX}"]
    held_root = dataclasses.replace(struck_root, roles=(nc.ROLE_RUNNER, nc.ROLE_COMPANION, nc.ROLE_HELD))
    both = st.strict_signatures(held_root, {(KEY, 0, 1, 0.5)})
    assert both[f"b{st.STRICT_SUFFIX}"] and both[f"c{st.STRICT_SUFFIX}"]
    assert both[f"a{st.STRICT_SUFFIX}"] == st.signatures(held_root)["a"]


def check_idiom_test_needs_more_than_two_se_over_baseline() -> None:
    assert st.IdiomTest("a", 10, 20, 5, 100).supported
    assert not st.IdiomTest("b", 3, 20, 2, 20).supported
    assert not st.IdiomTest("c", 0, 20, 0, 20).supported
    assert not st.IdiomTest("d", 5, 5, 0, 0).supported
    verdict = st.conclude([st.IdiomTest("a", 10, 20, 5, 100), st.IdiomTest("c", 18, 20, 5, 100),
                           st.IdiomTest("b", 3, 20, 2, 20)])
    assert verdict["supported"] == ["c", "a"] and verdict["favoured"] == "c"
    assert st.conclude([st.IdiomTest("b", 3, 20, 2, 20)])["favoured"] is None
