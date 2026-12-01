"""Octave-independent pitch geometry shared by weave placement and its seating probes."""
from functools import lru_cache

from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi, parse_key


def scale_for(key: str) -> tuple[int, tuple[int, ...]]:
    root_pc, mode = parse_key(key=key)
    return root_pc, MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST


@lru_cache(maxsize=4096)
def pitch_shape(key: str, base: int, levels: tuple[int, ...], alteration: tuple[int, ...]) -> tuple[int, ...]:
    """Sound the line at octave zero. A register seat translates the whole tuple by octaves."""
    root_pc, scale = scale_for(key)
    return tuple(diatonic_pos_to_midi(pos=base + pl, root_pc=root_pc, scale=scale)
                 + (alteration[i] if alteration else 0) for i, pl in enumerate(levels))
