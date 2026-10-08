"""A synthetic planned episode for the walking-bass tests: Example A's certified complex (A minor, 4/4, three parts,
the foundation part 2), a six-bar plan whose episode fills bars 3-4 over i VI | iv V (a dominant preparation),
the woven bar before it on V and the next entry (part 0) at bar 5 on i."""
from dataclasses import replace
from fractions import Fraction

from common.domain import FormalPlan, HarmonicSlot, Note
from common.testing.dto_builders import a_entry_spec, a_episode_spec, a_grid, a_plan, a_slot
from weave.weave_complex import WeaveComplex, example_a
from weave.weave_walk_frame import Frame
from weave.weave_walk_frame_build import frame_for

F = Fraction
KEY: str = "Am"
# A minor's triads by scale degree: (numeral, root pc, chord pcs, raised natural pcs) -- V raises G to G#.
_TRIADS: dict[int, tuple] = {1: ("i", 9, {9, 0, 4}, set()), 2: ("ii", 11, {11, 2, 5}, set()), 3: ("III", 0, {0, 4, 7}, set()),
                             4: ("iv", 2, {2, 5, 9}, set()), 5: ("V", 4, {4, 8, 11}, {7}), 6: ("VI", 5, {5, 9, 0}, set()),
                             7: ("VII", 7, {7, 11, 2}, set())}
PROGRESSION: tuple[int, ...] = (1, 6, 4, 5)


def walk_slots(progression: tuple[int, ...] = PROGRESSION) -> tuple[HarmonicSlot, ...]:
    """Bar 1 on i, bar 2 on V, the episode's half bars on *progression*, then one bar on i and one on V -- after the
    episode's LAST half bar, whatever its length (a six-half-bar progression ends at bar 5, not bar 4)."""
    end: Fraction = F(2) + F(len(progression), 2)
    spans = [(F(0), F(1), 1), (F(1), F(2), 5)] + [(F(2) + F(i, 2), F(2) + F(i + 1, 2), d)
                                                  for i, d in enumerate(progression)] + [(end, end + 1, 1), (end + 1, end + 2, 5)]
    out = []
    for s, e, d in spans:
        num, root, chord, raised = _TRIADS[d]
        out.append(a_slot(start=s, end=e, local_key=KEY, numeral=num, root_pc=root, chord_pcs=frozenset(chord),
                          raised_natural_pcs=frozenset(raised), function="D" if d == 5 else "T"))
    return tuple(out)


def walk_plan(*, idiom: str = "sinfonias", progression: tuple[int, ...] = PROGRESSION) -> FormalPlan:
    ep = replace(a_episode_spec(start_bar=3, bars=2, from_key=KEY, to_key=KEY, harmonic_progression=progression,
                                register={0: (60, 84), 1: (52, 76), 2: (38, 64)}))
    plan = a_plan(voice_count=3, total_bars=6, entries=[a_entry_spec(bar=1, local_key=KEY, lead_voice=0),
                                                        a_entry_spec(bar=5, local_key=KEY, lead_voice=0)],
                  episodes=[ep], cadences=[], harmonic_grid=a_grid(slots=walk_slots(progression)))
    return replace(plan, episode_idiom=idiom)


def note(voice: int, pitch: int, onset: Fraction, duration: Fraction) -> Note:
    return Note(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=1, local_key=KEY)


def walk_context() -> list[Note]:
    """The woven bar before the episode (a V chord) and the next span's first bar (the entry on i)."""
    return [note(0, 71, F(1), F(1)), note(1, 68, F(1), F(1)), note(2, 52, F(1), F(1)),
            note(0, 69, F(4), F(1, 2)), note(1, 64, F(4), F(1, 2)), note(2, 45, F(4), F(1, 2))]


def walk_complex() -> WeaveComplex:
    return example_a()


def walk_frame(*, notes: list[Note] | None = None, plan: FormalPlan | None = None) -> Frame:
    return frame_for(plan=plan or walk_plan(), index=0, home=walk_complex(),
                     notes=walk_context() if notes is None else notes, spans=())
