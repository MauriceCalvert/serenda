"""A walking-bass EPISODE end to end, by construction (design_fortspinnung.md S8.14; the texture S8.13): R7 read inside a
node and its last beat left to the next node, the complement measure; the THINNED LANDING (one run part rests, the
entering part's idiom rest, the crotchet approach tone, never a parked half note); the composed episode (a quaver walk
throughout, every note the episode's, no HARD fault added, the memory refusing a literal repeat); and the splice into
a woven surface with its record (only march notes replaced; their edits and spelling rows leave; the walk's rows
enter)."""
from dataclasses import replace
from fractions import Fraction

from common.domain_realisation import EditKind, EntryOwner, EpisodeOwner, MarchOwner, NoteEdit
from common.domain_realisation_entry import BlockSpelling, WovenRecord
from tests.weave_walk_fixture import KEY, note, walk_complex, walk_context, walk_frame, walk_plan
from weave.weave_alteration import sounded
from weave.weave_ep_episode import compose_episode
from weave.weave_ep_land import landing_nodes
from weave.weave_ep_nodes import run_nodes
from weave.weave_note import Placed, to_notes
from weave.weave_record import body_note
from weave.weave_run_admit import complement, harmony_inside
from weave.weave_run_rank import RunMemory, literal
from weave.weave_walk_faults import any_hard
from weave.weave_walk_fill import replaced_march, walk_episodes
from weave.weave_walk_record import walked_record
from weave.weave_walk_seat import BassNote
from weave.weave_walk_step import unmoved

F = Fraction
Q = F(1, 8)
V_HALF = F(7, 2)        # the fixture's last half bar: V (E G# B)


# --- R7 and the complement -------------------------------------------------------------------------------------------

def check_r7_admits_chord_tones_and_non_chord_tones_resolving_by_step() -> None:
    fr = walk_frame()
    assert harmony_inside(fr, [note(0, 71, V_HALF, F(1, 2)), note(1, 68, V_HALF, F(1, 2))], V_HALF, F(4))[0] == 0
    inside = [note(0, 69, V_HALF, F(1, 4)), note(0, 68, V_HALF + F(1, 4), F(1, 4))]
    assert harmony_inside(fr, inside, V_HALF, F(4))[0] == 0


def check_r7_counts_a_leap_away_and_leaves_a_line_end_to_the_next_node() -> None:
    fr = walk_frame()
    assert harmony_inside(fr, [note(0, 69, V_HALF, F(1, 4)), note(0, 64, V_HALF + F(1, 4), F(1, 4))], V_HALF, F(4))[0] == 1
    count, open_beats = harmony_inside(fr, [note(0, 64, V_HALF, F(1, 4)), note(0, 67, V_HALF + F(1, 4), F(1, 4))],
                                       V_HALF, F(4))
    assert count == 0 and [t for _v, t, _n in open_beats] == [V_HALF + F(1, 4)]     # G on beat 4: the next node's


def check_complement_measures_lockstep() -> None:
    fr = walk_frame()
    lockstep = [note(v, 70 - v, F(2) + i * Q, Q) for v in (0, 1) for i in range(4)]
    oblique = [note(0, 72, F(2), F(1, 2))] + [note(1, 64, F(2) + i * Q, Q) for i in range(4)]
    assert complement(fr, lockstep, F(2), F(5, 2)) == (0.0, 0.0)
    assert complement(fr, oblique, F(2), F(5, 2)) == (0.75, 0.75)


# --- the landing -----------------------------------------------------------------------------------------------------

def _landings(idiom: str):
    got = landing_nodes(walk_frame(plan=walk_plan(idiom=idiom)))
    assert got, f"the fixture admits no landing under the {idiom} idiom"
    return got


def check_the_landing_thins_one_run_part_rests_through_it() -> None:
    """His ruling (S8.13.17): one run part rests through the landing, the other lands."""
    for node in _landings("sinfonias"):
        assert len({p.voice for p in node.placed}) == 1, node.cell


def check_the_entering_part_lands_last_and_the_lander_approaches_by_crotchet() -> None:
    nodes = _landings("sinfonias")
    assert nodes[0].cell[0] == 1                                          # part 0 enters next: the other lands first
    for node in nodes:
        if node.cell[0] != 1:
            continue
        tone = [p for p in node.placed if p.onset == F(15, 4)]
        assert len(tone) == 1 and tone[0].duration == F(1, 4) and tone[0].role == "landing"
        assert all(p.duration <= F(1, 4) for p in node.placed)            # never a parked half note


def check_an_episode_rest_never_lands_the_entering_part() -> None:
    assert not [n for n in _landings("wtc4") if n.cell[0] == 0]


# --- the episode -----------------------------------------------------------------------------------------------------

def check_the_episode_walks_quavers_under_two_run_parts_adding_no_hard_fault() -> None:
    fr = walk_frame()
    fill = compose_episode(fr, RunMemory())
    assert fill is not None
    walk = sorted((p for p in fill.sounded if p.voice == fr.foundation), key=lambda p: p.onset)
    assert [p.onset for p in walk] == [F(2) + i * Q for i in range(16)] and all(p.duration == Q for p in walk)
    assert {p.voice for p in fill.sounded} == {0, 1, 2} and all(p.owner == EpisodeOwner(index=0) for p in fill.sounded)
    assert not any_hard(fr.reader.added(to_notes(list(fill.sounded), KEY), list(fr.before) + list(fr.after)))
    assert {p.voice for p in fill.drawn} == {0, 1, 2} and fill.trace.startswith("walk episode bar 3 x2")
    assert "by construction" in fill.trace and fill.score[0] >= 0 and fill.score[1] >= 0


def check_the_memory_refuses_a_literal_repeat() -> None:
    fr = walk_frame()
    first = compose_episode(fr, RunMemory())
    assert first is not None and len(first.memory.literal) == 1 and first.memory.walked
    (played,) = first.memory.literal
    again = run_nodes(fr, 0, first.memory)
    assert again and all(literal(fr, n.spec) != played for n in again)


def check_an_episode_the_old_laws_emptied_composes() -> None:
    """His ruling (S8.13.17): the progression whose landing the old harmony law refused now walks, its breaches costed."""
    assert compose_episode(walk_frame(plan=walk_plan(progression=(1, 4, 7, 3))), RunMemory()) is not None


# --- the splice and the record ---------------------------------------------------------------------------------------

def _placed(n, owner) -> Placed:
    return Placed(pitch=n.pitch, onset=n.onset, duration=n.duration, voice=n.voice, degree=1, role="x", prov="",
                  local_key=KEY, owner=owner)


def _surface() -> list[Placed]:
    march = [_placed(note(v, 64 - 12 * v, F(2) + i * F(1, 4), F(1, 4)), MarchOwner(onset=F(2))) for v in (0, 1, 2)
             for i in range(8)]
    return sorted([_placed(n, EntryOwner(bar=2 if n.onset < 2 else 5)) for n in walk_context()] + march,
                  key=lambda p: (p.onset, p.voice, p.pitch))


def check_only_march_notes_inside_the_episode_are_replaced() -> None:
    window = (F(2), F(4))
    assert replaced_march(_surface()[0], (F(0), F(9))) is False                   # an entry's note is never replaced
    assert all(replaced_march(p, window) == isinstance(p.owner, MarchOwner) for p in _surface())


def check_the_walked_surface_and_its_record() -> None:
    plan, surface = walk_plan(), _surface()
    fill = walk_episodes(cx=walk_complex(), plan=plan, surface=surface, spans=())
    assert fill is not None and not [p for p in fill.surface if isinstance(p.owner, MarchOwner)]
    assert {(p.voice, p.onset) for p in surface if isinstance(p.owner, MarchOwner)} == fill.replaced
    gone, kept = surface[3], next(p for p in surface if p.onset == F(1))
    record = WovenRecord(entries=(), stamps=(), episodes=(), body=tuple(body_note(p) for p in surface),
                         edits=(NoteEdit(gone.voice, gone.onset, EditKind.CLIP, (gone.pitch, F(1, 4)), (gone.pitch, Q)),
                                NoteEdit(kept.voice, kept.onset, EditKind.CLIP, (kept.pitch, F(2)), (kept.pitch, F(1)))),
                         spellings=(BlockSpelling(start=F(1), end=F(4), pre=(body_note(kept), body_note(gone))),))
    out = walked_record(record, fill, plan, F(1))
    assert [e.onset for e in out.edits] == [kept.onset]
    assert out.spellings[0].pre == (body_note(kept),) and len(out.spellings) == 2
    assert out.body == tuple(body_note(p) for p in fill.surface) and out.episodes[0].start == F(2)


def check_the_fault_reader_reports_what_a_block_adds() -> None:
    fr = walk_frame()
    octaves = [note(0, 69, F(2), F(1, 4)), note(0, 71, F(9, 4), F(1, 4)), note(2, 45, F(2), F(1, 4)),
               note(2, 47, F(9, 4), F(1, 4))]
    assert any("parallel" in fault[0] for fault in fr.reader.added(octaves, list(fr.before)))
    assert not fr.reader.added([], list(fr.before))


# --- the spelling (R3) -----------------------------------------------------------------------------------------------

def _run(voice: int, pitch: int, onset: Fraction, duration: Fraction) -> Placed:
    return Placed(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=1, role="CS1", prov="", local_key=KEY)


def check_the_spelling_may_move_no_note_of_the_walk_or_the_runs() -> None:
    fr = walk_frame()
    runs = [_run(0, 67, F(7, 2), F(1, 4))]                                  # G4 drawn in the V slot: sounds G#4
    alone = to_notes(sounded(block=runs, grid=fr.plan.harmonic_grid), KEY)
    assert alone[0].pitch == 68
    assert unmoved(fr, runs, [BassNote(3, 40, F(7, 2), Q)], alone)           # E2 under it: nothing moves
    assert not unmoved(fr, runs, [BassNote(5, 43, F(7, 2), Q)], alone)       # a natural G2 the slot raises: re-spelled
    moved = [replace(alone[0], pitch=67)]                                    # runs that sounded G4 alone, G#4 with the walk
    assert not unmoved(fr, runs, [BassNote(3, 40, F(7, 2), Q)], moved)
