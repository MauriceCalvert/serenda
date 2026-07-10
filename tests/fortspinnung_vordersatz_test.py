"""Guard for the Vordersatz fore-statement (2026-07-08, music-professor bass
critique: the generated preludes never STATED home before spinning -- the opening
bar had no bass foundation and the wheel churned from note 1).

The live ``concert``/``concert_step`` forms now prepend the ``vordersatz`` engine
(engines.yaml: I-IV-V-I, every step root-pinned) ahead of the spun journey, over
a bass PRESENT from the downbeat. This guard proves the fore-statement actually
renders -- the tonic ROOT sounds in the low voice at onset 0 -- and is
falsifiable: a form WITHOUT a vordersatz (``grand``) opens with the soprano alone
(the bass enters strictly later), the very opening this fix replaces.
"""

from dataclasses import replace
from fractions import Fraction

from checker.piece_checker import find_pair_parallels
from driver import compose

from figuration.fortspinnung.engine_library import EngineStep, RegisterProfile
from figuration.fortspinnung.events import PeriodEvent
from figuration.fortspinnung.fill import _notes, _seat_near, vordersatz_fill
from figuration.fortspinnung.forms_load import load_form
from figuration.fortspinnung.full_prelude import compose_full_prelude
from figuration.fortspinnung.keys import key_from_name
from figuration.fortspinnung.plan import PlanStep
from figuration.fortspinnung.scale import degree_pc
from figuration.fortspinnung.slot_figure import CLASSIC


def _bass_onsets(events: list) -> list[Fraction]:
    return sorted(e.onset for e in events if e.voice == 1)


def check_concert_vordersatz_states_subject_solo_then_enters_on_the_tonic() -> None:
    """The ``concert`` form (vordersatz on) opens with the SOPRANO stating the
    subject ALONE (operator 2026-07-08), then the low voice ENTERS on the TONIC
    ROOT (C in C major -- the professor's foundation). So: voice 0 sounds at
    onset 0; voice 1 enters strictly LATER; and the bass's first pitch is C.
    Falsifiable two ways -- kill the solo and the bass lands at onset 0; kill the
    vordersatz and the bass enters mid-wheel off the tonic."""
    events, _plan, _head, _end = compose_full_prelude(
        home=key_from_name("C"), form=load_form("concert"), seed=42,
        voiced=False, bass_climax=True, applied=True, final_repeats=1)
    hi_onsets = sorted(e.onset for e in events if e.voice == 0)
    lo_onsets = _bass_onsets(events)
    assert hi_onsets and hi_onsets[0] == 0, "the soprano must open on the downbeat"
    assert lo_onsets and lo_onsets[0] > 0, (
        f"the soprano must state the subject SOLO first -- the bass must enter "
        f"after onset 0, got first bass onset {lo_onsets[0] if lo_onsets else None}"
    )
    first_bass = min((e for e in events if e.voice == 1), key=lambda e: e.onset)
    assert first_bass.midi % 12 == 0, (
        f"when the bass ENTERS it must land on the tonic root C (pitch class 0) "
        f"-- the foundation -- got pitch class {first_bass.midi % 12} "
        f"(midi {first_bass.midi}, onset {first_bass.onset})"
    )


def check_vordersatz_fill_voices_complete_the_triad_with_chord_tones() -> None:
    """The two inner FILL voices (2, 3) sound only CHORD TONES of the Vordersatz
    triad they sit under (I-IV-V-I in C = CEG, FAC, GBD, CEG), voice-led and vetoed
    against the soprano and bass so the statement lands its full triad where the
    counterpoint allows and an honest incomplete chord (a dropped tone) where it
    would otherwise parallel. So: every fill note is a chord tone, none sounds
    under the solo opening, and none leaks past the fore-statement. Falsifiable: a
    fill on a non-chord tone, or one leaking into the body, fails."""
    events, _plan, _head, _end = compose_full_prelude(
        home=key_from_name("C"), form=load_form("concert"), seed=42,
        voiced=False, bass_climax=True, applied=True, final_repeats=1)
    fills = [e for e in events if e.voice in (2, 3)]
    assert fills, "the fill voices must sound under the Vordersatz"
    # The I-IV-V-I triads in C, keyed by each statement chord's onset (the solo
    # chord sits at 0, unfilled; the four non-solo chords follow at 6/16 apart).
    triads: dict[Fraction, set[int]] = {
        Fraction(3, 8): {0, 4, 7}, Fraction(3, 4): {5, 9, 0},
        Fraction(9, 8): {2, 7, 11}, Fraction(3, 2): {0, 4, 7},
    }
    for e in fills:
        assert e.onset in triads, (
            f"a fill note falls outside the statement chords at onset {e.onset}"
        )
        assert e.midi % 12 in triads[e.onset], (
            f"fill note pc {e.midi % 12} at {e.onset} is not a chord tone of "
            f"{sorted(triads[e.onset])}"
        )
    assert all(e.onset > 0 for e in fills), (
        "the solo opening chord carries no fill -- the subject is stated alone"
    )


def check_vordersatz_fill_knob_controls_the_inner_voices() -> None:
    """The ``vordersatz_fill`` form knob (operator 2026-07-08: "should be a knob,
    it changes the feel quite a lot") sets how much inner fill sounds under the
    statement: 'none' the bare two lines, 'third' one inner voice, 'triad' two
    (the full chord). Falsifiable: each level yields exactly its voice set."""
    base = load_form("concert")

    def voices(level: str) -> set[int]:
        events, _plan, _head, _end = compose_full_prelude(
            home=key_from_name("C"), form=replace(base, vordersatz_fill=level),
            seed=42, voiced=False, bass_climax=True, applied=True, final_repeats=1)
        return {e.voice for e in events}

    assert voices("none") == {0, 1}, "'none' is the bare two-voice statement"
    assert voices("third") == {0, 1, 2}, "'third' adds one inner colour voice"
    assert voices("triad") == {0, 1, 2, 3}, "'triad' adds two inner voices (full chord)"


_FILL_REG: RegisterProfile = RegisterProfile(
    soprano_anchor=72, arch=0, ladder_half=12, bass_base=0, bass_anchor=48,
    leap_threshold=3, leap_reach=1, step_reach=1)


def _c_vordersatz_plan() -> tuple[tuple[PlanStep, ...], tuple[Fraction, ...], tuple[Fraction, ...]]:
    """A minimal C-major I-IV-V-I Vordersatz plan (a solo tonic then the four
    foundation chords) with its onsets and spans -- the fixture the fill realizes."""
    span: Fraction = Fraction(3, 8)

    def _step(deg: int, solo: bool) -> PlanStep:
        return PlanStep(key_pc=0, mode="major",
                        step=EngineStep(degree=deg, bass=deg, follow=False, seventh=False),
                        intensity="broken", lead_high=None, solo=solo, figure=CLASSIC,
                        suspend=None)

    plan = (_step(1, True), _step(1, False), _step(4, False), _step(5, False), _step(1, False))
    onsets = tuple(span * i for i in range(5))
    spans = tuple(span for _ in range(5))
    return plan, onsets, spans


def check_fill_vetoes_a_parallel_across_a_dropped_chord_by_the_checker() -> None:
    """The inner fill voice is vetoed by the checker's OWN across-rest authority
    (find_pair_parallels), not a seam sample: where its patterned chord tone would
    complete a parallel perfect with the soprano it steps to another triad member
    (a fuller realizer) rather than sounding the parallel, and never leaves a chord
    silent. Fixture: the soprano sits an octave above voice 3's naive fill on the
    I->IV seam and rises with it (a parallel octave the naive pattern sounds).

    Falsifiable: (control) the naive same-degree fill DOES parallel the soprano by
    the authority; (guard) the vetoed fill logs zero parallel perfects against the
    soprano, the bass and the sibling fill voice, with a fill voice under every
    statement chord (an honest incomplete chord is allowed, silence is not)."""
    plan, onsets, spans = _c_vordersatz_plan()
    span: Fraction = spans[0]
    voice0 = [PeriodEvent(onsets[1], span, 67, 0), PeriodEvent(onsets[2], span, 69, 0),
              PeriodEvent(onsets[3], span, 72, 0), PeriodEvent(onsets[4], span, 72, 0)]
    voice1 = [PeriodEvent(onsets[1], span, 36, 1), PeriodEvent(onsets[2], span, 41, 1),
              PeriodEvent(onsets[3], span, 43, 1), PeriodEvent(onsets[4], span, 36, 1)]
    anchor: int = _FILL_REG.bass_anchor + 6
    # Control: the naive fill (voice 3's patterned degrees 5-6-2-3 in C) parallels
    # the soprano on the I->IV seam -- so the guard below is not vacuous.
    naive_q = [PeriodEvent(onsets[1 + i], span,
                           _seat_near(degree_pc(0, "major", d), anchor), 3)
               for i, d in enumerate((5, 6, 2, 3))]
    assert find_pair_parallels(_notes(voice0), _notes(naive_q)), (
        "control: the naive patterned fill must parallel the soprano, else the veto "
        "guard proves nothing"
    )
    fill = vordersatz_fill(level="triad", vordersatz=plan, onsets=onsets, spans=spans,
                           reg=_FILL_REG, voice0=voice0, voice1=voice1)
    by_voice: dict[int, list[PeriodEvent]] = {}
    for e in fill:
        by_voice.setdefault(e.voice, []).append(e)
    for base in (voice0, voice1):
        for fv in (2, 3):
            assert not find_pair_parallels(_notes(base), _notes(by_voice.get(fv, []))), (
                f"the fill voice {fv} must not parallel voice {base[0].voice}"
            )
    assert not find_pair_parallels(_notes(by_voice.get(2, [])), _notes(by_voice.get(3, []))), (
        "the two fill voices must not parallel each other"
    )
    for onset in onsets[1:]:
        assert any(e.onset == onset for e in fill), (
            f"the statement chord at {onset} has no fill voice -- silence is not "
            f"allowed (an honest incomplete chord is, a silent one is not)"
        )


_VORDERSATZ_SPREAD: tuple[tuple[str, int], ...] = (
    ("C", 42),    # the operator's audition key -- clean, must stay clean
    ("G", 42),    # interior bass parallel + the voice-3 fill leak (both defects)
    ("A", 43),    # a seat parallel the root cannot re-octave -> honest inversion
    ("F", 42),    # a seat parallel cleared by re-octaving + an interior one
    ("Am", 43),   # a minor-key seat parallel (root-position fallback)
)


def check_vordersatz_region_is_parallel_clean_across_keys() -> None:
    """ACCEPTANCE: across the key/seed spread that surfaced the debt, the composed
    prelude logs ZERO parallel-perfect errors in the Vordersatz region (bars 1-2,
    onset < 2 whole notes) -- the checker is the oracle, so this greps the real
    pipeline's faults, not the notes by eye. Body faults (bar >= 3, the pre-existing
    spin baseline) are out of scope. Falsifiable: revert either the broken-bass
    veto or the fill's across-rest veto and a combo here logs a Vordersatz parallel."""
    for home, seed in _VORDERSATZ_SPREAD:
        result = compose(
            brief_dict={"genre": "fortspinnung", "seed": seed, "home_key": home},
            output_dir=None, trace=False, humanise_profile=None)
        region = [f for f in result.faults
                  if f.kind == "parallel_perfect" and f.severity == "error"
                  and f.onset < 2]
        assert not region, (
            f"{home}/{seed}: Vordersatz (bars 1-2) parallel-perfect faults: "
            f"{[(str(f.onset), f.voices, f.detail) for f in region]}"
        )


def check_a_form_without_a_vordersatz_opens_bassless() -> None:
    """FALSIFIABLE contrast: ``grand`` carries no vordersatz, so it keeps the
    solo-flourish opening -- the soprano states the head ALONE and the bass enters
    strictly after onset 0. This is the very opening the Vordersatz replaces; if
    the vordersatz/solo wiring regressed to always-prepend, this fails."""
    assert load_form("grand").vordersatz is None, "grand must have no vordersatz"
    events, _plan, _head, _end = compose_full_prelude(
        home=key_from_name("C"), form=load_form("grand"), seed=42)
    onsets = _bass_onsets(events)
    assert onsets and onsets[0] > 0, (
        f"the no-vordersatz form must open with the soprano alone (bass after the "
        f"solo), got first bass onset {onsets[0] if onsets else None}"
    )
