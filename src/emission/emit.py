"""The shared spell-and-emit tail (#0088 Wave 1, A007).

The two-voice renderers that build a pre-spelling accumulator -- the periodic
gait's ``gait.gait_span`` and the VM's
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

**The grip channel** (G3d, `docs/Tier3_Design/scarlatti_grips/design.md` S3.1-S3.2). A caller
that strikes GRIP TONES with its lines passes them apart from the lines, as ``grips``. They never
enter ``spell_lines``: the lines are spelled by ``spelled_lines`` from exactly the input they had
before grips existed, so no line pitch can move, and each grip tone then takes its slot window's
MODE from that finished spelling (``emission.grip_emit``, ``theory.grip_spelling``). With no
grips the output is the chordless tail's, byte for byte.
"""

from common.domain import HarmonicGrid, Note
from common.domain_line_plan import RawNote
from emission.grip_emit import grip_notes
from theory.grid_harmony import spell_lines

# The pre-spelling accumulator each renderer fills: voice index -> list of
# (onset, duration, natural_midi, degree) in attack order.
RawVoices = dict[int, list[RawNote]]


def spelled_lines(raw: RawVoices, harmonic_grid: HarmonicGrid) -> list[tuple[int, list[RawNote], list[int]]]:
    """(voice, its onset-sorted raw tuples, their spelled pitches) per voice, ascending -- the ONE
    coordinated spelling every line gets.

    Voices are processed in ascending index order; each voice's tuples are sorted by onset IN
    PLACE before spelling, and all lines are spelled together (so the grid-driven chromatic
    decisions are coordinated across voices). The grip channel reads this same spelling, so a
    grip's window mode is the mode the lines actually sound (design.md S3.2)."""
    ordered: list[tuple[int, list[RawNote]]] = sorted(raw.items())
    for _v, items in ordered:
        items.sort(key=lambda t: t[0])
    spelled: list[list[int]] = spell_lines(
        lines=[
            ([m for _o, _d, m, _g in items], [o for o, _d, _m, _g in items])
            for _v, items in ordered
        ],
        grid=harmonic_grid,
    )
    return [(voice, items, pitches) for (voice, items), pitches in zip(ordered, spelled)]


def spell_and_emit(raw: RawVoices, harmonic_grid: HarmonicGrid, grips: RawVoices | None = None) -> list[Note]:
    """Spell *raw* against *harmonic_grid* and emit canonically-sorted Notes.

    The lines are spelled by ``spelled_lines``; *grips* (voice -> grip tones, each struck with
    the line note of its voice at the same onset and duration) are minted marked
    (``Note.grip``) at their window-mode pitch by ``emission.grip_emit``. The returned Notes are
    sorted by ``(onset, voice)``, a line note before its grip tones. With *grips* None or empty
    the result is exactly the lines' Notes."""
    lines: list[tuple[int, list[RawNote], list[int]]] = spelled_lines(raw=raw, harmonic_grid=harmonic_grid)
    notes: list[Note] = [
        Note(pitch=pitch, onset=onset, duration=dur, voice=voice, degree=degree)
        for voice, items, pitches in lines
        for (onset, dur, _nat, degree), pitch in zip(items, pitches)
    ]
    notes.extend(grip_notes(grips=grips or {}, lines=lines, grid=harmonic_grid))
    notes.sort(key=lambda n: (n.onset, n.voice))
    return notes
