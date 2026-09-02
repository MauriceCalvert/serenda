# Degree convention: 1-based. Duration convention: whole-note units.

"""Image minting (spec section 4): the `Placed` notes ONE image voice is of a generator
line under a `TransportMap`.

Every canon voice's sound is minted here and nowhere else (D008: the solver never edits a
pitch), so the derivation invariant re-derives with this same function and the two agree
by construction. Realisation is the L025 `diatonic_pos_to_midi` path -- the primitive
`weave_place.realize_line` itself uses -- so there is no second pitch model (L017); the
map's per-note time/position transform (reverse, scale, inversion) is applied here, note
by note, because it does not factor through realize_line's whole-line placement.

Stage 1 mints direct tonal/real images and tonal inversions (and reverse, scale). A real
CHROMATIC inversion (the Offering riddle) is refused here until Stage 3, where it lands.
"""

from fractions import Fraction

from theory.harmony_scale import (
    MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi, parse_key)

from canon.canon_map import image_position, image_time
from common.domain_canon import TransportMap
from weave.weave_line import WeaveLine
from weave.weave_note import Placed

_DEGREES_PER_OCTAVE = 7
_SEMITONES_PER_OCTAVE = 12


def _real_semitones(level: int) -> int:
    """The chromatic size of a `level`-step diatonic interval in the reference (major)
    scale -- the fixed shift a `real` image transposes by. Exact at the intervals real is
    legal at (unison, fifth, octaves)."""
    return (_SEMITONES_PER_OCTAVE * (level // _DEGREES_PER_OCTAVE)
            + MAJOR_SCALE_ST[level % _DEGREES_PER_OCTAVE])


def _midi(*, m: TransportMap, base: int, pl: int, root_pc: int, scale: tuple[int, ...]) -> int:
    if m.mode == "tonal":
        return diatonic_pos_to_midi(
            pos=base + image_position(m=m, pos=pl), root_pc=root_pc, scale=scale)
    assert not m.inversion, (
        "a real (chromatic) inversion is Stage 3+ (the Offering riddle); this Stage-1 "
        "canon_image mints tonal inversions and direct real/tonal images only"
    )
    leader = diatonic_pos_to_midi(pos=base + pl, root_pc=root_pc, scale=scale)
    return leader + _real_semitones(m.level)


def _kept_duration(*, onset: Fraction, dur: Fraction, body_end: Fraction | None) -> Fraction | None:
    """R016 truncation: the note's kept duration, or None when it starts at/after body_end."""
    if body_end is None or onset + dur <= body_end:
        return dur
    if onset >= body_end:
        return None
    return body_end - onset


def images(
    *, line: WeaveLine, key: str, seat_octave: int, m: TransportMap, voice: int,
    span: Fraction, role: str, body_end: Fraction | None,
) -> list[Placed]:
    """Mint `line`'s image under `m` in `voice`, seated at `seat_octave`, truncated at
    `body_end` (R016). Pure and deterministic."""
    root_pc, mode = parse_key(key=key)
    scale = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    base: int = seat_octave * _DEGREES_PER_OCTAVE + (line.degrees[0] - 1)
    out: list[Placed] = []
    local: Fraction = Fraction(0)
    for i in range(len(line.degrees)):
        onset, dur = image_time(m=m, onset=local, duration=line.durations[i], span=span)
        local += line.durations[i]
        kept = _kept_duration(onset=onset, dur=dur, body_end=body_end)
        if kept is None:
            continue
        pos = base + image_position(m=m, pos=line.pitch_levels[i])
        out.append(Placed(
            pitch=_midi(m=m, base=base, pl=line.pitch_levels[i], root_pc=root_pc, scale=scale),
            onset=onset, duration=kept, voice=voice, degree=(pos % 7) + 1,
            role=role, prov=f"{role}.n{i}"))
    return out
