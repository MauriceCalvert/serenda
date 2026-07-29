"""Falsifiable tests for Tier-1 decoration (spec S2 / E007). Each validator ships a
reject fixture: the parallel-fifth flag must fire on parallel fifths and NOT on
contrary motion; a rising triad is an arpeggio and a step-run a scale; etc.
"""
from __future__ import annotations

from analysis.decoration import figures, line, metrics, motion, slices, spans, verticals
from analysis.decoration.music import beat_strength, consonance, degree, interval_class
from analysis.decoration.rows import NoteRow


def _n(nid: int, voice: str, midi: int, off: float, dur: float = 1.0, bar: int = 1,
       beat: float = 1.0) -> NoteRow:
    return NoteRow(nid, voice, midi, off, dur, bar, beat)


# ---- music --------------------------------------------------------------------
def check_interval_class_and_consonance() -> None:
    assert interval_class(7) == 5 and interval_class(12) == 0 and interval_class(3) == 3
    assert consonance(7) == "perfect" and consonance(4) == "imperfect"
    # falsifier: a major seventh / tritone is dissonant, not consonant.
    assert consonance(11) == "dissonant" and consonance(6) == "dissonant"


def check_degree_home_key() -> None:
    assert degree(60, 0, "major") == (1, 0)      # C in C major -> ^1
    assert degree(67, 0, "major") == (5, 0)      # G -> ^5
    assert degree(66, 0, "major") == (4, 1)      # F# -> raised ^4
    # falsifier: in C minor the third is ^3 natural, not a lowered major third.
    assert degree(63, 0, "minor") == (3, 0)


def check_beat_strength_ranks_downbeat() -> None:
    assert beat_strength(0.0, 4, 4) == 1.0
    assert beat_strength(0.5, 4, 4) == 0.75      # half-bar secondary strong
    # falsifier: an off-beat subdivision must rank below any on-beat.
    assert beat_strength(0.125, 4, 4) < beat_strength(0.25, 4, 4)


# ---- slices / verticals -------------------------------------------------------
def check_slice_yields_exact_pitchset() -> None:
    chord = [_n(1, "S", 67, 0.0), _n(2, "A", 64, 0.0), _n(3, "B", 60, 0.0)]
    sl = slices.slices(chord)
    assert len(sl) == 1 and sl[0].pitchset == "0,4,7" and sl[0].bass_pc == 0
    assert sl[0].n_sounding == 3


def check_vertical_interval_between_voices() -> None:
    v = verticals.verticals([_n(1, "S", 67, 0.0), _n(2, "B", 60, 0.0)])
    assert len(v) == 1 and v[0].voice_hi == "S" and v[0].semitones == 7
    assert v[0].consonance == "perfect"


# ---- motion (the D1 parallel-fifth reject fixture) ----------------------------
def check_parallel_fifths_flagged_contrary_not() -> None:
    par = motion.motion([_n(1, "S", 67, 0.0), _n(2, "S", 69, 1.0),
                         _n(3, "B", 60, 0.0), _n(4, "B", 62, 1.0)])
    assert any(m.parallel_perfect == 1 for m in par), "parallel fifths must be flagged"
    # falsifier: contrary motion into a fifth is NOT a parallel-perfect fault.
    contra = motion.motion([_n(1, "S", 67, 0.0), _n(2, "S", 69, 1.0),
                            _n(3, "B", 60, 0.0), _n(4, "B", 58, 1.0)])
    assert all(m.parallel_perfect == 0 for m in contra)
    assert any(m.motion == "contrary" for m in contra)


# ---- line ---------------------------------------------------------------------
def check_mel_interval_equals_hand_computed() -> None:
    d = line.decorate_line([_n(1, "S", 60, 0.0), _n(2, "S", 62, 1.0), _n(3, "S", 65, 2.0)],
                           tonic_pc=0, mode="major", segments=[(0.0, 4, 4)])
    d = sorted(d, key=lambda x: x.note_id)
    assert [x.mel_interval for x in d] == [2, 3, None]
    assert [x.leap_or_step for x in d] == ["step", "leap", None]
    assert [x.contour for x in d] == ["up", "up", None]


# ---- spans --------------------------------------------------------------------
def check_ambitus_and_tessitura() -> None:
    # long body at 60, brief extremes at 48 and 84.
    ns = [_n(i, "S", 60, float(i), 1.0) for i in range(10)]
    ns += [_n(90, "S", 48, 10.0, 0.05), _n(91, "S", 84, 11.0, 0.05)]
    sp = spans.voice_spans(ns)[0]
    assert sp.ambitus_lo == 48 and sp.ambitus_hi == 84       # realised extremes
    # falsifier: tessitura excludes the brief extremes (central band ~ 60).
    assert sp.tessitura_lo == 60 and sp.tessitura_hi == 60


# ---- figures ------------------------------------------------------------------
def check_figure_shapes() -> None:
    tri = figures.figure_shapes([_n(1, "S", 60, 0.0), _n(2, "S", 64, 1.0),
                                 _n(3, "S", 67, 2.0), _n(4, "S", 72, 3.0)])
    assert tri[0].shape == "arpeggio"
    run = figures.figure_shapes([_n(1, "S", 60, 0.0), _n(2, "S", 62, 1.0),
                                 _n(3, "S", 64, 2.0), _n(4, "S", 65, 3.0)])
    assert run[0].shape == "scale"


def check_sequence_candidate_detected() -> None:
    # interval unit [+2,+2,-2] repeated a whole step higher = a rosalia candidate.
    ns = [_n(1, "S", 60, 0.0), _n(2, "S", 62, 1.0), _n(3, "S", 64, 2.0), _n(4, "S", 62, 3.0),
          _n(5, "S", 64, 4.0), _n(6, "S", 66, 5.0), _n(7, "S", 64, 6.0)]
    cand = figures.sequence_candidates(ns)
    assert cand and cand[0].transposition == 2
