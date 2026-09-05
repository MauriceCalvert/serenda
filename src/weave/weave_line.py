# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The abstract weave line and its diatonic transport operators (design nvoice_weave_realizer).

A weave line is the register-free material the realizer transports: 1-based scale degrees,
whole-note-unit durations, and cumulative diatonic pitch-levels (pl[0] = 0, the octave-unwrapped
contour). It is exactly the (degrees, durations, pitch_levels) triple the cs2 source and
``theory.harmony_realise`` already speak, wrapped so the transport operators -- diatonic
transposition and cell slicing -- have a typed home. Placement into pitch is ``weave_place`` (via
the L025 ``diatonic_pos_to_midi`` path); this module never touches MIDI.
"""
from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class WeaveLine:
    """One transportable line. ``pitch_levels`` carries the whole octave-unwrapped contour, so a
    degree and its pitch-level must agree mod 7 (the invariant the corpus lines already hold)."""
    degrees: tuple[int, ...]
    durations: tuple[Fraction, ...]
    pitch_levels: tuple[int, ...]
    name: str
    # Per-note SOUNDING length (canon_breathing_solution.md Stage A2). ``durations`` is the
    # inter-onset interval, so a line carrying only it can never rest: the next note simply
    # follows. ``sounding[i] <= durations[i]`` is how long note i is HELD, the difference being
    # silence. ``None`` -- the default, and every line built before this field -- means legato,
    # so the geometry, the transports and the placer are all byte-unchanged without it.
    sounding: tuple[Fraction, ...] | None = None

    def __post_init__(self) -> None:
        n: int = len(self.degrees)
        assert n > 0, f"{self.name}: empty line"
        assert n == len(self.durations) == len(self.pitch_levels), (
            f"{self.name}: ragged line "
            f"({n}/{len(self.durations)}/{len(self.pitch_levels)})")
        assert self.pitch_levels[0] == 0, (
            f"{self.name}: pitch_levels must open on 0, got {self.pitch_levels[0]}")
        for i in range(n):
            assert (self.degrees[i] - self.degrees[0]) % 7 == self.pitch_levels[i] % 7, (  # lawcheck: L028 degree-difference vs pitch-level, both diatonic-step units mod 7 (the line's defining identity)
                f"{self.name}: degree/pitch-level disagree at {i} "
                f"(degree {self.degrees[i]}, pitch_level {self.pitch_levels[i]})")
        assert self.sounding is None or (
            len(self.sounding) == n
            and all(0 < s <= d for s, d in zip(self.sounding, self.durations))), (
            f"{self.name}: sounding lengths {self.sounding} must be one per note and each "
            f"within (0, its duration] of {self.durations}")

    @property
    def total(self) -> Fraction:
        return sum(self.durations, Fraction(0))


def transposed(line: WeaveLine, level: int) -> WeaveLine:
    """The line moved ``level`` diatonic steps: degrees rotate mod 7, the contour is kept (the
    register is chosen at placement). ``level`` 0 returns an equal line under a new name."""
    degrees: tuple[int, ...] = tuple(((d - 1 + level) % 7) + 1 for d in line.degrees)
    return WeaveLine(degrees, line.durations, line.pitch_levels, f"{line.name}@{level:+d}",
                     line.sounding)


def sliced(line: WeaveLine, start: int, stop: int) -> WeaveLine:
    """The contiguous cell ``[start, stop)`` as its own line, its pitch-levels re-based to 0."""
    assert 0 <= start < stop <= len(line.degrees), (
        f"{line.name}: bad slice [{start}, {stop}) of {len(line.degrees)}")
    base: int = line.pitch_levels[start]
    return WeaveLine(
        line.degrees[start:stop], line.durations[start:stop],
        tuple(pl - base for pl in line.pitch_levels[start:stop]),
        f"{line.name}[{start}:{stop}]",
        None if line.sounding is None else line.sounding[start:stop])


def breathe_tail(line: WeaveLine, delta: Fraction) -> int:
    """The count of tail notes a voice entering ``delta`` late drops so it ends BY the bar line --
    the delayed voice breathes at the bar (design Example A's ``drop_tail`` on the stretto follower;
    the same discipline the dovetail displacement takes). Bar-aligning the block is what lets the
    assembler tile the following grid with no leading general pause: an un-breathed delayed voice
    overhangs ``delta`` past the bar, pushing the end-anchored fill a grid step late and leaving the
    whole texture silent across the remainder. Keeps at least the head (the overlap the delay makes);
    a wide ``delta`` leaves a head-fragment (design st2's head-stretto)."""
    budget: Fraction = line.total - delta
    acc: Fraction = Fraction(0)
    kept: int = 0
    for dur in line.durations:
        if acc + dur > budget:
            break
        acc += dur
        kept += 1
    return len(line.durations) - max(1, kept)   # never drop the head (the overlap the delay makes)


def inverted(line: WeaveLine, axis: int) -> WeaveLine:
    """The diatonic mirror about ``axis``: degree ``d`` -> ``((axis - (d-1)) % 7) + 1`` and every
    pitch-level negated. The contour turns upside down (the certified inversion deployment); the
    register is chosen at placement. ``pitch_levels[0]`` stays 0, so the result opens on 0 like any
    line the placer seats."""
    degrees: tuple[int, ...] = tuple(((axis - (d - 1)) % 7) + 1 for d in line.degrees)
    return WeaveLine(degrees, line.durations, tuple(-pl for pl in line.pitch_levels),
                     f"{line.name}inv{axis}", line.sounding)
