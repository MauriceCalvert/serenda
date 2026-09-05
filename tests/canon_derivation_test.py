"""Stage 1 general derivation invariant (`canon.canon_invariant.derivation_breaches`,
design section 9): the shipped octave canon as the special case, round-trips under each
map term, and one reject fixture per term (E007).
"""

from fractions import Fraction

from canon.canon_image import images
from canon.canon_invariant import derivation_breaches
from canon.canon_solution import CanonSolution
from canon.canon_spec import spec_from_block
from common.constants import CANON_DEFAULT_BODY_CYCLES
from common.domain import Note
from common.domain_canon import (
    CanonSpec, GeneratorSpec, SolverWeights, TimeStructure, TransportMap, VoiceSpec,
)
from weave.weave_line import WeaveLine
from weave.weave_note import to_notes

_LINE = WeaveLine(degrees=(1, 2, 3, 4), durations=(Fraction(1, 4),) * 4,
                  pitch_levels=(0, 1, 2, 3), name="S")
_KEY = "C"
_SEATS = {0: 5, 1: 4}


def _octave_spec():
    return spec_from_block(block={"distance_bars": 4, "interval_semitones": -12},
                           presets_dir=None, voice_count=2, bar_length=Fraction(1),
                           voice_bodies={0: "kb", 1: "kb"}, ground=(1, 4, 5, 1))


def _map(**kw):
    base = dict(delay=Fraction(0), scale=Fraction(1), reverse=False, level=0,
                inversion=False, axis=1, mode="tonal")
    base.update({k: (Fraction(v) if k in ("delay", "scale") else v) for k, v in kw.items()})
    return TransportMap(**base)


def _spec(v1map, generators=("dux",)):
    gens = tuple(GeneratorSpec(id=g, material="subject", cantus=None, span="body")
                 for g in generators)
    voices = (
        VoiceSpec(voice=0, kind="image", source=generators[0], rhythm=None, map=_map()),
        VoiceSpec(voice=1, kind="image", source=generators[-1], rhythm=None, map=v1map),
    )
    return CanonSpec(
        generators=gens, voices=voices,
        time_structure=TimeStructure(mode="open", cycle_bars=0, step_semitones=0, cycles=1,
                                     body_cycles=CANON_DEFAULT_BODY_CYCLES, sections=1,
                                     exchange=()),
        key_plan="single", harmonic_grid="inferred", close="appended", coda_bars=0,
        presentation="plain",
        solver=SolverWeights(node_budget=1, w_clash=0.0, w_arch=0.0, w_fidelity=0.0,
                              max_fast_run=0))


def _mint(spec, gens):
    placed = []
    for v in spec.voices:
        placed += images(line=gens[v.source], key=_KEY, seat_octave=_SEATS[v.voice], m=v.map,
                         voice=v.voice, span=gens[v.source].total, role=v.source, body_end=None)
    return placed


def _breaches(spec, gens, notes):
    sol = CanonSolution(generators=gens, seats=_SEATS, placed=(), nodes=0)
    return derivation_breaches(notes=notes, solution=sol, spec=spec, key=_KEY,
                               bar_length=Fraction(1), body_end=None)


def _clean(spec, gens=None):
    gens = gens or {"dux": _LINE}
    notes = to_notes(_mint(spec, gens), _KEY)
    return _breaches(spec, gens, notes), notes, gens


# --- round-trips (zero breaches) --------------------------------------------------

def check_octave_special_case_is_strict():
    spec = _octave_spec()
    breaches, _, _ = _clean(spec)
    assert breaches == []


def check_inversion_map_round_trips():
    breaches, _, _ = _clean(_spec(_map(level=0, inversion=True)))
    assert breaches == []


def check_scale_map_round_trips():
    breaches, _, _ = _clean(_spec(_map(delay=Fraction(1), scale=Fraction(2))))
    assert breaches == []


def check_reverse_map_round_trips():
    breaches, _, _ = _clean(_spec(_map(reverse=True)))
    assert breaches == []


# --- one reject fixture per map term ----------------------------------------------

def _perturb(notes, voice, *, dpitch=0, donset=Fraction(0)):
    out = []
    hit = False
    for n in notes:
        if n.voice == voice and not hit:
            n = Note(pitch=n.pitch + dpitch, onset=n.onset + donset, duration=n.duration,
                     voice=n.voice, degree=n.degree, local_key=_KEY)
            hit = True
        out.append(n)
    return out


def check_level_breach_detected():
    spec = _octave_spec()
    _, notes, gens = _clean(spec)
    assert _breaches(spec, gens, _perturb(notes, 1, dpitch=1)) != []


def check_delay_breach_detected():
    spec = _octave_spec()
    _, notes, gens = _clean(spec)
    assert _breaches(spec, gens, _perturb(notes, 0, donset=Fraction(1, 4))) != []


def check_dropped_image_detected():
    spec = _octave_spec()
    _, notes, gens = _clean(spec)
    dropped = [n for i, n in enumerate(notes) if not (n.voice == 1 and i == len(notes) - 1)]
    assert _breaches(spec, gens, dropped) != []


def check_added_image_detected():
    spec = _octave_spec()
    _, notes, gens = _clean(spec)
    extra = notes + [Note(pitch=60, onset=Fraction(9, 4), duration=Fraction(1, 4), voice=1,
                          degree=1, local_key=_KEY)]
    assert _breaches(spec, gens, extra) != []


# --- free voices exempt, cantus derived -------------------------------------------

def check_free_voice_exempt():
    spec = _spec(_map(level=-7, mode="real"))
    free = VoiceSpec(voice=1, kind="free", source=None, map=None, rhythm=None)
    spec = CanonSpec(
        generators=spec.generators,
        voices=(spec.voices[0], free), time_structure=spec.time_structure,
        key_plan="single", harmonic_grid="inferred", close="appended", coda_bars=0,
        presentation="plain", solver=spec.solver)
    gens = {"dux": _LINE}
    notes = to_notes(_mint(_spec(_map()), gens), _KEY)   # voice-0 images + arbitrary voice-1
    notes.append(Note(pitch=99, onset=Fraction(0), duration=Fraction(1, 4), voice=1,
                      degree=1, local_key=_KEY))
    assert _breaches(spec, gens, notes) == []


def check_cantus_altered_detected():
    gens = {"dux": _LINE, "cf": WeaveLine(degrees=(5, 4, 3, 2), durations=(Fraction(1, 4),) * 4,
                                          pitch_levels=(0, -1, -2, -3), name="cf")}
    spec = _spec(_map(), generators=("dux", "cf"))
    notes = to_notes(_mint(spec, gens), _KEY)
    assert _breaches(spec, gens, _perturb(notes, 1, dpitch=2)) != []
