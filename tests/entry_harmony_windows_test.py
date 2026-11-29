"""An entry's harmony is chosen from what its lines sound (#0462, entry_harmony_reads_lines.md).

Each check pins one rule of `planner.harmonic_planner_windows` or of the line spelling it reads, and each
must fail if that rule is removed: the warrant, the figural exception, the arrival tonic, the half-bar
window, planning on past an unlicensable chromatic (D015), and the bass tie-break (#0467)."""

from fractions import Fraction

from common.domain import EntrySpec
from planner.harmonic_planner_proto import Proto
from planner.harmonic_planner_sounding import SoundingNote
from planner.harmonic_planner_windows import entry_protos

_METRE: tuple[int, int] = (4, 4)
_BAR: Fraction = Fraction(1)
_E: Fraction = Fraction(1, 8)
_Q: Fraction = Fraction(1, 4)


def _entry(key: str) -> EntrySpec:
    return EntrySpec(bar=1, local_key=key, lead_voice=0, treatment="statement", register={0: (48, 84)},
                     delay=None, entry_bars=1, octaves={0: []})


def _line(pitches: list[int], durations: list[Fraction]) -> tuple[SoundingNote, ...]:
    notes: list[SoundingNote] = []
    onset: Fraction = Fraction(0)
    for pitch, dur in zip(pitches, durations):
        notes.append(SoundingNote(voice=0, onset=onset, duration=dur, pitch=pitch))
        onset += dur
    return tuple(notes)


def _protos(key: str, sounding: tuple[SoundingNote, ...], arrival: bool = True) -> list[Proto]:
    return entry_protos(bar=1, entry=_entry(key), bl=_BAR, metre=_METRE, sounding=sounding,
                        is_key_arrival=arrival)


def check_a_leaping_raised_seventh_takes_the_dominant_even_at_the_arrival() -> None:
    """D minor A C# A G | F E D D: the C# leaps away, so the arrival half cannot be the tonic -- it is V.
    REJECT: the arrival rule, or a best fit that ignores the warrant, keeps i."""
    protos = _protos("Dm", _line([69, 73, 69, 67, 65, 64, 62, 62], [_E] * 8))
    assert len(protos) == 2, "a 4/4 entry bar is two harmonic windows"
    assert protos[0].force_dominant and protos[0].root_degree == 5, protos[0]
    assert not protos[1].force_dominant and protos[1].root_degree == 1, protos[1]


def check_a_raised_seventh_stepping_up_to_the_tonic_keeps_the_arrival_tonic() -> None:
    """D minor D C# D E | F E D D: the C# is a semitone neighbour of D, a figure, so the arrival half stays i.
    REJECT: dropping the figural exception forces V under a neighbour tone."""
    protos = _protos("Dm", _line([62, 61, 62, 64, 65, 64, 62, 62], [_E] * 8))
    assert protos[0].root_degree == 1 and not protos[0].force_dominant, protos[0]


def check_a_later_entry_cannot_warrant_a_boundary_chromatic() -> None:
    """A D in a later entry cannot resolve the C-sharp across the intervening episode."""
    opening = _line([69, 73], [_E, _E])
    later = SoundingNote(voice=0, onset=2 * _BAR, duration=_E, pitch=74)
    protos = _protos("Dm", (*opening, later))
    assert protos[0].root_degree == 5 and protos[0].force_dominant, protos[0]

def check_a_long_raised_seventh_is_not_a_figure() -> None:
    """D minor D C#(minim-long) inside the first half: longer than a figural tone, so it needs its chord even
    though it steps to D. REJECT: a figural test without the duration cap keeps i."""
    protos = _protos("Dm", _line([62, 61, 62, 62], [_E, Fraction(3, 8), _Q, _Q]), arrival=False)
    assert protos[0].force_dominant, protos[0]


def check_an_off_key_leading_tone_takes_its_applied_dominant() -> None:
    """C major C F#(held) | G E F: the F# is held past a figure's length before resolving to G, the leading tone
    of V, so the half is V/V -- not V/iii, which holds F# only as its fifth. REJECT: no applied dominants, or ones
    not keyed to the sounding leading tone."""
    protos = _protos("C", _line([60, 66, 67, 64, 65], [_E, Fraction(3, 8), _Q, _E, _E]), arrival=False)
    assert protos[0].secondary_target == "G" and protos[0].numeral_override == "V/V", protos[0]


def check_a_chromatic_no_chord_holds_is_left_for_the_checker() -> None:
    """C major C B-flat | G C: no diatonic, dominant or applied-dominant chord licenses B-flat. That is a musical
    fault the checker reports (`unwarranted_chromatic`, an E010 error), not an unstable program, so planning
    continues (D015) with the best fit over every candidate -- and invents no chord for the B-flat: C is the fit.
    REJECT: an abort, or a dominant/applied chord conjured for a pitch it does not hold."""
    protos = _protos("C", _line([60, 70, 67, 60], [_Q, _Q, _Q, _Q]), arrival=False)
    assert protos[0].root_degree == 1 and not protos[0].force_dominant and protos[0].secondary_target is None, protos[0]


def check_the_fit_reads_every_note_not_two_beats() -> None:
    """C major: beat 1 is C, but the half bar's remaining duration is all B and D -- V covers more than I.
    REJECT: sampling only beat 1 and mid-bar picks I."""
    protos = _protos("C", _line([60, 71, 74, 71, 60, 64, 67, 64], [_E, _E, _Q, _E, _E, _E, _Q, _E]),
                     arrival=False)
    assert protos[0].root_degree == 5, protos[0]


def check_a_cover_tie_takes_the_chord_rooted_in_the_bass() -> None:
    """C major, a half bar sounding G over E in the bass: I (C E G) and iii (E G B) cover the same duration --
    the window states only their two shared tones, and neither C nor B is played. The bass plays E, so the
    window is iii (#0467, operator ruling 2026-09-21: prefer the sounding bass).
    REJECT: a tie broken by candidate order alone labels the window I, whose root nobody plays."""
    sounding = (SoundingNote(voice=0, onset=Fraction(0), duration=_Q * 2, pitch=67),
                SoundingNote(voice=1, onset=Fraction(0), duration=_Q * 2, pitch=52))
    protos = _protos("C", sounding, arrival=False)
    assert protos[0].root_degree == 3, protos[0]


def check_a_cover_tie_keeps_candidate_order_when_no_tied_root_is_in_the_bass() -> None:
    """C major, the same two tones the other way up -- E over G in the bass. I and iii still tie, but the bass
    plays neither root, so the fixed candidate order decides and the window stays I.
    REJECT: a bass rule that reaches past a tie -- one that labels the window from the bass's OWN triad (V)
    rather than from a tied candidate."""
    sounding = (SoundingNote(voice=0, onset=Fraction(0), duration=_Q * 2, pitch=64),
                SoundingNote(voice=1, onset=Fraction(0), duration=_Q * 2, pitch=55))
    protos = _protos("C", sounding, arrival=False)
    assert protos[0].root_degree == 1, protos[0]


def check_cover_outranks_the_bass() -> None:
    """C major, a half bar sounding C then G over a held E in the bass: I covers all three tones and iii only
    two, so the window is I although the bass roots iii. Cover decides first and alone -- the ruling REFUSED
    weighting the root everywhere, because that moves windows that are not tied.
    REJECT: a bass rule ranked above cover, which labels a first-inversion tonic iii."""
    sounding = (SoundingNote(voice=0, onset=Fraction(0), duration=_Q, pitch=72),
                SoundingNote(voice=0, onset=_Q, duration=_Q, pitch=67),
                SoundingNote(voice=1, onset=Fraction(0), duration=_Q * 2, pitch=52))
    protos = _protos("C", sounding, arrival=False)
    assert protos[0].root_degree == 1, protos[0]
