"""Repetition-gate tests (falsifiable, CLAUDE.md).

The validator ships with fixtures it MUST reject -- the four generated preludes
the operator flagged as repetitive (a literal loop in bars 28-31) -- and
fixtures it MUST pass -- the same generator's non-looping preludes and real Bach
openings. The synthetic unit cases pin each exemption (pedal, tremolo, sub-beat
arpeggiation, single restatement, transposing sequence) so the gate is proven to
fire on a rut and stay silent on the idioms a rut is confused with.
"""

import sys
from fractions import Fraction
from pathlib import Path

import mido
import pytest

from common.constants_ticks import TICKS_PER_WHOLE
from common.domain import Note
from common.note_parse import parse_note
from checker.repetition import RepetitionWarning, find_loops, find_loops_in_notes

# The .note loader lives in the pre-audition CLI (an edge adapter); reuse it.
# Alias off the `check_` prefix so pytest does not collect it as a test.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools" / "research"))
from repetition_cli import check_file as run_gate  # noqa: E402
from repetition_load import load_midi  # noqa: E402

_FIXTURES: Path = Path(__file__).parent / "fixtures" / "repetition"
# The real-Bach calibration corpus: the per-piece `.note` openings under `corpus/samples/bach`
# (CLAUDE.md, *Musical Analysis*). It replaces the retired `docs/Tier6_Reference/andante` tree this
# test pointed at until commit 22d8c337 deleted it -- since when the test asserted a path that
# exists nowhere and could never pass. `corpus/` is gitignored and MAIN-CHECKOUT only, so the test
# skips in a worktree exactly as the other corpus-backed tests do (canonical_roundtrip_test).
_BACH_OPENINGS: Path = Path(__file__).parent.parent / "corpus" / "samples" / "bach"
_METRE: tuple[int, int] = (4, 4)


def _voice(
    cells: list[int],
    dur: Fraction,
    start: Fraction = Fraction(0),
    voice: int = 0,
) -> list[Note]:
    """A single voice: pitches `cells` back to back, each of length `dur`."""
    notes: list[Note] = []
    onset: Fraction = start
    for pitch in cells:
        notes.append(Note(pitch=pitch, onset=onset, duration=dur, voice=voice, degree=1))
        onset += dur
    return notes


# --------------------------------------------------------------------------
# Synthetic unit cases: the gate must FIRE on a rut...
# --------------------------------------------------------------------------


def check_literal_loop_is_flagged() -> None:
    cell: list[int] = [67, 64, 72, 71, 69, 65, 62, 60]  # 8 distinct, ~1 bar of 8ths
    notes: list[Note] = _voice(cells=cell * 3, dur=Fraction(1, 8))
    warnings: list[RepetitionWarning] = find_loops_in_notes(notes=notes, metre=_METRE)
    assert len(warnings) == 1, warnings
    w: RepetitionWarning = warnings[0]
    assert w.voice == 0
    assert w.period_events == 8
    assert w.copies == 3
    assert w.start_bar == 1 and w.end_bar == 3, (w.start_bar, w.end_bar)


def check_loop_in_one_voice_flags_even_while_other_moves() -> None:
    # OR across voices: a looping hand is audible even under a live hand.
    loop: list[Note] = _voice(cells=[67, 64, 72, 71, 69, 65, 62, 60] * 3,
                              dur=Fraction(1, 8), voice=0)
    live: list[Note] = _voice(cells=list(range(48, 48 + 24)),
                              dur=Fraction(1, 8), voice=1)
    warnings = find_loops_in_notes(notes=loop + live, metre=_METRE)
    assert [w.voice for w in warnings] == [0], warnings


def check_looping_voice_is_flagged_in_either_register() -> None:
    """The gate is ROLE-BLIND: register decides nothing. The SAME cell looping
    under a live upper line and over a live lower line yields the same verdict.

    This is the falsifiable guard on finding #0351's closure (`wontfix`,
    2026-09-21): no voice may be spared for being the bass, and no heuristic may
    guess which voice is a ground. It fails the moment one is slipped in."""
    cell: list[int] = [55, 52, 60, 59, 57, 53, 50, 48]  # 8 distinct, ~1 bar of 8ths
    high_partner: list[Note] = _voice(cells=list(range(72, 72 + 24)),
                                      dur=Fraction(1, 8), voice=1)
    low_partner: list[Note] = _voice(cells=list(range(36, 36 + 24)),
                                     dur=Fraction(1, 8), voice=1)
    as_bass = find_loops_in_notes(
        notes=_voice(cells=cell * 3, dur=Fraction(1, 8), voice=0) + high_partner,
        metre=_METRE)
    as_treble = find_loops_in_notes(
        notes=_voice(cells=[p + 24 for p in cell] * 3, dur=Fraction(1, 8), voice=0)
        + low_partner,
        metre=_METRE)
    assert [w.voice for w in as_bass] == [0], as_bass
    assert [w.voice for w in as_treble] == [0], as_treble
    assert [(w.period_events, w.copies, w.start_bar, w.end_bar) for w in as_bass] == [
        (w.period_events, w.copies, w.start_bar, w.end_bar) for w in as_treble
    ], (as_bass, as_treble)


# --------------------------------------------------------------------------
# ...and stay SILENT on the idioms a rut is confused with.
# --------------------------------------------------------------------------


def check_pedal_point_is_not_flagged() -> None:
    notes = _voice(cells=[60] * 24, dur=Fraction(1, 8))  # 1 distinct pitch
    assert find_loops_in_notes(notes=notes, metre=_METRE) == []


def check_tremolo_is_not_flagged() -> None:
    notes = _voice(cells=[60, 67] * 12, dur=Fraction(1, 8))  # 2 distinct pitches
    assert find_loops_in_notes(notes=notes, metre=_METRE) == []


def check_subbeat_arpeggiation_is_not_flagged() -> None:
    # 4 distinct pitches but only a quarter-bar cell (sixteenths): chord-holding
    # figuration, not a bar-scale rut.
    notes = _voice(cells=[60, 64, 67, 72] * 8, dur=Fraction(1, 16))
    assert find_loops_in_notes(notes=notes, metre=_METRE) == []


def check_single_restatement_is_not_flagged() -> None:
    cell = [67, 64, 72, 71, 69, 65, 62, 60]
    notes = _voice(cells=cell * 2, dur=Fraction(1, 8))  # only 2 copies
    assert find_loops_in_notes(notes=notes, metre=_METRE) == []


def check_transposing_sequence_is_not_flagged() -> None:
    # Fortspinnung: the same shape restated a step higher each turn. The absolute
    # (pitch,duration) stream is never periodic, so the gate is immune.
    cell = [67, 64, 72, 71, 69, 65, 62, 60]
    notes: list[Note] = []
    onset = Fraction(0)
    for turn in range(4):
        for pitch in cell:
            notes.append(Note(pitch=pitch + 2 * turn, onset=onset,
                              duration=Fraction(1, 8), voice=0, degree=1))
            onset += Fraction(1, 8)
    assert find_loops_in_notes(notes=notes, metre=_METRE) == []


def check_empty_and_short_voices_are_safe() -> None:
    # Fewer than the minimum events: no verdict, no crash.
    notes = _voice(cells=[60, 62, 64], dur=Fraction(1, 4))
    assert find_loops({0: notes}, metre=_METRE, open_strings=None) == []


# --------------------------------------------------------------------------
# HARD gate: a 2-pitch oscillation (bariolage / drum / octave tremolo) is an
# idiom below a multi-bar span, but a real FIGURE is caught at any span, and a
# multi-bar 2-pitch DRONE is still a rut (operator ruling 2026-07-12, #0158).
# Each exemption is paired with the fixture the same rule must still catch (E007).
# --------------------------------------------------------------------------


def check_hard_short_octave_bariolage_is_not_flagged() -> None:
    """Two bars of an octave oscillation (C5<->C4) -- a genuine bariolage/drum
    idiom, 2 distinct pitches under the multi-bar span floor -- is spared."""
    notes = _voice(cells=[72, 60] * 8, dur=Fraction(1, 8))  # 16 eighths = 2 bars
    assert find_loops_in_notes(notes=notes, metre=_METRE, hard=True) == []


def check_hard_multibar_octave_drone_is_flagged() -> None:
    """...but the SAME octave oscillation droning for three bars IS a rut -- the
    exemption must not swallow the multi-bar drone (E007)."""
    notes = _voice(cells=[72, 60] * 12, dur=Fraction(1, 8))  # 24 eighths = 3 bars
    warnings = find_loops_in_notes(notes=notes, metre=_METRE, hard=True)
    assert warnings and any(w.end_bar - w.start_bar + 1 >= 3 for w in warnings), warnings


def check_hard_moving_oscillation_is_not_a_drone() -> None:
    """A 2-pitch oscillation that takes a NEW pair on every bar (three copies a bar, four bars) never
    drones: each pair spans one bar, under the multi-bar floor, so the union of four different pairs is
    not a 4-bar loop (#0158's ruling; praeludium D/52). The same pair held three bars is still
    caught (`check_hard_multibar_octave_drone_is_flagged`)."""
    notes: list[Note] = []
    onset = Fraction(0)
    for pair in ((66, 73), (62, 69), (71, 78), (67, 74)):
        for pitch in pair * 4:
            notes.append(Note(pitch=pitch, onset=onset, duration=Fraction(1, 8), voice=0, degree=1))
            onset += Fraction(1, 8)
    assert find_loops_in_notes(notes=notes, metre=_METRE, hard=True) == []


def check_hard_oscillation_droning_inside_moving_bars_is_flagged() -> None:
    """MUST-REJECT: the per-run floor spares a pair only below three bars of ITS OWN -- a pair held for
    three bars between moving ones is the drone, and is caught."""
    notes: list[Note] = []
    onset = Fraction(0)
    for pair in ((66, 73), (62, 69), (62, 69), (62, 69), (67, 74)):
        for pitch in pair * 4:
            notes.append(Note(pitch=pitch, onset=onset, duration=Fraction(1, 8), voice=0, degree=1))
            onset += Fraction(1, 8)
    warnings = find_loops_in_notes(notes=notes, metre=_METRE, hard=True)
    assert warnings and any(w.end_bar - w.start_bar + 1 >= 3 for w in warnings), warnings


def check_hard_short_three_pitch_figure_is_still_flagged() -> None:
    """A real figure (3 distinct pitches) looped three times is a hard fault at
    ANY span -- the 2-pitch idiom exemption must not spare a >2-distinct rut, the
    3-pitch arpeggio the hard gate was built to catch (E007)."""
    notes = _voice(cells=[72, 76, 79, 76] * 3, dur=Fraction(1, 8))  # 12 eighths < 3 bars
    warnings = find_loops_in_notes(notes=notes, metre=_METRE, hard=True)
    assert warnings, "a short 3-distinct figure loop was wrongly spared"


# --------------------------------------------------------------------------
# Falsifiable fixtures: real generator output and real Bach.
# --------------------------------------------------------------------------


def check_reject_fixtures_all_flag() -> None:
    files: list[Path] = sorted((_FIXTURES / "reject").glob("*.note"))
    assert files, "no reject fixtures found"
    for path in files:
        warnings = run_gate(path=path)
        assert warnings, f"reject fixture {path.name} was NOT flagged (false negative)"


def check_suspend_c_localises_to_bars_28_31() -> None:
    warnings = run_gate(path=_FIXTURES / "reject" / "full_prelude_suspend_C.note")
    spans = {(w.start_bar, w.end_bar) for w in warnings}
    assert (28, 31) in spans, spans


def check_midi_loader_flags_the_looping_render() -> None:
    # The .mid path (load_midi) the render-to-Downloads hook uses must reach the
    # same verdict as the .note for the same piece.
    warnings = run_gate(path=_FIXTURES / "reject" / "full_prelude_suspend_C.mid")
    spans = {(w.start_bar, w.end_bar) for w in warnings}
    assert (28, 31) in spans, spans


def check_midi_loader_skips_switch_arms(tmp_path: Path) -> None:
    """MUST-REJECT: a keyswitch arm (velocity 1, a tick before the note it conditions, as the
    writer arms it) selects a sample and never sounds, so the gate must not read it as a note --
    read as notes, eight armed notes are sixteen, and every armed passage a loop of 1-tick
    switch-key notes. The first note starts after tick 1, so its arm is a whole tick long."""
    played: list[int] = [60, 62, 64, 65, 67, 69, 71, 72]
    track = mido.MidiTrack()
    for index, pitch in enumerate(played):
        track.append(mido.Message("note_on", note=24, velocity=1, time=3 if index == 0 else 0))
        track.append(mido.Message("note_off", note=24, velocity=0, time=1))
        track.append(mido.Message("note_on", note=pitch, velocity=74, time=0))
        track.append(mido.Message("note_off", note=pitch, velocity=0, time=239))
    mid = mido.MidiFile(type=1, ticks_per_beat=480)
    mid.tracks.append(track)
    path: Path = tmp_path / "armed.mid"
    mid.save(str(path))
    notes, _metre = load_midi(path=path)
    assert [n.pitch for n in sorted(notes, key=lambda n: n.onset)] == played


def check_pass_fixtures_all_clean() -> None:
    files: list[Path] = sorted((_FIXTURES / "pass").glob("*.note"))
    assert files, "no pass fixtures found"
    for path in files:
        warnings = run_gate(path=path)
        assert not warnings, f"pass fixture {path.name} was wrongly flagged: {warnings}"


# The gate's tolerance on real Bach. It is NOT zero, by the gate's own design: a genuinely looping
# voice is flagged whatever it is, and `checker.repetition` says it warns on any voice that loops
# "which is what the ear hears". Re-measured 2026-09-21 over all 1221 openings in
# `corpus/samples/bach`: 10 flagged (0.8%) -- continuo ostinati (BWV 1014/3, 979/1, 997/1, 978/1),
# canon grounds (BWV 1074 / 1076 / 1078, BWV 1087's canons on the Goldberg ground, the Peasant
# Cantata) and, NOT a ground at all, BWV 972/1 voice 1: the TOP line (mean pitch 76.8 against the
# bass's 56.8) looping an 8-event ritornello figure 3x across bars 4-7. So the class is not
# uniformly a ground, which is one of the three measurements that closed #0351 `wontfix`
# (`workflow/findings/archive/0351-repetition-gate-flags-ground-bass-canons.md`). The guard is a
# CEILING on the false-positive rate, not an absolute: the gate may not creep into flagging real
# Bach at large. It is a ceiling, never a target -- do not tune a threshold to approach it.
_BACH_FALSE_POSITIVE_CEILING: float = 0.02
# An engine `Note` lives on the 3840-tick grid (`common.constants_ticks.TICKS_PER_WHOLE`); a Bach opening whose
# exact MIDI times the grid cannot carry (a performance-timed file at 384 / 360 / 1024 ppq) is not an engine piece
# and is not read. Measured 2026-11-15 on canonical.db: 3 of 1,298 openings. The ceiling stops the exclusion
# swallowing the corpus (a stale decimal sample set lands far over it).
_OFF_GRID_CEILING: float = 0.01


def _on_engine_grid(path: Path) -> bool:
    """True when every offset and duration in the .note is a whole number of engine ticks."""
    _header, rows = parse_note(path)
    return all((Fraction(row[col]) * TICKS_PER_WHOLE).denominator == 1
               for row in rows for col in ("offset", "duration"))


@pytest.mark.skipif(not _BACH_OPENINGS.is_dir(),
                    reason="corpus/samples is gitignored and main-checkout only")
def check_real_bach_openings_are_clean() -> None:
    every: list[Path] = sorted(_BACH_OPENINGS.glob("*.note"))
    assert every, f"no Bach openings under {_BACH_OPENINGS}"
    files: list[Path] = [p for p in every if _on_engine_grid(p)]
    off_grid: list[str] = [p.name for p in every if p not in files]
    assert len(off_grid) <= _OFF_GRID_CEILING * len(every), (
        f"{len(off_grid)}/{len(every)} Bach openings lie off the engine's tick grid, over the "
        f"{_OFF_GRID_CEILING:.0%} ceiling: {off_grid[:5]}. Samples written before exact times (note_format._time) "
        f"carry 6-digit decimals -- regenerate them: tools/corpus/build_samples_cli.py --db canonical.db bach")
    flagged = [p.name for p in files if run_gate(path=p)]
    assert len(flagged) <= _BACH_FALSE_POSITIVE_CEILING * len(files), (
        f"the repetition gate flags {len(flagged)}/{len(files)} real Bach openings, over the "
        f"{_BACH_FALSE_POSITIVE_CEILING:.0%} ceiling -- it is rejecting real music: {flagged[:5]}"
    )
