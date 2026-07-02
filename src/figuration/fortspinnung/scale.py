"""Diatonic scale + triad math for the Fortspinnung engines.

Triads are built on the MAJOR / HARMONIC-MINOR scale of the home key -- the
exact pitch-class arithmetic the S1 probe proved "pure Bach". This is
deliberately NOT ``theory.harmony.degrees_to_midi`` (which is natural-minor and
degree-indexed): the figure rides absolute chord-tone pitch classes on a
register ladder, not scale degrees (see engine.py, figure.py). The degree-based
bridge to the shared realisation is a later (wiring) concern.
"""

# Chromatic offsets of the seven scale degrees from the tonic. Harmonic minor
# (raised 7th, ``11``) so the dominant triad carries its leading tone.
_MAJOR: tuple[int, ...] = (0, 2, 4, 5, 7, 9, 11)
_MINOR_HARMONIC: tuple[int, ...] = (0, 2, 3, 5, 7, 8, 11)


def scale_pcs(key_pc: int, mode: str) -> tuple[int, ...]:
    """The seven pitch classes of ``key_pc``'s scale (major / harmonic minor)."""
    assert mode in ("major", "minor"), f"mode must be major|minor, got {mode!r}"
    offs = _MAJOR if mode == "major" else _MINOR_HARMONIC
    return tuple((key_pc + x) % 12 for x in offs)


def degree_pc(key_pc: int, mode: str, degree: int) -> int:
    """The pitch class of scale degree ``degree`` (1-7) in ``key_pc``'s scale."""
    assert 1 <= degree <= 7, f"scale degree must be in 1-7, got {degree}"
    return scale_pcs(key_pc, mode)[degree - 1]


def chord_pcs(
    key_pc: int, mode: str, degree: int, *, seventh: bool = False,
) -> tuple[frozenset[int], int]:
    """The (pitch-class set, root pitch class) of the diatonic chord on
    ``degree`` (1-7) of ``key_pc``'s scale -- stacked thirds: a triad 1-3-5, or
    its seventh chord 1-3-5-7 when ``seventh`` (the diatonic 7th above the root,
    which spells the dominant/diminished sevenths the rosalia and pedal engines
    ride, e.g. V -> V7). The 7th is a chord tone like any other: the figure and
    the pinned bass ride it through the same chord-tone ladder."""
    sp = scale_pcs(key_pc, mode)
    i = degree - 1
    tones = {sp[i % 7], sp[(i + 2) % 7], sp[(i + 4) % 7]}
    if seventh:
        tones.add(sp[(i + 6) % 7])
    return frozenset(tones), sp[i % 7]


def triad(key_pc: int, mode: str, degree: int) -> tuple[frozenset[int], int]:
    """The (pitch-class set, root pitch class) of the diatonic triad on
    ``degree`` (1-7) of ``key_pc``'s scale -- stacked thirds 1-3-5."""
    return chord_pcs(key_pc, mode, degree)


def step_below(key_pc: int, mode: str, midi: int) -> int:
    """The MIDI note one diatonic scale-step below ``midi`` (which must itself be
    a tone of ``key_pc``'s scale). A diatonic second is one, two, or -- across
    the harmonic-minor 6th-to-7th, the augmented second -- three semitones, so
    the exact step is read off the scale rather than guessed at a fixed 2. This
    is what makes the ``follow`` rosalia land one true degree down every chord."""
    scale = set(scale_pcs(key_pc, mode))
    assert midi % 12 in scale, (
        f"step_below expects a scale tone: MIDI {midi} (pc {midi % 12}) is not in "
        f"the {key_pc}/{mode} scale {sorted(scale)}"
    )
    for d in (1, 2, 3):
        if (midi - d) % 12 in scale:
            return midi - d
    assert False, f"no scale tone within 3 semitones below {midi} -- a 7-note scale always has one"
