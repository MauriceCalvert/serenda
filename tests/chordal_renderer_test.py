"""Tests for the chordal (homophonic) texture renderer (finding #0080).

The chordal renderer voices the harmonic grid as homophony — upper voices moving
together over a continuo bass — and the build rests on three falsifiable claims:

  * AUDIBLY HOMOPHONIC — the upper voices attack TOGETHER (a chord), the bass off
    the shared attack (3b): no offset is shared by all voices, every upper-vs-bass
    motion oblique.
  * VOICE-LED, NOT STAMPED — the composed chordal piece carries ZERO
    coincident_attack, parallel_perfect or spacing faults. The voice-leader is
    LOAD-BEARING: a naive block-chord stamp without it FAILS the parallel-perfect
    check (the falsifiable fixture below — remove the voice-leader and the texture
    is full of parallels the checker rejects).
  * PLAYABLE — every chordal vertical passes the 2b vertical_veto, so the chord is
    hand-reachable on the keyboard.

A renderer with no fixture it rejects proves nothing, so the stamp fixture is the
falsifiable core: it is the SAME chord progression the renderer voices, stamped
naively, and it must produce parallel-perfect faults.
"""
from __future__ import annotations

from fractions import Fraction
from pathlib import Path

from brief.brief_resolver import resolve
from checker.piece_checker import check_piece as _check_piece
from checker.piece_checker import find_pair_parallels as _find_pair_parallels
from common.domain import Note
from driver import (
    GENRES_DIR,
    AFFECTS_DIR,
    compose,
    harpsichord_scoring,
)

_BRIEF: dict = {
    "genre": "chorale", "affect": "Full", "home_key": "C",
    "tension_curve": "arch", "seed": 42,
}


def _kinds(faults: list) -> set:
    return {f.kind for f in faults}


# ---------------------------------------------------------------------------
# End-to-end: the chordal genre composes fault-clean
# ---------------------------------------------------------------------------


class CheckChordalComposesFaultClean:
    """The acceptance criteria (finding #0080): a chordal genre composes
    end-to-end with ZERO coincident_attack / parallel_perfect / spacing faults
    (the voice-leader works at source, D010) and a clean playability veto (the
    compose did not assert)."""

    def _compose(self, tmp_path: Path):
        return compose(
            brief_dict=dict(_BRIEF), output_dir=tmp_path,
            trace=False, humanise_profile=None,
        )

    def check_no_coincident_attack(self, tmp_path: Path) -> None:
        result = self._compose(tmp_path)
        bad = [f for f in result.faults if f.kind == "coincident_attack"]
        assert not bad, f"chordal texture must keep one voice off every shared attack: {bad}"

    def check_no_parallel_perfect_errors(self, tmp_path: Path) -> None:
        result = self._compose(tmp_path)
        bad = [
            f for f in result.faults
            if f.kind == "parallel_perfect" and f.severity == "error"
        ]
        assert not bad, f"the voice-leader must avoid parallel perfects: {bad}"

    def check_no_spacing_errors(self, tmp_path: Path) -> None:
        result = self._compose(tmp_path)
        bad = [
            f for f in result.faults
            if f.kind == "spacing" and f.severity == "error"
        ]
        assert not bad, f"the chordal voicing must hold the spacing ceiling: {bad}"

    def check_compose_veto_clean(self, tmp_path: Path) -> None:
        # The renderer asserts on an unplayable vertical (2b veto); a clean
        # compose returning a result proves every vertical passed the veto.
        result = self._compose(tmp_path)
        assert result.note_path is not None
        assert len(result.notes) > 0


# ---------------------------------------------------------------------------
# Audibly homophonic: the upper voices attack together, the bass off the attack
# ---------------------------------------------------------------------------


class CheckChordalIsHomophonic:
    """The texture is HOMOPHONIC at source: the upper voices share their attack
    offsets (a chord), and the bass never shares an offset with them (3b)."""

    def check_upper_voices_attack_together(self, tmp_path: Path) -> None:
        result = compose(
            brief_dict=dict(_BRIEF), output_dir=tmp_path,
            trace=False, humanise_profile=None,
        )
        by_voice: dict[int, set] = {}
        for n in result.notes:
            by_voice.setdefault(n.voice, set()).add(n.onset)
        voices: list[int] = sorted(by_voice)
        bass: int = voices[-1]
        uppers: list[int] = voices[:-1]
        # The upper voices share most of their attacks (they move as a chord):
        # the intersection of their onset sets is a large fraction of each.
        upper_shared = set.intersection(*[by_voice[v] for v in uppers])
        assert len(upper_shared) >= 0.8 * min(len(by_voice[v]) for v in uppers), (
            "the upper voices must attack together (a homophonic chord), but "
            f"only {len(upper_shared)} of their onsets are shared"
        )
        # The bass stays off the shared upper-chord attack across the chordal
        # BODY (3b held-off). Cadence stamps are the sanctioned full-chord
        # exception (the checker exempts them), so the renderer's guarantee is
        # the zero-coincident_attack-fault result, asserted separately; here the
        # OVERWHELMING majority of shared upper attacks must have no bass, proving
        # the body is genuinely off-beat (not a wooden tutti).
        bass_on_chord = by_voice[bass] & upper_shared
        assert len(bass_on_chord) <= 0.2 * len(upper_shared), (
            "the continuo bass must stay off the shared upper-chord attack in "
            f"the body so it never reads as a full tutti; bass on chord at "
            f"{len(bass_on_chord)} of {len(upper_shared)} shared attacks"
        )
        # And the checker itself finds NO full-tutti attack (3b satisfied with
        # the cadence exemption it owns).
        assert not [f for f in result.faults if f.kind == "coincident_attack"], (
            "the texture must carry zero coincident_attack faults (3b, D010)"
        )


# ---------------------------------------------------------------------------
# Falsifiable fixture: a block-chord STAMP without voice-leading must FAIL
# ---------------------------------------------------------------------------


def _stamped_block_chords() -> list[Note]:
    """A naive homophonic stamp: three voices stamped onto a I -> V -> I -> IV
    progression in C, every voice MOVING IN PARALLEL with the roots (the chord
    transposed bodily, no voice-leading). This is exactly what the chordal
    renderer must NOT do — it is the texture the joint voice-leader replaces.

    Soprano g'-d''-g'-c'' (root doubled an octave+ above), tenor d'-a'-d'-g'
    (the fifth), bass g-d-g-c (the root): every chord is a bare root-fifth-octave
    stack moved bodily, so consecutive chords are parallel fifths AND octaves.
    The checker MUST reject it; if it does not, the voice-leader is not
    load-bearing."""
    H: Fraction = Fraction(1, 2)
    roots_midi: list[tuple[int, int, int]] = [
        (67, 62, 43),   # G: g' d' G
        (62, 57, 38),   # D: d' a  D   (everything down a fourth -> parallel)
        (67, 62, 43),   # G
        (60, 55, 36),   # C: c' g  C
    ]
    notes: list[Note] = []
    for i, (s, t, b) in enumerate(roots_midi):
        onset: Fraction = H * i
        notes.append(Note(pitch=s, onset=onset, duration=H, voice=0, degree=1))
        notes.append(Note(pitch=t, onset=onset, duration=H, voice=1, degree=5))
        notes.append(Note(pitch=b, onset=onset, duration=H, voice=2, degree=1))
    return notes


class CheckVoiceLeaderIsLoadBearing:
    """The falsifiable fixture (finding #0080 acceptance): a block-chord stamp
    WITHOUT voice-leading must FAIL the parallel-perfect check. This proves the
    chordal renderer's voice-leader is load-bearing — remove it (stamp the chords
    bodily) and the parallels the checker rejects appear."""

    def check_stamp_fails_parallel_perfect(self) -> None:
        notes: list[Note] = _stamped_block_chords()
        faults = _check_piece(
            notes=notes, metre=(4, 4), sections=None, voice_ranges=None,
            harmonic_grid=None, simultaneity="chordal", voice_count=3,
        )
        assert "parallel_perfect" in _kinds(faults), (
            "a block-chord stamp moved bodily MUST produce parallel perfects — "
            "if it does not, the parallel check is dead and the chordal "
            f"voice-leader proves nothing. Faults: {_kinds(faults)}"
        )

    def check_stamp_parallels_seen_at_source(self) -> None:
        # The at-source authority (find_pair_parallels) must also see them, so
        # the renderer's prevention and the checker's detection agree (#0087).
        notes: list[Note] = _stamped_block_chords()
        by_voice: dict[int, list[Note]] = {}
        for n in notes:
            by_voice.setdefault(n.voice, []).append(n)
        parallels = _find_pair_parallels(
            va=0, vb=2, a_notes=by_voice[0], b_notes=by_voice[2],
        )
        assert parallels, (
            "the soprano-bass octaves of the bodily stamp must register as "
            "parallels at source"
        )


# ---------------------------------------------------------------------------
# Scoring: a 3-voice keyboard is one body (the 2b veto target)
# ---------------------------------------------------------------------------


class CheckKeyboardScoringForChordal:
    def check_three_voices_share_one_keyboard_body(self) -> None:
        scoring = harpsichord_scoring(voice_count=3)
        assert len(scoring.assignments) == 3
        bodies = {inst.body for inst in scoring.assignments.values()}
        assert bodies == {"harpsichord"}, (
            "a chordal keyboard texture must seat every voice on ONE harpsichord "
            "body so the playability veto is the two-hands check, not a consort"
        )

    def check_duet_scoring_unchanged(self) -> None:
        # The default (voice_count == 2) is the historical right-hand/left-hand
        # pair, so the existing 2-voice corpus is untouched.
        scoring = harpsichord_scoring()
        assert len(scoring.assignments) == 2
        assert scoring.assignments[0].name == "harpsichord_rh"
        assert scoring.assignments[1].name == "harpsichord_lh"


# ---------------------------------------------------------------------------
# The brief resolves the chordal simultaneity knob
# ---------------------------------------------------------------------------


def check_chorale_brief_resolves_chordal_simultaneity() -> None:
    brief = resolve(
        genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR, brief=dict(_BRIEF),
    )
    assert brief.composition_model == "chordal"
    assert brief.simultaneity == "chordal"
    assert brief.voice_count == 3
