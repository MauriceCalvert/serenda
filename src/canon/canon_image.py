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
from functools import lru_cache
from typing import Callable

from theory.harmony_scale import (
    MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi, parse_key)

from canon.canon_map import image_position, image_time
from common.domain_canon import TransportMap
from weave.weave_line import WeaveLine
from weave.weave_note import Placed

_DEGREES_PER_OCTAVE = 7
_SEMITONES_PER_OCTAVE = 12
# Applied accidentals stay within a double sharp/flat -- the speller's fold cap (#0179). A station
# more than this from home would need a re-spell (enharmonic modulation), which is not built; the
# journey keeps to closely-related keys where every alteration is a single accidental.
_MAX_ALTERATION = 2


@lru_cache(maxsize=None)
def _scale_of(key: str) -> tuple[int, tuple[int, ...]]:
    """The (root pitch class, scale) a key names on its own."""
    root_pc, mode = parse_key(key=key)
    return root_pc, (MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST)


@lru_cache(maxsize=None)
def _region_tables(home_key: str, local_key: str) -> tuple[int, tuple[int, ...]]:
    """The (root pc, scale) that mints the HOME lattice INFLECTED to a station's local key -- the
    corpus mechanism for the harmonic journey (design section 11.3): keep the home root and letters
    and apply the local key's accidentals as small alterations (C->G raises degree 4, F->F#), NEVER
    re-root. A re-root transposes the whole line, so the melody LEAPS a fifth at every station seam
    and every degree is re-counted (the shipped canon's flaw); the alteration keeps the line in place
    and spells the station as tonicising accidentals over the home degrees. Both image voices take
    the SAME alteration (self-consonance-safe), and each altered note stays within a double accidental
    of its home letter, so the speller folds it (no #0179). Cached; identity when local == home
    (the `single` plan, byte-unchanged)."""
    home_root, home_scale = _scale_of(home_key)
    if local_key == home_key:
        return home_root, home_scale
    local_root, local_scale = _scale_of(local_key)
    local_pcs = frozenset((local_root + s) % _SEMITONES_PER_OCTAVE for s in local_scale)
    region: list[int] = []
    for s in home_scale:
        home_pc = (home_root + s) % _SEMITONES_PER_OCTAVE
        alt = next((a for a in (0, 1, -1, 2, -2)
                    if (home_pc + a) % _SEMITONES_PER_OCTAVE in local_pcs), None)
        assert alt is not None and abs(alt) <= _MAX_ALTERATION, (
            f"journey station {local_key!r} lies more than a double accidental from the home "
            f"{home_key!r} at pitch class {home_pc}; a distant modulation needs enharmonic "
            f"respelling (not built) -- keep the itinerary to closely-related keys"
        )
        region.append(s + alt)
    return home_root, tuple(region)


def real_semitones(level: int) -> int:
    """The chromatic size of a `level`-step diatonic interval in the reference (major)
    scale -- the fixed shift a `real` image transposes by. Exact at the intervals real is
    legal at (unison, fifth, octaves).

    Also the SEAT transport `canon_compass` measures one image voice's centre from another's
    by (#0354): a centre is a target the nearest in-compass octave is taken toward, never a
    bound, so the reference-scale reading is exact where a seat must be exact (the octave) and
    a semitone's approximation at a third."""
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
    return leader + real_semitones(m.level)


def image_midis(*, line: WeaveLine, key: str, seat_octave: int, m: TransportMap) -> list[int]:
    """The MIDI pitches `line`'s image under `m` SOUNDS at `seat_octave` -- the register
    search's read, minting no notes.

    It shares `_midi` with `images`, which is the whole point (L017, #0355): the seat used to
    be chosen with `weave_place.realized_midis`, which realises `base + level + pl` because the
    weaver seats by a diatonic LEVEL and knows nothing of a map. Under an inversion the mint
    realises `base + level + (2*(axis - 1) - pl)` instead, so probe and mint differed by
    `2*(axis - 1) - 2*pl` and the octave was chosen to put a pitch set the piece never sounds
    nearest the planned centre. Asking the same function both questions makes that class of
    disagreement unrepresentable rather than merely fixed.

    Every note is read, with no R016 truncation and no journey inflection: a seat is a REGISTER
    decision over the whole line in its home key, and a truncated or station-inflected read would
    seat the line against a fragment of itself. `images` owns those; this owns pitch alone."""
    root_pc, scale = _region_tables(key, key)
    base: int = seat_octave * _DEGREES_PER_OCTAVE + (line.degrees[0] - 1)
    return [_midi(m=m, base=base, pl=pl, root_pc=root_pc, scale=scale)
            for pl in line.pitch_levels]


def _kept_duration(*, onset: Fraction, dur: Fraction, body_end: Fraction | None) -> Fraction | None:
    """R016 truncation: the note's kept duration, or None when it starts at/after body_end."""
    if body_end is None or onset + dur <= body_end:
        return dur
    if onset >= body_end:
        return None
    return body_end - onset


def _sounding_at(*, line: WeaveLine, index: int) -> Fraction:
    """How long note `index` of `line` is HELD -- its own sounding length where the line breathes
    (Stage A2), else its whole inter-onset interval (legato, every line before that field)."""
    return line.durations[index] if line.sounding is None else line.sounding[index]


def images(
    *, line: WeaveLine, key: str, seat_octave: int, m: TransportMap, voice: int,
    span: Fraction, role: str, body_end: Fraction | None,
    key_at: Callable[[Fraction], str] | None = None, gen_base: Fraction = Fraction(0),
    base_offset: int = 0, contour_offset: int = 0,
) -> list[Placed]:
    """Mint `line`'s image under `m` in `voice`, seated at `seat_octave`, truncated at
    `body_end` (R016). `key` is the HOME key. For the harmonic journey (design section 11.3) each
    note's home lattice is INFLECTED to the station key `key_at(gen_base + t)` (t the note's
    line-local / generator-time onset) via `_region_tables` -- the applied-accidental alteration, not
    a re-root, so the melody stays in place and the station reads as a tonicisation; the leader and
    follower pass the SAME (gen_base, t) and take the same alteration (self-consonance-safe).
    `key_at=None` is the single home key (byte-unchanged). Pure and deterministic."""
    base: int = seat_octave * _DEGREES_PER_OCTAVE + (line.degrees[0] - 1) + base_offset
    out: list[Placed] = []
    local: Fraction = Fraction(0)
    for i in range(len(line.degrees)):
        # The ONSET comes from the inter-onset interval (WHEN the next note attacks) and the
        # DURATION from the sounding length (how long this one is held); a breathing line makes the
        # two differ, and R016 truncates the sounding length, never the interval.
        onset, _ioi = image_time(m=m, onset=local, duration=line.durations[i], span=span)
        local_key = key if key_at is None else key_at(gen_base + local)
        root_pc, scale = _region_tables(key, local_key)
        local += line.durations[i]
        kept = _kept_duration(
            onset=onset, dur=m.scale * _sounding_at(line=line, index=i), body_end=body_end)
        if kept is None:
            continue
        pl = line.pitch_levels[i] + contour_offset
        pos = base + image_position(m=m, pos=pl)
        out.append(Placed(
            pitch=_midi(m=m, base=base, pl=pl, root_pc=root_pc, scale=scale),
            onset=onset, duration=kept, voice=voice, degree=(pos % 7) + 1,
            role=role, prov=f"{role}.n{i}"))
    return out
