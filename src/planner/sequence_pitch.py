"""A sequence model's notes as PITCHES (docs/Tier3_Design/toccata.md S6q.2): a `(position, raise)` note in a link's
key, the register shift the section takes whole, and the octave fold a part takes where its line leaves its hand.

- **A note** sounds `diatonic_pos_to_midi` of its position on the key's natural scale, raised a semitone where the
  witness read it raised AND the link is minor: a raise is the ascending melodic minor's sixth or seventh (#0360,
  910/2's `C# D# E# F#` under F# minor), and a major key's sixth and seventh already sit there (the first compose of
  S6q sharpened C major's A and B, ten checker errors).
- **The chain.** Each link's octave follows the one before by the path's SIGNED step (`link_offsets`): a step down a
  third moves the model down a third, whatever the two keys' letters (positions count from each key's own root, so a
  link on a higher root would otherwise jump an octave up, as the first compose's did).
- **The shift** is one octave count for the whole section: the one that keeps most of EVERY link's notes inside
  their parts' hands (the model's voicing kept whole, the path's whole envelope read); nearest to none on a tie.
- **A fold** moves one part's line an octave toward its hand where a note of it lies outside; None where neither
  octave holds the whole line. The plan folds a whole link first and a part alone last (`sequence_plan`).
"""
from __future__ import annotations

from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_of_midi, diatonic_pos_to_midi, parse_key

_OCTAVE: int = 12
_SHIFTS: tuple[int, ...] = (0, -1, 1, -2, 2)     # octaves, nearest first: a tie keeps the witness's register
_TRITONE: int = 6                                # a step with no sign takes the nearer way, down on a tie
_ORIGIN: int = 12                                # position 0 is the key's root in octave 1 (`diatonic_pos_to_midi`)


def _scale(key: str) -> tuple[int, tuple[int, ...]]:
    root, mode = parse_key(key)
    return root, MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST


def pitch(note: tuple[int, int], *, key: str) -> int:
    """The MIDI pitch of *note* in *key* (module docstring): the raise in a minor key only."""
    root, scale = _scale(key)
    return diatonic_pos_to_midi(pos=note[0], root_pc=root, scale=scale) + (note[1] if scale == MINOR_SCALE_ST else 0)


def link_offsets(*, keys: tuple[str, ...], signs: tuple[int, ...]) -> tuple[int, ...]:
    """The octave offset (semitones) each link adds so the chain moves by the path's signed steps (module docstring):
    *signs* one per step, the last link's 0 taking the nearer way."""
    assert len(signs) == len(keys) - 1, f"{len(signs)} step signs for {len(keys)} links"
    roots: list[int] = [parse_key(k)[0] for k in keys]
    out: list[int] = [0]
    sounding: int = _ORIGIN + roots[0]
    for i, sign in enumerate(signs, start=1):
        up: int = (roots[i] - roots[i - 1]) % _OCTAVE  # lawcheck: L028 pitch-class fold
        move: int = up if sign > 0 else up - _OCTAVE if sign < 0 else (up if up < _TRITONE else up - _OCTAVE)
        sounding += move
        out.append(sounding - _ORIGIN - roots[i])
        assert out[-1] % _OCTAVE == 0, f"link {i + 1}: an offset of {out[-1]} semitones is no octave"  # lawcheck: L028 octave
    return tuple(out)


def step_above(midi: int, *, key: str) -> int:
    """The diatonic step above *midi* in *key*: a raised note steps from the natural it raises."""
    root, scale = _scale(key)
    pos = diatonic_pos_of_midi(midi=midi, root_pc=root, scale=scale)
    if pos is None:
        pos = diatonic_pos_of_midi(midi=midi - 1, root_pc=root, scale=scale)
    assert pos is not None, f"MIDI {midi} is neither a natural of {key} nor a raised one"
    return diatonic_pos_to_midi(pos=pos + 1, root_pc=root, scale=scale)


def _inside(pitches: list[int], rng: tuple[int, int]) -> int:
    return sum(1 for p in pitches if rng[0] <= p <= rng[1])


def octave_shift(*, pitches: dict[int, list[int]], ranges: dict[int, tuple[int, int]]) -> int:
    """The section's register shift in semitones (module docstring)."""
    best = max(_SHIFTS, key=lambda k: sum(_inside([p + k * _OCTAVE for p in ps], ranges[part])
                                          for part, ps in pitches.items()))
    return best * _OCTAVE


def fold(pitches: list[int], *, rng: tuple[int, int]) -> list[int] | None:
    """*pitches* inside *rng*, folded an octave where a note lies outside (module docstring)."""
    if _inside(pitches, rng) == len(pitches):
        return pitches
    for k in (_OCTAVE, -_OCTAVE):
        moved = [p + k for p in pitches]
        if _inside(moved, rng) == len(moved):
            return moved
    return None
