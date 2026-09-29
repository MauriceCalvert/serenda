"""The shared spell-and-emit tail (#0088 Wave 1, A007).

The two-voice renderers that build a pre-spelling accumulator -- the periodic
gait's ``gait.gait_span`` and ``gait.gait_dev_span``, and the VM's
``realizer.realize_emit.emit_span`` -- each hold the same intermediate form: a
per-voice list of ``(onset, duration, natural_midi, degree)`` tuples,
pre-spelling. They then finish identically: sort each voice by onset, run the
grid-driven chromatic ``spell_lines`` over both voices together, zip the spelled
pitches back into ``Note`` objects, and sort the result canonically by
``(onset, voice)``.

That tail was once byte-for-byte duplicated across three renderers --
figuration_renderer, gait_renderer and ground_renderer, the first and last since
excised with their Forms. It lives here once. The helper knows the renderers'
raw tuple shape and their two-voice spelling discipline, so it sits in this
``emission`` package rather than in common/.
"""

from fractions import Fraction

from common.domain import HarmonicGrid, Note
from theory.grid_harmony import spell_lines

# The pre-spelling accumulator each renderer fills: voice index -> list of
# (onset, duration, natural_midi, degree) in attack order.
RawVoices = dict[int, list[tuple[Fraction, Fraction, int, int]]]


def spell_and_emit(raw: RawVoices, harmonic_grid: HarmonicGrid) -> list[Note]:
    """Spell *raw* against *harmonic_grid* and emit canonically-sorted Notes.

    Voices are processed in ascending index order; each voice's tuples are
    sorted by onset before spelling, both lines are spelled together (so the
    grid-driven chromatic decisions are coordinated across voices), and the
    returned Notes are sorted by ``(onset, voice)``."""
    ordered: list[tuple[int, list[tuple[Fraction, Fraction, int, int]]]] = sorted(
        raw.items(),
    )
    for _v, items in ordered:
        items.sort(key=lambda t: t[0])
    spelled: list[list[int]] = spell_lines(
        lines=[
            ([m for _o, _d, m, _g in items], [o for o, _d, _m, _g in items])
            for _v, items in ordered
        ],
        grid=harmonic_grid,
    )
    notes: list[Note] = []
    for (voice, items), pitches in zip(ordered, spelled):
        for (onset, dur, _nat, degree), pitch in zip(items, pitches):
            notes.append(Note(
                pitch=pitch, onset=onset, duration=dur, voice=voice,
                degree=degree,
            ))
    notes.sort(key=lambda n: (n.onset, n.voice))
    return notes
