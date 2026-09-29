"""Guards for the dep-b weave realizer (design docs/Tier3_Design/nvoice_weave_realizer.md).

The realizer weaves a certified triple into a directed 3-voice piece by certification transport.
These tests pin the machinery (line transport, placement parity, the gate as authority), the
tables (orbit, transposition, sequence models), and the whole pipeline against the mined weave
grammar -- and, crucially, distinguish the WOVEN output from the BLOCK foil the method must not
collapse to (E004's negative-musical fixture: a checker view is a floor, the grammar is the goal).

REJECT halves (a checker that never rejects proves nothing, laws.md E007):
  * check_gate_rejects_parallel_octaves -- the gate must flag planted consecutive octaves;
  * check_bad_line_is_rejected -- a degree/pitch-level mismatch must throw at construction;
  * check_block_foil_is_dead -- the BLOCK (fixed roles, no breath) must measure dead where the
    woven output measures alive (rest, rotation, dovetail).
"""
import json
from fractions import Fraction
from pathlib import Path

import pytest

from checker.audition_gate import error_faults
from functools import partial

from checker import piece_checker
from checker.pair_scope import PAIR_DEFAULT
# The checker on the scoring-free pair input (checker.pair_scope): these fixtures carry no scoring. Aliased:
# pytest collects check_* names.
run_piece_check = partial(piece_checker.check_piece, pairs=PAIR_DEFAULT)
from common.constants import FULL_MIDI_RANGE
from weave.weave_complex import example_a, example_b, example_c
from weave.weave_entry import entry_notes, transposition_levels
from weave.weave_episode import sequence_models
from weave.weave_march import episode_notes
from weave.weave_example_a import example_a_woven
from weave.weave_example_b import example_b_woven
from weave.weave_example_c import example_c_woven
from weave.weave_frame import Clip, Frame, Statement, Tone, realize_frame, resolve_line
from weave.weave_gate import gate_faults, is_clean
from weave.weave_line import WeaveLine, inverted, sliced, transposed
from weave.weave_measure import measure
from weave.weave_note import Placed, surface_sorted, to_notes
from weave.weave_place import realize_line, realized_midis, seat_octave_for
from weave.weave_plan import compose_and_gate
from weave.weave_rest_pass import grammar_rest_pass

_CX = example_a()
_UNBOUNDED = dict.fromkeys((0, 1, 2), FULL_MIDI_RANGE)


def _notes(placed):
    return to_notes(surface_sorted(placed), _CX.key)


# --- line transport (technical: positive + negative) ------------------------------------

def check_transposed_preserves_the_diatonic_invariant():
    line = _CX.lines[0]
    for level in (-3, -1, 2, 4):
        moved = transposed(line, level)  # __post_init__ re-asserts the invariant, so this is the check
        assert len(moved.degrees) == len(line.degrees)


def check_sliced_rebases_pitch_levels_to_zero():
    cell = sliced(_CX.lines[0], 3, 8)
    assert cell.pitch_levels[0] == 0
    assert len(cell.degrees) == 5


def check_bad_line_is_rejected():
    with pytest.raises(AssertionError):
        WeaveLine((1, 2, 3), (Fraction(1, 4),) * 3, (0, 3, 5), "bad")  # pl disagrees with degree mod 7


# --- placement (technical: parity with the corpus realiser) -----------------------------

def check_placement_matches_realise_statement_voices():
    from theory.harmony_realise import realise_statement_voices
    line = _CX.lines[0]
    mine = realize_line(line=line, key=_CX.key, seat_octave=4, level=0, voice=0,
                        onset=Fraction(0), role="S", prov="p")
    theirs = realise_statement_voices(
        voices=[(list(line.degrees), list(line.durations), list(line.pitch_levels), 4)],
        key=_CX.key, metre=_CX.metre)
    assert [(p.onset, p.pitch) for p in mine] == [(n.onset, n.pitch) for n in theirs]


def check_seat_keeps_the_line_in_band():
    line = _CX.lines[2]
    seat = seat_octave_for(line=line, key=_CX.key, level=0, band=_CX.bands[2], centre=_CX.centres[2])
    midis = realized_midis(line, _CX.key, seat, 0)
    assert _CX.bands[2][0] <= min(midis) and max(midis) <= _CX.bands[2][1]


# --- the gate as authority (checker: positive + REJECT) ---------------------------------

def check_gate_passes_the_certified_home_order():
    placed = entry_notes(cx=_CX, order=(0, 1, 2), level=0, onset=Fraction(0), prov="home")
    assert is_clean(notes=_notes(placed), metre=_CX.metre, compass=_UNBOUNDED)


def check_gate_rejects_parallel_octaves():
    # two voices rising in lock-step octaves -- textbook consecutive perfects the gate must flag.
    planted = [
        Placed(pitch=60, onset=Fraction(0), duration=Fraction(1, 4), voice=0, degree=1, role="x", prov="a"),
        Placed(pitch=62, onset=Fraction(1, 4), duration=Fraction(1, 4), voice=0, degree=2, role="x", prov="b"),
        Placed(pitch=48, onset=Fraction(0), duration=Fraction(1, 4), voice=1, degree=1, role="y", prov="c"),
        Placed(pitch=50, onset=Fraction(1, 4), duration=Fraction(1, 4), voice=1, degree=2, role="y", prov="d"),
    ]
    faults = gate_faults(notes=_notes(planted), metre=_CX.metre, compass=_UNBOUNDED)
    assert any(f.kind == "parallel_perfect" for f in faults)


# --- tables (positive) ------------------------------------------------------------------

def check_orbit_is_fully_clean_under_the_certified_seating():
    # The calibration premise: under the certifier's per-clef stack seating every register
    # ordering of the complex is counterpoint-clean (the complex is fully octave-invertible).
    from itertools import permutations
    from weave.weave_place import place_stack
    clean = [o for o in permutations((0, 1, 2))
             if is_clean(notes=_notes(place_stack(lines=_CX.lines, order=o, level=0, key=_CX.key,
                                                  metre=_CX.metre, onset=Fraction(0), prov="o",
                                                  roles=_CX.roles)),
                         metre=_CX.metre, compass=_UNBOUNDED)]
    assert len(clean) == 6


def check_home_order_deploys_clean_per_line():
    # The realizer seats each voice on its own (not as a rigid stack), so it draws only the
    # orderings that also survive the deployed per-line seating -- the home order among them.
    placed = entry_notes(cx=_CX, order=(0, 1, 2), level=0, onset=Fraction(0), prov="home")
    assert is_clean(notes=_notes(placed), metre=_CX.metre, compass=_UNBOUNDED)


def check_transposition_table_and_sequence_models_are_nonempty():
    assert transposition_levels(_CX)  # stations exist (Step-0 admission)
    models = sequence_models(_CX, copies=3)
    assert any(m[2] == -1 for m in models) and any(m[2] == 1 for m in models)  # episodes exist both ways


# --- episode (musical: a dwell weaves clean) --------------------------------------------

def check_episode_weaves_all_three_voices_clean():
    model = next(m for m in sequence_models(_CX, copies=3) if m[2] == -1)
    ep = episode_notes(cx=_CX, model=model, weave_voices=(0, 2), dwell_voice=1,
                       onset=Fraction(0), copies=3, prov="ep")
    assert ep is not None  # every copy holds a lawful dwell (weave_dwell; weave_dwell_law_test.py)
    assert is_clean(notes=_notes(ep), metre=_CX.metre, compass=_UNBOUNDED)
    assert {p.voice for p in ep} == {0, 1, 2}  # the dwell voice sounds too


# --- the whole pipeline (musical: positive + REJECT-the-block) --------------------------

def _block_foil():
    """The BLOCK: the home order sounded continuously in fixed voices, every bar, no breath."""
    out = []
    for b in range(4):
        out += entry_notes(cx=_CX, order=(0, 1, 2), level=0, onset=Fraction(b), prov=f"blk{b}")
    return surface_sorted(out)


def check_an_entry_sounds_its_lines_own_onset_grid_verbatim():
    """The woven emission contract (finding #0501): one note per kept line note, at the line's own
    cumulative onsets, with the line's own duration. A breath rests notes off an END and does not
    move the rest; a displacement shifts the WHOLE voice by its delta and breathes the overhang.
    REJECT half: a line repeating a pitch must still sound TWO attacks -- nothing in the weave
    merges a repeat into one longer note."""
    repeated = WeaveLine((1, 1, 1, 2), (Fraction(1, 16),) * 3 + (Fraction(13, 16),),
                         (0, 0, 0, 1), "R")
    placed = realize_line(line=repeated, key="C", seat_octave=5, level=0, voice=0,
                          onset=Fraction(0), role="R", prov="p")
    assert [p.onset for p in placed] == [Fraction(0), Fraction(1, 16), Fraction(1, 8),
                                         Fraction(3, 16)]
    assert [p.duration for p in placed] == list(repeated.durations)
    assert len({p.pitch for p in placed[:3]}) == 1, [p.pitch for p in placed[:3]]

    line = _CX.lines[0]
    grid = [sum(line.durations[:i], Fraction(0)) for i in range(len(line.degrees))]
    plain = [p for p in entry_notes(cx=_CX, order=(0, 1, 2), level=0, onset=Fraction(0), prov="e")
             if p.voice == 0]
    assert [p.onset for p in plain] == grid
    assert [p.duration for p in plain] == list(line.durations)

    breathed = [p for p in entry_notes(cx=_CX, order=(0, 1, 2), level=0, onset=Fraction(0),
                                       prov="e", breaths={0: (1, 0)}) if p.voice == 0]
    assert [p.onset for p in breathed] == grid[1:]

    delta = Fraction(1, 4)
    moved = [p for p in entry_notes(cx=_CX, order=(0, 1, 2), level=0, onset=Fraction(0), prov="e",
                                    displace={0: delta}) if p.voice == 0]
    assert [p.onset for p in moved] == [g + delta for g in grid[:len(moved)]]
    assert max(p.off for p in moved) <= line.total


def check_the_subject_voice_is_never_dovetailed():
    """`weaver_key.entry_breaths` states it -- "the subject voice is never breathed: it must sing
    whole" -- and the DISPLACEMENT path must obey it too, because a displaced voice breathes at the
    bar. REJECT half: the table's shifts on the lead voice are live candidates the filter must drop,
    and a 3/4 shift really does truncate the subject."""
    from weave.weave_displace import displacements
    from weave.weave_line import breathe_tail
    from weave.weaver_station import _seat_candidates
    lead = 1
    assert any(v == lead for v, _ in displacements(_CX)), displacements(_CX)   # fixture is live
    assert breathe_tail(_CX.lines[0], Fraction(3, 4)) > 0                      # and it truncates
    offered = {v for _, d in _seat_candidates(_CX, lead, 0) if d for v in d}
    assert offered and lead not in offered, offered


def check_the_rest_pass_only_shortens_and_never_merges():
    """Step 4 grades cell lengths by clipping a TAIL. It may not drop a note, move an onset or
    merge two attacks -- the other half of the #0501 contract."""
    raw = compose_and_gate(_CX)
    graded = grammar_rest_pass(cx=_CX, placed=raw)
    before = {(p.voice, p.onset): p.duration for p in raw}
    after = {(p.voice, p.onset): p.duration for p in graded}
    assert set(before) == set(after), set(before) ^ set(after)
    assert all(after[k] <= before[k] for k in before)
    assert any(after[k] < before[k] for k in before), "the fixture is dead: nothing was clipped"


def check_woven_surface_is_hard_fault_clean():
    placed = grammar_rest_pass(cx=_CX, placed=compose_and_gate(_CX))
    assert is_clean(notes=_notes(placed), metre=_CX.metre, compass=_CX.compass)


def check_woven_is_alive_where_the_block_is_dead():
    woven = grammar_rest_pass(cx=_CX, placed=compose_and_gate(_CX))
    wm = measure(woven, _CX.metre, 3)
    bm = measure(_block_foil(), _CX.metre, 3)
    # the block: no voice ever rests, and the subject never leaves the top voice.
    assert all(v == 0.0 for v in bm["rest_pct"].values())
    assert set(s for s in bm["subject_bearer_timeline"] if s is not None) == {0}
    # the woven: every voice breathes, and the subject rotates through more than one voice.
    assert all(v > 0.0 for v in wm["rest_pct"].values())
    assert len({s for s in wm["subject_bearer_timeline"] if s is not None}) >= 2


def check_woven_carries_the_mined_grammar_bands():
    woven = grammar_rest_pass(cx=_CX, placed=compose_and_gate(_CX))
    m = measure(woven, _CX.metre, 3)
    # cells register-graded, bass shortest; the inner is the support that holds most.
    assert m["cell_beats_median"][2] < m["cell_beats_median"][0]
    hold = m["hold_share_pct"]
    assert hold[1] == max(hold.values())
    # a real 16th-grid dovetail (not a quarter-beat block), and distinct per-line apexes.
    assert m["dovetail_all_attack_pct"] < 25.0
    assert len(set(m["apex_midi"].values())) == 3


# --- the frame-driven planner: reproduction path (determinism, resolver, gate, clips) ----------
# The Example-A/B/C frames realise NOTE-FOR-NOTE to the demonstrated weave -- that fidelity is a
# development acceptance check against the prototype, not a committed test: E008 forbids golden
# files / byte-identity guards. What is pinned here are the PROPERTIES the reproduction rests on:
# determinism (A005), a well-formed monophonic surface, the audition gate (E010, error-severity),
# the line resolver, and the clip mechanics -- each with a REJECT half (E007).

_WOVEN: tuple = (
    (example_a_woven, example_a, {0, 1, 2}),
    (example_b_woven, example_b, {0, 1, 2, 3}),
    (example_c_woven, example_c, {0, 1, 2}),
)


def _surface_key(placed):
    return [(p.onset, p.voice, p.pitch, p.duration) for p in placed]


def check_frame_realisation_is_deterministic():
    # A005 within-run determinism: the same frame realises to the identical surface every run
    # (reproducibility, not comparison-with-past -- explicitly allowed by E008).
    for woven, _cx, _voices in _WOVEN:
        assert _surface_key(woven()) == _surface_key(woven())


def check_each_woven_surface_is_monophonic_over_its_voices():
    # realize_frame runs surface_sorted, which throws on a within-voice overlap or non-positive
    # duration; reaching here means every reference frame realises a well-formed surface.
    for woven, _cx, voices in _WOVEN:
        placed = woven()
        assert {p.voice for p in placed} == voices
        assert all(p.duration > 0 for p in placed)
        assert max(p.onset for p in placed) > Fraction(1)  # a multi-bar piece, not a fragment


def check_woven_reference_frames_are_audition_fit():
    # The realised reference pieces carry ZERO E010 error-severity faults -- the actual audition
    # gate. (PAIR_GATE_HARD_KINDS is the stricter SOURCE-COMPLEX certifier and is not the gate a
    # realised multi-section piece auditions under: it flags idiomatic stretto crossings/unisons
    # that D012 demotes to warnings, and cadence-scoped rules it cannot place.)
    for woven, cx_of, _voices in _WOVEN:
        cx = cx_of()
        faults = run_piece_check(to_notes(woven(), cx.key), cx.metre, voice_ranges=cx.compass)
        assert error_faults(faults=faults) == []


def check_resolver_reads_base_slice_and_inversion():
    cxa = example_a()
    assert resolve_line(cxa, "S") is cxa.lines[0]
    assert resolve_line(cxa, "CS1") is cxa.lines[1]
    cell = resolve_line(cxa, "S[3:8]")  # a slice, pitch-levels re-based to 0
    assert cell.degrees == cxa.lines[0].degrees[3:8] and cell.pitch_levels[0] == 0
    cxb = example_b()
    assert resolve_line(cxb, "Sinv4").degrees == inverted(cxb.lines[0], 4).degrees  # the mirror


def check_resolver_rejects_an_unknown_line():
    with pytest.raises(AssertionError):
        resolve_line(example_a(), "ZZ")


def check_clip_shortens_only_its_target():
    cx = example_a()
    ops = (Statement(voice=0, line="S", level=0, seat_octave=3, onset=Fraction(0)),)
    plain = realize_frame(cx=cx, frame=Frame(ops=ops))
    first = min(plain, key=lambda p: (p.onset, p.voice))
    shorter = first.duration - Fraction(1, 16)
    got = realize_frame(cx=cx, frame=Frame(
        ops=ops, clips=(Clip(voice=first.voice, onset=first.onset, duration=shorter),)))
    hit = next(p for p in got if (p.voice, p.onset) == (first.voice, first.onset))
    assert hit.duration == shorter
    assert sum(p.duration for p in got) == sum(p.duration for p in plain) - Fraction(1, 16)


def check_clip_that_hits_no_note_is_rejected():
    cx = example_a()
    ops = (Statement(voice=0, line="S", level=0, seat_octave=3, onset=Fraction(0)),)
    with pytest.raises(AssertionError):
        realize_frame(cx=cx, frame=Frame(
            ops=ops, clips=(Clip(voice=0, onset=Fraction(999), duration=Fraction(1, 16)),)))


def check_frame_rejects_a_bad_tone_letter():
    with pytest.raises(AssertionError):
        realize_frame(cx=example_a(), frame=Frame(
            ops=(Tone(voice=0, onset=Fraction(0), duration=Fraction(1, 4), letter=9, octave=4),)))


# --- the reproduction GUARANTEE (E008 exception, operator ruling 2026-08-30) --------------------
# The operator ruled the port MUST reproduce the demonstrated Example A/B/C note-for-note ("byte-
# identical or it sounds like a problem"), making that fidelity a committed guarantee of the engine.
# That needs the ONE byte-identity check E008 otherwise bars from the suite. The exception is narrow
# and NAMED: the reference is the VENDORED PROTOTYPE demonstration (`tools/weave_prototype/
# out_woven_{A,B,C}.json`) -- the accepted SPEC of this port, a fixed external artefact, NOT an
# evolving serenda render -- so E008's "judged fresh, what was great yesterday can be poor today"
# does not reach it. It guards a port's fidelity to what it must reproduce, nothing about musical
# quality, and is the only golden compare in the suite (laws.md E008 records the carve-out).

_PROTOTYPE: Path = Path(__file__).resolve().parents[1] / "tools" / "weave_prototype"


def _demonstrated(tag: str) -> list[tuple]:
    data = json.loads((_PROTOTYPE / f"out_woven_{tag}.json").read_text(encoding="utf-8"))
    # each note record is [onset, duration, spelled-name, midi, voice, provenance]
    return sorted((r[0], r[4], r[3], r[1]) for r in data["notes"])  # (onset, voice, midi, dur)


def _realised(placed) -> list[tuple]:
    return sorted((str(p.onset), p.voice, p.pitch, str(p.duration)) for p in placed)


def check_frames_reproduce_the_demonstration_note_for_note():
    # E008 EXCEPTION (see the block above): the operator-ruled reproduction guarantee -- realising
    # each frame must equal the vendored demonstration note-for-note (pitch AND duration).
    for tag, woven in (("A", example_a_woven), ("B", example_b_woven), ("C", example_c_woven)):
        assert _realised(woven()) == _demonstrated(tag), f"Example {tag} drifted from the demonstration"
