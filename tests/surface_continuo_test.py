"""Isolation harnesses for the continuo texture's lower voices (continuo_realization.md S10).

Each E004 check feeds a hand-built (lead, bass, frame, grid) STRAIGHT to the companion voicer /
producer -- no CP-SAT, no full render_surface -- and asserts one construction contract: the companion
is a chord tone between the outer lines, clean of parallels and dissonance against BOTH (L017/R015),
register-ordered, bass-gated to rest with hysteresis (no per-pulse flicker), and deterministic. Each
positive is paired with a fixture the contract must REJECT (E004 negative).
"""
from fractions import Fraction

from checker.piece_checker import find_pair_parallels
from common.constants_piece import PIECE_CONSONANT_SEMITONE_CLASSES
from common.domain import Note

from register.melody_skeleton import MelodyFrame
from surface.surface_companion import (
    _ARP_QUAVER, _consonant, _lead_midi_at, _no_parallel, companion_line,
)
from surface.surface_continuo import continuo_realize
from surface.surface_contract import assert_accompaniment_chord_tones
from surface.surface_types import SurfaceFrame
from theory.metre import is_strong_beat_onset

from tests.surface_fixtures import am_grid, melisma_plan, melody_led_spec

_BL: Fraction = Fraction(1)     # a 4/4 whole-note bar
_METRE: tuple[int, int] = (4, 4)
_BARS: int = 4
_COMP_BAND: tuple[int, int] = (48, 78)
_BASS_BAND: tuple[int, int] = (36, 55)


def _frame(*, bars: int = _BARS, comp_band: tuple[int, int] = _COMP_BAND,
           bass_band: tuple[int, int] = _BASS_BAND) -> SurfaceFrame:
    """A bare 3-voice continuo frame: Am throughout, voice 1 companion band + voice 2 bass band."""
    mf = MelodyFrame(
        start_bar=1, bar_length=_BL, metre=_METRE, local_keys=("Am",) * bars,
        mel_base=(0,) * bars, bass_base=(0,) * bars, mel_low=55, mel_high=84, mel_highs=(84,) * bars,
    )
    return SurfaceFrame(
        melody_frame=mf, ranges={1: comp_band, 2: bass_band}, lead_voice=0, acc_voices=(1, 2),
    )


def _flat_lead(*, midi: int, bars: int = _BARS) -> list[tuple]:
    """A steady high lead on the common chord tone A (consonant with both Am and Dm), one note a bar."""
    return [(i * _BL, _BL, midi, 1) for i in range(bars)]


def _notes(voice: int, raw: list[tuple]) -> list[Note]:
    return [Note(pitch=m, onset=o, duration=d, voice=voice, degree=g) for o, d, m, g in raw]


def _run() -> tuple[dict, list[tuple]]:
    """The nominal continuo run: wide gap, high chord-tone lead -> the companion sounds throughout."""
    grid = am_grid(bars=_BARS, bl=_BL)
    frame = _frame()
    spec = melody_led_spec(bars=_BARS, plan=melisma_plan(bars=_BARS))
    lead = _flat_lead(midi=81)   # A5, a chord tone of both Am and Dm
    lower = continuo_realize(lead=lead, span=spec, frame=frame, grid=grid, ranges=frame.ranges, voicer=None)
    return lower, lead


# ---- producer shape + provenance ------------------------------------------------------------------

def check_continuo_realize_returns_companion_and_bass_only() -> None:
    lower, _lead = _run()
    assert set(lower) == {1, 2}, "the producer fills the companion (1) and the bass (2), not the lead"
    assert lower[1] and lower[2], "both lower voices sound over a wide gap"


def check_continuo_bass_is_one_root_per_strong_beat() -> None:
    lower, _lead = _run()
    assert len(lower[2]) == 2 * _BARS, "root bass struck on each of the two 4/4 strong beats a bar"


def check_continuo_lower_voices_are_chord_tones() -> None:
    lower, _lead = _run()
    assert_accompaniment_chord_tones(lower=lower, grid=am_grid(bars=_BARS, bl=_BL))


# ---- the whole-piece vertical battery, at source (2.3/2.4/2.5) -------------------------------------

def check_continuo_no_parallels_with_either_line() -> None:
    lower, lead = _run()
    companion, bass = _notes(1, lower[1]), _notes(2, lower[2])
    assert find_pair_parallels(companion, bass, 1, 2) == [], "no companion-bass parallel perfect (L017)"
    assert find_pair_parallels(companion, _notes(0, lead), 0, 1) == [], "no companion-lead parallel (L017)"


def check_continuo_companion_consonant_with_both_lines() -> None:
    lower, lead = _run()
    for onset, _d, companion_midi, _g in lower[1]:
        bass_midi = _lead_midi_at(lead=lower[2], onset=onset)   # bass sounding at the (off-grid) quaver
        assert abs(companion_midi - bass_midi) % 12 in PIECE_CONSONANT_SEMITONE_CLASSES, (
            "an arpeggio tone is a chord tone over the root bass -> always consonant with it"
        )
        if is_strong_beat_onset(onset, _METRE):   # R015 gates strong beats only; off-beats may pass
            lead_midi = _lead_midi_at(lead=lead, onset=onset)
            assert abs(companion_midi - lead_midi) % 12 in PIECE_CONSONANT_SEMITONE_CLASSES, (
                "consonant with the lead on strong beats (R015)"
            )


def check_continuo_register_ordered_lead_over_companion_over_bass() -> None:
    lower, lead = _run()
    for onset, _d, companion_midi, _g in lower[1]:
        bass_midi = _lead_midi_at(lead=lower[2], onset=onset)
        lead_midi = _lead_midi_at(lead=lead, onset=onset)
        assert bass_midi < companion_midi < lead_midi, (
            "voice 0 (lead) > voice 1 (companion) > voice 2 (bass) at every companion onset (2.5)"
        )


def check_continuo_is_deterministic() -> None:
    assert _run()[0] == _run()[0], "two runs of the pure producer are byte-identical (A005)"


def check_companion_arpeggiates_in_quavers() -> None:
    lower, _lead = _run()
    companion = lower[1]
    assert all(d == _ARP_QUAVER for _o, d, _m, _g in companion), "the companion moves in quavers, not minims"
    assert len({m for _o, _d, m, _g in companion}) >= 3, "it breaks the chord (>=3 distinct pitches)"
    assert len(companion) > 2 * _BARS, "quaver arpeggiation is denser than the old one-per-strong-beat minim"


# ---- bass-gate rest + hysteresis (S7) --------------------------------------------------------------

def check_companion_rests_when_the_band_is_too_tight() -> None:
    grid = am_grid(bars=_BARS, bl=_BL)
    frame = _frame()
    h: Fraction = Fraction(1, 2)
    # A high bass a whisker below a low lead: floor (bass+3) exceeds ceiling (lead-3) at every pulse.
    tight_bass = [(Fraction(i, 2), h, 55, 1) for i in range(2 * _BARS)]
    tight_lead = [(Fraction(0), Fraction(_BARS), 58, 1)]
    companion = companion_line(
        lead=tight_lead, bass=tight_bass, frame=frame, grid=grid, ranges=frame.ranges, companion_voice=1,
    )
    assert companion == [], "no room between a low lead and a high bass -> the companion rests (S6)"


def check_companion_does_not_flicker_on_a_wobbling_bass() -> None:
    """A bass wobbling across the hysteresis band must NOT re-enter per pulse: after the exit the
    companion stays silent until the wider RE-ENTER margin is met, so it sounds once, not thrice."""
    frame = _frame(bars=3)
    grid = am_grid(bars=3, bl=_BL)
    h: Fraction = Fraction(1, 2)
    # room = (lead-3) - (bass+3); lead=64 -> room = 58 - bass. bass gives room 8 / 3 / 5 / 3 / 5.
    wobble_bass = [
        (Fraction(0), h, 50, 1), (Fraction(1, 2), h, 55, 1), (Fraction(1), h, 53, 1),
        (Fraction(3, 2), h, 55, 1), (Fraction(2), h, 53, 1),
    ]
    lead = [(Fraction(0), Fraction(3), 64, 1)]   # one sustained lead over the three bars
    companion = companion_line(
        lead=lead, bass=wobble_bass, frame=frame, grid=grid, ranges=frame.ranges, companion_voice=1,
    )
    onsets = [o for o, _d, _m, _g in companion]
    assert onsets and max(onsets) < Fraction(1, 2), (
        f"hysteresis: the companion arpeggiates only the first slot (room 8) then stays silent through "
        f"the room-5 dips; a per-slot re-enter would also sound at 1 and 2 -- got onsets {onsets}"
    )


# ---- seam veto across the stateless render_surface span boundary (#0122) --------------------------

def check_seam_seed_prevents_a_cross_span_parallel() -> None:
    """The previous span's tail (companion 64 over bass 52, an octave) is fed as the seam; this span's
    bass has dropped to A2=45. Without the seed the first companion note (nearest 64, i.e. A3=57) would
    parallel the octave 64/52 -> 57/45; the seam seed vetoes it, so seam+line is parallel-clean."""
    grid = am_grid(bars=_BARS, bl=_BL)
    frame = _frame()
    h: Fraction = Fraction(1, 2)
    bass = [(Fraction(i, 2), h, 45, 1) for i in range(2 * _BARS)]   # constant A2 root
    lead = _flat_lead(midi=81)
    companion = companion_line(
        lead=lead, bass=bass, frame=frame, grid=grid, ranges=frame.ranges,
        companion_voice=1, seam=(64, 52, 81),
    )
    assert companion, "the companion still sounds (the seam only vetoes the parallel candidate)"
    seam_c = Note(pitch=64, onset=Fraction(-1, 2), duration=h, voice=1, degree=1)
    seam_b = Note(pitch=52, onset=Fraction(-1, 2), duration=h, voice=2, degree=1)
    assert find_pair_parallels([seam_c] + _notes(1, companion), [seam_b] + _notes(2, bass), 1, 2) == [], (
        "the seam seed prevents the first note from completing a parallel perfect with the bass"
    )


# ---- E004 negative-technical: the veto/consonance predicates must REJECT --------------------------

def check_no_parallel_predicate_rejects_a_parallel_octave() -> None:
    assert _no_parallel(prev=60, cand=62, prev_partner=48, partner=50) is False, (
        "60/48 (octave) -> 62/50 (octave), both up a tone = a parallel octave, must be rejected (L017)"
    )
    assert _no_parallel(prev=60, cand=60, prev_partner=48, partner=50) is True, (
        "a held companion (60->60) over a moving partner is oblique, not a parallel"
    )
    assert _no_parallel(prev=None, cand=64, prev_partner=None, partner=45) is True, (
        "the first sounding pulse has no prior vertical -> trivially clean"
    )


def check_consonance_predicate_excludes_the_perfect_fourth() -> None:
    assert _consonant(a=60, b=64) is True, "a major third is consonant"
    assert _consonant(a=45, b=69) is True, "a compound octave is consonant"
    assert _consonant(a=60, b=65) is False, "a perfect fourth is a vertical dissonance (R015 set)"
    assert _consonant(a=60, b=62) is False, "a major second is a dissonance"
