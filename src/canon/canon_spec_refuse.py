# Degree convention: 1-based.

"""The contextual canon-load refusals (spec section 2, grammar section 10.1) -- the ones
that need a fact the domain type cannot see: the genre voice_count, the ground, the
consort's body topology, and the cross-field mode/close/section rules. Each is one
assert naming the fix (L021). The purely structural refusals live in the domain
`__post_init__` (voice indices, image sources, scale > 0).
"""

from canon.canon_map import image_pairs, pair_crossing_class
from common.domain_canon import CanonSpec, VoiceSpec

_REAL_LEVELS = (0, 4, -4)
_DEGREES_PER_OCTAVE = 7


def _image_voices(spec: CanonSpec) -> list[VoiceSpec]:
    return [v for v in spec.voices if v.kind == "image"]


def _is_permutation(*, row: tuple[int, ...], of: list[int]) -> bool:
    return sorted(row) == sorted(of)


def _refuse_time(*, spec: CanonSpec) -> None:
    ts = spec.time_structure
    open_ = ts.mode == "open"
    for v in _image_voices(spec):
        assert not v.map.reverse or open_, (
            f"voice {v.voice} is a reverse (crab) image, legal only in an open time "
            f"structure, not {ts.mode!r}"
        )
    assert open_ or ts.sections == 1, (
        f"sections={ts.sections} needs an open time structure, not {ts.mode!r}"
    )
    assert len(ts.exchange) == max(ts.sections - 1, 0), (
        f"a canon with {ts.sections} sections needs {max(ts.sections - 1, 0)} exchange "
        f"rows (one per section after the first), got {len(ts.exchange)}"
    )
    images = [v.voice for v in _image_voices(spec)]
    for row in ts.exchange:
        assert _is_permutation(row=row, of=images), (
            f"exchange row {row} must be a permutation of the image voices {images}"
        )


def _refuse_modes(*, spec: CanonSpec) -> None:
    spiral = spec.time_structure.mode == "spiral"
    for v in _image_voices(spec):
        m = v.map
        if m.mode != "real":
            continue
        assert m.inversion or spiral or m.level in _REAL_LEVELS or m.level % _DEGREES_PER_OCTAVE == 0, (
            f"voice {v.voice} asks mode: real at level {m.level}; a real canon is attested "
            f"only at unison/fifth/octaves (level 0, +-4, or a multiple of 7), under "
            f"inversion, or in a spiral -- use mode: tonal here"
        )


def _refuse_crossings(*, spec: CanonSpec, voice_bodies: dict[int, str]) -> None:
    # Read off the SPEC, not the raw mapping (#0356): the declaration now has a second reader --
    # the checker, which takes it as `crossing_exempt_pairs` on the plan -- and one fact may not
    # have two sources (L017).
    if spec.crossing_exempt:
        return
    for a, b in image_pairs(spec=spec):
        same_body = voice_bodies[a] == voice_bodies[b]
        structural = pair_crossing_class(
            a=spec.voices[a].map, b=spec.voices[b].map) == "structural"
        assert not (same_body and structural), (
            f"canon images at voices {a} and {b} must cross (a structural "
            f"crossing class) yet ride the same physical body; choose a distinct-body "
            f"consort, or mark the preset crossing_exempt: true (L004)"
        )


def refuse_context(
    *, spec: CanonSpec, voice_count: int,
    ground: tuple[int, ...] | None, voice_bodies: dict[int, str],
) -> None:
    """Apply every contextual load refusal to a parsed CanonSpec."""
    assert len(spec.voices) == voice_count, (
        f"canon declares {len(spec.voices)} voices but the genre voice_count is "
        f"{voice_count}; they must match -- fix the canon block or voice_count"
    )
    assert all(v.voice in voice_bodies for v in spec.voices), (
        f"voice_bodies {sorted(voice_bodies)} must cover every canon voice "
        f"{[v.voice for v in spec.voices]}"
    )
    assert spec.harmonic_grid != "ground" or ground is not None, (
        f"canon harmonic_grid is 'ground' but the genre declares no `ground:`; add a "
        f"ground progression or set harmonic_grid: inferred"
    )
    assert not (spec.presentation == "enigma" and spec.close == "appended"), (
        f"presentation: enigma has no close; remove close: appended (the riddle engraves "
        f"the leader alone)"
    )
    assert spec.coda_bars == 0 or spec.close == "free_coda", (
        f"canon coda_bars is {spec.coda_bars} but close is {spec.close!r}; coda_bars is "
        f"for close: free_coda only"
    )
    _refuse_time(spec=spec)
    _refuse_modes(spec=spec)
    _refuse_crossings(spec=spec, voice_bodies=voice_bodies)
