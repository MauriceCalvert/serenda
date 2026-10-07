"""A walking-bass EPISODE end to end (design_fortspinnung.md S8.13, S8.13.18): the run terms (harmony on every beat with
the R7 resolution rule and room for the walk, each a breach counted; the complement measure), the THINNED LANDING (one
run part rests, the entering part's idiom rest, the crotchet approach tone, never a parked half note), the composed
episode (a quaver walk throughout, every note the episode's, no HARD fault added, the memory refusing a literal
repeat), PLAN-EMPTY, and the splice into a woven surface with its record (only march notes replaced; their edits and
spelling rows leave; the walk's rows enter)."""
from dataclasses import replace
from fractions import Fraction
from itertools import islice

from common.domain_realisation import EditKind, EntryOwner, EpisodeOwner, MarchOwner, NoteEdit
from common.domain_realisation_entry import BlockSpelling, WovenRecord
from tests.weave_walk_fixture import KEY, note, walk_complex, walk_context, walk_frame, walk_plan
from weave.weave_alteration import sounded
from weave.weave_note import Placed, to_notes
from weave.weave_record import body_note
from weave.weave_run_admit import ROOM, complement, harmony_breaches, room_breaches
from weave.weave_run_landing import landings
from weave.weave_run_rank import RunMemory, literal
from weave.weave_run_runs import runs_for
from weave.weave_search_budget import SearchBudget
from weave.weave_walk_episode import compose_episode
from weave.weave_walk_faults import any_hard
from weave.weave_walk_fill import replaced_march, walk_episodes
from weave.weave_walk_laws import estimate, hard_ok
from weave.weave_walk_record import walked_record
from weave.weave_walk_seat import BassNote
from weave.weave_walk_step import unmoved

F = Fraction
Q = F(1, 8)
V_HALF = F(7, 2)        # the fixture's last half bar: V (E G# B)


# --- run admission ---------------------------------------------------------------------------------------------------

def check_harmony_admits_chord_tones_and_non_chord_tones_resolving_by_step() -> None:
    fr = walk_frame()
    assert harmony_breaches(fr, [note(0, 71, V_HALF, F(1, 2)), note(1, 68, V_HALF, F(1, 2))], V_HALF, F(4)) == 0
    assert harmony_breaches(fr, [note(0, 69, V_HALF, F(1, 4)), note(0, 68, V_HALF + F(1, 4), F(1, 4))], V_HALF, F(4)) == 0


def check_harmony_counts_a_non_chord_tone_left_by_leap_or_into_another() -> None:
    fr = walk_frame()
    assert harmony_breaches(fr, [note(0, 69, V_HALF, F(1, 4)), note(0, 64, V_HALF + F(1, 4), F(1, 4))], V_HALF, F(4)) == 1
    # A4 into G natural (no tone of V) and G on beat 4 itself: two beats broken
    assert harmony_breaches(fr, [note(0, 69, V_HALF, F(1, 4)), note(0, 67, V_HALF + F(1, 4), F(1, 4))], V_HALF, F(4)) == 2


def check_room_counts_every_run_note_under_a_tenth_above_the_foundation_floor() -> None:
    fr = walk_frame()
    floor = fr.cx.compass[fr.foundation][0] + ROOM
    assert room_breaches(fr, [note(1, floor - 1, F(2), Q), note(0, floor - 2, F(2), Q)]) == 2
    assert room_breaches(fr, [note(1, floor, F(2), Q), note(2, floor - 20, F(2), Q)]) == 0


def check_complement_measures_lockstep() -> None:
    fr = walk_frame()
    lockstep = [note(v, 70 - v, F(2) + i * Q, Q) for v in (0, 1) for i in range(4)]
    oblique = [note(0, 72, F(2), F(1, 2))] + [note(1, 64, F(2) + i * Q, Q) for i in range(4)]
    assert complement(fr, lockstep, F(2), F(5, 2)) == (0.0, 0.0)
    assert complement(fr, oblique, F(2), F(5, 2)) == (0.75, 0.75)


# --- the landing -----------------------------------------------------------------------------------------------------

def _landings(idiom: str) -> list[list[Placed]]:
    fr = walk_frame(plan=walk_plan(idiom=idiom))
    run = next(iter(runs_for(fr, 0, [], None, RunMemory(), dict(fr.last_pitch))))
    got = [placed for placed, _score in landings(fr, run, list(run.placed))]
    assert got, f"the fixture's first run admits no landing under the {idiom} idiom"
    return got


def check_the_landing_thins_one_run_part_rests_through_it() -> None:
    """His ruling (S8.13.17): one run part rests through the landing, the other lands."""
    for landing in _landings("sinfonias"):
        assert len({p.voice for p in landing}) == 1, landing


def check_the_entering_part_rests_first_and_the_lander_approaches_by_crotchet() -> None:
    landing = _landings("sinfonias")[0]
    assert landing and not [p for p in landing if p.voice == 0]          # part 0 enters next: it rests
    tone = [p for p in landing if p.voice == 1 and p.onset == F(15, 4)]
    assert len(tone) == 1 and tone[0].duration == F(1, 4) and tone[0].role == "landing"
    assert all(p.duration <= F(1, 4) for p in landing)                  # never a parked half note


def check_an_episode_rest_never_lands_the_entering_part() -> None:
    assert not [p for landing in _landings("wtc4") for p in landing if p.voice == 0]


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
    assert "score" in fill.trace and fill.score[0] >= 0 and fill.score[1] >= 0


def check_the_memory_refuses_a_literal_repeat() -> None:
    fr = walk_frame()
    first = compose_episode(fr, RunMemory())
    assert first is not None and len(first.memory.literal) == 1
    (played,) = first.memory.literal
    again = [run for run in islice(runs_for(fr, 0, [], None, first.memory, dict(fr.last_pitch)), 200)]
    assert again and all(literal(fr, run.spec) != played for run in again)


def check_an_episode_the_old_laws_emptied_returns_its_best_walk() -> None:
    """His ruling (S8.13.17): the progression whose landing the old harmony law refused now walks, its breaches costed."""
    assert compose_episode(walk_frame(plan=walk_plan(progression=(1, 4, 7, 3))), RunMemory()) is not None


def check_an_episode_with_no_complete_walk_inside_the_budget_is_plan_empty() -> None:
    assert compose_episode(walk_frame(), RunMemory(), SearchBudget(nodes=0)) is None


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


# --- the lead-in and the spelling (S8.13.15) ----------------------------------------------------------------------------

def _run(voice: int, pitch: int, onset: Fraction, duration: Fraction) -> Placed:
    return Placed(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=1, role="CS1", prov="", local_key=KEY)


def check_a_lead_in_is_new_material_and_its_octaves_are_costed() -> None:
    fr = walk_frame()
    uppers = [note(0, 76, F(2), Q), note(0, 74, F(2) + Q, Q), note(1, 60, F(2), F(1, 4))]   # E5 D5 over C4
    lead = [BassNote(18, 52, F(2), Q), BassNote(17, 50, F(2) + Q, Q)]        # E3 D3 under E5 D5: octaves
    seat = [BassNote(16, 48, F(9, 4), Q), BassNote(18, 52, F(9, 4) + Q, Q)]  # C3 E3 (A minor positions)
    clean = [BassNote(18, 52, F(2), Q), BassNote(19, 53, F(2) + Q, Q)]       # E3 F3 under E5 D5: no octaves
    assert hard_ok(fr, [], lead + seat, uppers)                              # octaves cost, never refuse
    assert estimate(fr, [], lead + seat, uppers) > estimate(fr, [], clean + seat, uppers)   # the lead-in read as new


def check_the_spelling_may_move_no_note_of_the_walk_or_the_runs() -> None:
    fr = walk_frame()
    runs = [_run(0, 67, F(7, 2), F(1, 4))]                                  # G4 drawn in the V slot: sounds G#4
    alone = to_notes(sounded(block=runs, grid=fr.plan.harmonic_grid), KEY)
    assert alone[0].pitch == 68
    assert unmoved(fr, runs, [BassNote(3, 40, F(7, 2), Q)], alone)           # E2 under it: nothing moves
    assert not unmoved(fr, runs, [BassNote(5, 43, F(7, 2), Q)], alone)       # a natural G2 the slot raises: re-spelled
    moved = [replace(alone[0], pitch=67)]                                    # runs that sounded G4 alone, G#4 with the walk
    assert not unmoved(fr, runs, [BassNote(3, 40, F(7, 2), Q)], moved)
