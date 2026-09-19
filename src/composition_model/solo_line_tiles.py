"""The solo line's TILES in pitch (S4a, `docs/Tier3_Design/cello_prelude.md` S8.14): seating a template, re-fitting.

Everything here is NATURAL pitch in a key -- a tile is its notes' MIDI on the key's natural scale; the grid raises
what its chord declares when the line is spelled. A pitch's diatonic POSITION counts scale steps from the key's
tonic at MIDI octave 1 (`theory.harmony_scale.diatonic_pos_to_midi`'s origin), so the octave of every pitch is
explicit (L025): a template note `k` steps above a root at position `r` IS position `r + k`.

A RE-FIT is Bach's move under a new chord (S2.7, S8.14): each PITCH of the tile moves one way wherever it recurs,
keeping its status -- a chord tone stays a chord tone of the new chord, a non-chord tone stays one -- by at most one
scale step (his moved notes go by step, 39 of 43); the step/leap profile of every interval is kept (a neighbour
stays a neighbour); the bass, when it holds, holds. Among the re-fits that keep all three, Bach's are those that
change the interval SIZES least -- the shape kept in pitch space -- and then move least; none at all, and there is
no re-fit. (1007 bar 1 into bar 2 over the held G2: G2 D3 B3 A3 becomes G2 E3 C4 B3, as he wrote it.)
"""
from __future__ import annotations

from itertools import product

from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi

Key = tuple[int, str]
_STEPS = 7
_OCTAVE = 12
_STEP_MAX = 2                    # semitones: an interval this small is a STEP, larger a LEAP (the mines' reading)
_TRIAD = frozenset({0, 2, 4})    # scale steps above the root that are its chord tones
_REACH = (-1, 0, 1)              # how far a re-fitted note may move, in scale steps


def scale(key: Key) -> tuple[int, ...]:
    return MAJOR_SCALE_ST if key[1] == "major" else MINOR_SCALE_ST


def to_midi(pos: int, key: Key) -> int:
    return diatonic_pos_to_midi(pos=pos, root_pc=key[0], scale=scale(key))


def to_pos(midi: int, key: Key) -> int:
    """The diatonic position of a NATURAL pitch of `key` (the inverse of `to_midi`)."""
    rel = (midi - key[0]) % _OCTAVE  # lawcheck: L028 pitch-class fold
    assert rel in scale(key), f"MIDI {midi} is not on {key}'s natural scale; the line seats natural pitches only"
    step = scale(key).index(rel)
    pos = ((midi - key[0] - scale(key)[step]) // _OCTAVE - 1) * _STEPS + step  # lawcheck: L028 pitch to position, one unit
    assert to_midi(pos, key) == midi, f"MIDI {midi} does not round-trip through position {pos} in {key}"
    return pos


def writable(midi: int, key: Key, raised: frozenset[int]) -> bool:
    """Whether a solo line can write this pitch at all: a natural of `key`, or a natural its slot raises.

    The line reads NATURAL pitches and lets the grid raise what each chord declares, so a plan that hands
    it a pitch outside this set hands it one it cannot spell. Both anchors are filtered by it before they
    are drawn (`solo_line_bass`, `solo_line_top`), which is why `natural` may assert rather than choose."""
    return ((midi - key[0]) % _OCTAVE in scale(key)  # lawcheck: L028 pitch-class fold
            or (midi - 1) % _OCTAVE in raised)      # lawcheck: L028 pitch-class fold


def natural(midi: int, key: Key, raised: frozenset[int]) -> int:
    """The NATURAL pitch of `key` that `midi` sounds: itself, or the natural its slot raises a semitone."""
    if (midi - key[0]) % _OCTAVE in scale(key):  # lawcheck: L028 pitch-class fold
        return midi
    assert (midi - 1) % _OCTAVE in raised, (  # lawcheck: L028 pitch-class fold
        f"MIDI {midi} is off {key}'s natural scale and its slot raises no natural under it ({sorted(raised)}); "
        f"a solo line reads natural pitches and lets the grid raise what its chord declares")
    return midi - 1


def degree(midi: int, key: Key) -> int:
    return to_pos(midi, key) % _STEPS + 1  # lawcheck: L028 diatonic-degree wrap


def is_chord_tone(pos: int, root_step: int) -> bool:
    return (pos - root_step) % _STEPS in _TRIAD  # lawcheck: L028 diatonic-degree wrap


def seat(offsets: tuple[int, ...], base: int, key: Key) -> tuple[int, ...]:
    """A template's notes with its root at diatonic position `base`."""
    return tuple(to_midi(base + k, key) for k in offsets)


def profile(pitches: tuple[int, ...]) -> tuple[int, ...]:
    """Each interval as sign x (repeat 0 / step 1 / leap 2)."""
    return tuple((b > a) - (b < a) if abs(b - a) <= _STEP_MAX else 2 * ((b > a) - (b < a))
                 for a, b in zip(pitches, pitches[1:]))


def refits(*, tile: tuple[int, ...], key: Key, old_root: int, new_root: int,
           held: int | None) -> list[tuple[int, ...]]:
    """Bach's re-fits of `tile` (natural pitches in `key`) from the chord on scale step `old_root` to the one on
    `new_root`; `held` is a bass pitch that holds, or None. Empty when none keeps every status, the profile and
    the held bass."""
    pitches = sorted(set(tile))
    options = [(0,) if m == held else tuple(
        d for d in _REACH if is_chord_tone(to_pos(m, key) + d, new_root) == is_chord_tone(to_pos(m, key), old_root))
        for m in pitches]
    keeps = []
    for moves in product(*options):
        mapped = {m: to_midi(to_pos(m, key) + d, key) for m, d in zip(pitches, moves)}
        moved = tuple(mapped[m] for m in tile)
        if profile(moved) == profile(tile) and moved != tile:
            keeps.append((_shape_change(tile, moved), sum(abs(a - b) for a, b in zip(moved, tile)), moved))
    best = min(((shape, motion) for shape, motion, _m in keeps), default=None)
    return [moved for shape, motion, moved in keeps if (shape, motion) == best]


def _shape_change(tile: tuple[int, ...], moved: tuple[int, ...]) -> int:
    """How much the interval SIZES change: the sum over intervals of |new size - old size|."""
    return sum(abs((d - c) - (b - a)) for (a, b), (c, d) in zip(zip(tile, tile[1:]), zip(moved, moved[1:])))
