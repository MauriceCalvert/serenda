# Degree convention: 1-based. Duration convention: whole-note units.

"""The v1 -> v2 canon translation (`docs/Tier3_Design/canon_engine.md` section 5, spec
section 2).

The shipped genre block `{distance_bars, interval_semitones}` is not refused under the
general engine -- it is TRANSLATED to a `CanonSpec` so the old genre keeps resolving.
One `subject` generator `dux`, two image voices: voice 0 the generator delayed by the
distance at the unison, voice 1 the generator at the octave (a real level), over an
open body with a ground grid, closed by the unified appended close. The octave-only
condition of the shipped lock is preserved (any other interval is still refused).
"""

from fractions import Fraction

from common.constants import CANON_DEFAULT_BODY_CYCLES
from common.domain_canon import (
    CanonSpec,
    GeneratorSpec,
    TimeStructure,
    TransportMap,
    VoiceSpec,
)
from canon.canon_spec_time import solver_from_block

_SEMITONES_PER_OCTAVE = 12
_DEGREES_PER_OCTAVE = 7


def translate_v1(*, block: dict, bar_length: Fraction) -> CanonSpec:
    """Translate a `{distance_bars, interval_semitones}` block to a resolved CanonSpec."""
    distance: object = block["distance_bars"]
    interval: object = block["interval_semitones"]
    assert isinstance(distance, int) and not isinstance(distance, bool) and distance >= 1, (
        f"v1 canon `distance_bars` must be a positive whole number of bars, got {distance!r}"
    )
    assert isinstance(interval, int) and not isinstance(interval, bool), (
        f"v1 canon `interval_semitones` must be a whole number of semitones, got {interval!r}"
    )
    assert interval != 0 and interval % _SEMITONES_PER_OCTAVE == 0, (
        f"v1 canon `interval_semitones` must be a non-zero multiple of {_SEMITONES_PER_OCTAVE} "
        f"(an octave canon), got {interval}; any other interval needs the general v2 block"
    )
    level: int = _DEGREES_PER_OCTAVE * interval // _SEMITONES_PER_OCTAVE
    dux = GeneratorSpec(id="dux", material="subject", cantus=None, span="body")
    leader = VoiceSpec(
        voice=0, kind="image", source="dux", rhythm=None,
        map=TransportMap(
            delay=distance * bar_length, scale=Fraction(1), reverse=False,
            level=0, inversion=False, axis=1, mode="tonal",
        ),
    )
    follower = VoiceSpec(
        voice=1, kind="image", source="dux", rhythm=None,
        map=TransportMap(
            delay=Fraction(0), scale=Fraction(1), reverse=False,
            level=level, inversion=False, axis=1, mode="real",
        ),
    )
    return CanonSpec(
        generators=(dux,), voices=(leader, follower),
        time_structure=TimeStructure(
            mode="open", cycle_bars=0, step_semitones=0, cycles=1,
            body_cycles=CANON_DEFAULT_BODY_CYCLES, sections=1, exchange=(),
        ),
        key_plan="single", harmonic_grid="ground", close="appended", coda_bars=0,
        presentation="plain",
        # The v1 lock declares NO breathing cap and says so. `max_fast_run` has no default
        # any more, because a default of 0 is a default that DISABLES (L031): the v1 octave
        # derivation genuinely wants its dense 16th surface, which is a decision, not an
        # omission. Byte-identical -- 0 is what it inherited before.
        solver=solver_from_block(raw={"max_fast_run": 0}),
    )
