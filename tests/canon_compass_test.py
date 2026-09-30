"""The canon's two register decisions (canon.canon_compass, design section 6, finding #0354): the
hard GATE compass the solver checks a candidate's range against, and the SEAT centre each image
voice is drawn toward. A keyboard gates in the whole instrument and seats by the preset's maps off
the tessitura anchor; a consort of single-line players (`FormationBinding.single_line_stems`) gates and
centres in each voice's own instrument. Each consort brief names its consort and voice count: the compass
reads the binding. Pure -- no solve, no compose."""

from fractions import Fraction
from types import SimpleNamespace

from canon.canon_compass import notional_compass, seat_centres
from common.domain_canon import CanonSpec, GeneratorSpec, SolverWeights, TimeStructure, \
    TransportMap, VoiceSpec

_HARPSICHORD_COMPASS = (29, 89)     # the left hand's floor to the right hand's ceiling, unioned
_HARPSICHORD_ANCHOR = 75            # tessitura_high 84, less the anchor drop


def _keyboard_brief(voice_count: int = 3):
    """A keyboard canon's brief: the engine canons name `consort: harpsichord3` (formation keyboard_3_rh); a
    two-voice canon may name none and compose on the default binding."""
    return SimpleNamespace(instrumentation=None, consort="harpsichord3" if voice_count == 3 else None,
                           voice_count=voice_count)


def _map(*, level: int, inversion: bool = False, axis: int = 1, delay: int = 0):
    return TransportMap(delay=Fraction(delay), scale=Fraction(1), reverse=False, level=level,
                        inversion=inversion, axis=axis, mode="tonal")


def _spec(*maps: TransportMap) -> CanonSpec:
    """A spec whose only content is its image maps -- the seating reads nothing else."""
    return CanonSpec(
        generators=(GeneratorSpec(id="dux", material="subject", cantus=None, span="body"),),
        voices=tuple(VoiceSpec(voice=v, kind="image", source="dux", rhythm=None, map=m)
                     for v, m in enumerate(maps)),
        time_structure=TimeStructure(mode="open", cycle_bars=0, step_semitones=0, cycles=1,
                                     body_cycles=4, sections=1, exchange=()),
        key_plan="single",
        harmonic_grid="inferred", close="appended", coda_bars=0, presentation="plain",
        solver=SolverWeights(node_budget=2000, w_clash=1.0, w_arch=0.25, w_fidelity=0.1,
                             max_fast_run=4))


# --- the gate compass ----------------------------------------------------------------------

def check_keyboard_gates_in_the_whole_instrument():
    # A keyboard's compass IS the keyboard: both hands ride one body and `Scoring.voice_compass`
    # unions it, so the draw gates in the same band the render gate does. The former 18-semitone
    # band was a cage the solver had to search its way out of (#0354).
    kb = notional_compass(brief=_keyboard_brief())
    assert set(kb) == {0, 1, 2}, f"every scored voice gets a compass, got {sorted(kb)}"
    assert set(kb.values()) == {_HARPSICHORD_COMPASS}, (
        f"all three voices gate in the harpsichord's own compass, got {kb}")


def check_keyboard_compass_matches_the_render_gate():
    # the draw's compass IS the render gate's per-voice compass (Scoring.voice_compass), so a
    # solution clean at the draw is clean at the render -- the two must be the same numbers.
    from common.testing.scoring_builders import a_keyboard_scoring
    assert notional_compass(brief=_keyboard_brief()) == \
        a_keyboard_scoring(voice_count=3).voice_compass()


def check_keyboard_consort_reads_the_same_keyboard_as_the_default():
    # the engine canons name `consort: harpsichord3`: the brief carries no instrumentation, so the
    # compass resolves through the consort's formation binding. It must land on the same harpsichord as
    # the no-consort default binding -- otherwise the draw would gate in one keyboard and the render in
    # another.
    consort = SimpleNamespace(instrumentation=None, consort="harpsichord", voice_count=2)
    assert notional_compass(brief=consort) == notional_compass(brief=_keyboard_brief(voice_count=2))
    assert set(notional_compass(brief=_keyboard_brief()).values()) == {_HARPSICHORD_COMPASS}
    spec = _spec(_map(level=2, delay=2), _map(level=0))
    assert seat_centres(brief=consort, spec=spec) == seat_centres(brief=_keyboard_brief(voice_count=2), spec=spec)


def check_a_consort_less_canon_of_three_voices_is_refused():
    # REJECT: the default binding is two parts; a three-voice canon names its keyboard consort.
    import pytest
    with pytest.raises(AssertionError, match="name a consort with 3 parts"):
        notional_compass(brief=SimpleNamespace(instrumentation=None, consort=None, voice_count=3))


def check_consort_seats_each_voice_in_its_own_instrument():
    # a distinct-body duo: voice 0 the alto recorder, voice 1 the bass recorder -- offset registers,
    # so the two canon voices keep their own bands.
    c = notional_compass(brief=SimpleNamespace(instrumentation=("recorder_alto", "recorder_bass"),
                                               consort="recorder_duo", voice_count=2))
    assert set(c) == {0, 1}
    assert c[0][0] > c[1][0] and c[0][1] > c[1][1], (
        f"the alto {c[0]} must sit above the bass recorder {c[1]}")


def check_consort_compass_matches_the_render_gate():
    from common.testing.scoring_builders import a_lines_scoring
    instr = ("violin", "cello")
    c = notional_compass(brief=SimpleNamespace(instrumentation=instr, consort="violin_cello", voice_count=2))
    assert c == a_lines_scoring(stems=instr).voice_compass()


# --- the seat centres ----------------------------------------------------------------------

def check_octave_canon_seats_where_it_always_did():
    # voice 0 the delayed unison, voice 1 the octave-below leader (octave_accompanied's own maps).
    # The upper voice takes the tessitura anchor and the leader lands a real octave under it --
    # which is exactly where the former octave-apart bands put the pair, so the one canon that rule
    # was written for is unmoved.
    centres = seat_centres(brief=_keyboard_brief(), spec=_spec(_map(level=0, delay=2),
                                                               _map(level=-7)))
    assert centres == {0: _HARPSICHORD_ANCHOR, 1: _HARPSICHORD_ANCHOR - 12}, centres


def check_third_canon_seats_a_third_apart_not_an_octave():
    # third_accompanied's maps: the follower a diatonic third ABOVE the leader. Bach's canon at the
    # third on one manual sounds a third (Goldberg 9, +5 semitones), not the tenth an octave-apart
    # seating forced. The pair rides one register and crosses -- `crossing_exempt`.
    centres = seat_centres(brief=_keyboard_brief(), spec=_spec(_map(level=2, delay=2),
                                                               _map(level=0)))
    gap = centres[0] - centres[1]
    assert centres[0] == _HARPSICHORD_ANCHOR, centres
    assert 3 <= gap <= 5, f"a canon at the third seats its pair a third apart, got {gap}: {centres}"


def check_inverted_map_seats_by_its_mirror_about_the_axis():
    # fifth_accompanied's maps: level 4 INVERTED about the tonic. The offset is the mirror of the
    # generator's identity register about the axis, so the seating reads the inversion rather than
    # ignoring it -- a fifth, not the twelfth the octave-apart bands imposed.
    centres = seat_centres(brief=_keyboard_brief(), spec=_spec(_map(level=4, inversion=True, axis=1,
                                                                   delay=2), _map(level=0)))
    assert centres[0] - centres[1] == 7, centres
    # the axis MOVES the mirror: about degree 3 the image lands four diatonic steps lower.
    higher_axis = seat_centres(brief=_keyboard_brief(),
                               spec=_spec(_map(level=4, inversion=True, axis=3, delay=2),
                                          _map(level=0)))
    assert higher_axis[0] - higher_axis[1] == 13, higher_axis


def check_consort_centres_are_the_bands_own_centres():
    # unchanged for a distinct-body consort: each voice is drawn to the middle of its own
    # instrument, which is what seated the Stage-3 interval canons on violin/cello.
    brief = SimpleNamespace(instrumentation=("violin", "cello"), consort="violin_cello", voice_count=2)
    compass = notional_compass(brief=brief)
    centres = seat_centres(brief=brief, spec=_spec(_map(level=2, delay=2), _map(level=0)))
    assert centres == {v: (compass[v][0] + compass[v][1]) // 2 for v in (0, 1)}, centres
