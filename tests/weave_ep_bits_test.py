"""The bitsets of the walk by construction (design_fortspinnung.md S8.14.3, S8.14.9) against the laws they encode, on the
synthetic episode (``tests.weave_walk_fixture``: bars 3-4 of A minor, i VI | iv V, the landing on iv V):
- ``admit`` at a beat is the treatment law (``weave_walk_against._treated``) with the landing's resolutions (S8.14.11)
  for every node whose sounding notes have one spelling there, and never admits a node the law refuses under any
  spelling (the pessimistic edge, Y1);
- off the beat and unconstrained, ``admit`` refuses exactly the nodes whose resolution struck under the walk note is
  dissonant with it -- Bob's landing bars (sinfonia C 2 bar 67: F5 over E3 resolving to E5 over D3);
- a walk note sounding a raised natural refuses every node sounding that natural in its slot (R3, one mode a slot --
  Bob's fugue4 C 1 bar 15: G5 against G-sharp 3);
- the walk's literal repeat (``weave_ep_episode.walk_lawful``) refuses a half bar three times in a row and admits
  the same notes varied;
- the packed objective (``weave_ep_pack``) round-trips and refuses a term too wide for its field.
"""
from fractions import Fraction

import pytest

from tests.weave_walk_fixture import walk_frame
from weave.weave_ep_episode import walk_lawful
from weave.weave_ep_pack import pack, unpack
from weave.weave_ep_sets import episode_sets
from weave.weave_ep_sound import readings
from weave.weave_run_rank import RunMemory
from weave.weave_walk_against import _treated
from weave.weave_walk_seat import BassNote
from weave.weave_walk_step import prev_bass
from common.domain import Note

F = Fraction


def _beat_note(fr, p: int, t: Fraction) -> Note:
    return Note(pitch=p, onset=t, duration=fr.quaver, voice=fr.foundation, degree=1, local_key=fr.cx.key)


def _leapt(fr, node) -> list[Note]:
    """The node's notes, a landing's lander given a previous note a fourth above its first: the bitsets read that
    note as LEAPT INTO whatever the last run plays (pessimistic, Y1), so the scalar law is read the same way."""
    if node.spec is not None:
        return list(node.notes)
    first = min(node.notes, key=lambda n: n.onset)
    return [Note(pitch=first.pitch + 5, onset=first.onset - fr.beat, duration=fr.beat, voice=first.voice, degree=1,
                 local_key=fr.cx.key)] + list(node.notes)


@pytest.mark.parametrize("bar", [0, 1])
def check_admit_is_the_treatment_law_and_never_admits_what_it_refuses(bar: int) -> None:
    fr = walk_frame()
    sets = episode_sets(fr, RunMemory(), prev_bass(fr))
    bb = sets.bars[bar]
    lo = (fr.ep.start_bar - 1 + bar) * fr.bar
    exact = sound = 0
    for t in [lo + j * fr.beat for j in range(4)]:
        for p in range(40, 64):
            bits = bb.admit(t, p, True)
            for i, node in enumerate(bb.nodes[::7]):
                i *= 7
                read = readings(fr, node, [t])[t]
                lawful = _treated(fr, [_beat_note(fr, p, t)], 0, _leapt(fr, node)) and _resolved(read, p)
                single = all(len(res) <= 1 and (sound is None or len(sound) == 1) for sound, res in read)
                if single:
                    assert bool(bits >> i & 1) == lawful, (t, p, node.spec, node.cell)
                    exact += 1
                elif bits >> i & 1:
                    assert lawful, ("a pessimistic node admitted where the law refuses it", t, p, node.spec)
                    sound += 1
    assert exact > 1000, f"the fixture must exercise the law, read {exact}"


def _resolved(read, p: int) -> bool:
    return all(abs(q - p) % 12 in {0, 3, 4, 7, 8, 9} for _sound, res in read for q in res)


def check_off_the_beat_a_resolution_must_land_on_a_consonance() -> None:
    fr = walk_frame()
    bb = episode_sets(fr, RunMemory(), prev_bass(fr)).bars[1]
    lo = (fr.ep.start_bar) * fr.bar
    refused = 0
    for t in [lo + j * fr.quaver for j in range(8)]:
        for p in range(40, 64):
            bits = bb.admit(t, p, False)
            for i, node in enumerate(bb.nodes):
                want = _resolved(readings(fr, node, [t])[t], p)
                assert bool(bits >> i & 1) == want, (t, p, node.cell)
                refused += not want
    assert refused > 100, f"the fixture's landings must strike resolutions, refused {refused}"


def check_one_mode_a_slot() -> None:
    fr = walk_frame()
    sets = episode_sets(fr, RunMemory(), prev_bass(fr))
    bb = sets.bars[1]
    v = fr.slot(fr.halves[-1])
    assert 7 in v.raised_natural_pcs, "the fixture's last half bar is V of A minor, raising G"
    naturals = {i for i, n in enumerate(bb.nodes) if (v.start, 7) in n.naturals}
    assert naturals, "some landing sounds G natural over V"
    from weave.weave_ep_content import contents
    raised = [c for c in contents(fr, len(fr.halves) - 1, [], False) if any(n.pitch % 12 == 8 for n in c.notes)]
    assert raised, "some walk sounds G-sharp over V"
    for c in raised[:20]:
        admit = sets.of(c)[1][0]
        assert not any(admit >> i & 1 for i in naturals), [n.pitch for n in c.notes]


def _walk(pitches: list[int], at: Fraction) -> list[BassNote]:
    return [BassNote(i, p, at + i * F(1, 8), F(1, 8)) for i, p in enumerate(pitches)]


def check_a_half_bar_three_times_is_a_literal_repeat() -> None:
    fr = walk_frame()
    assert not walk_lawful(fr, _walk([45, 48, 52, 50] * 4, F(2)))


def check_the_same_notes_varied_are_no_repeat() -> None:
    fr = walk_frame()
    assert walk_lawful(fr, _walk([45, 48, 52, 50, 48, 52, 50, 45, 52, 50, 45, 48, 50, 45, 48, 52], F(2)))


def check_the_packed_objective_round_trips() -> None:
    terms = {"cost": 3, "prefs": 7, "kin": 2, "join": 31, "sustain": 88, "land_move": 5}
    got = unpack(pack(terms))
    assert {k: v for k, v in got.items() if v} == terms


def check_a_term_too_wide_for_its_field_is_refused() -> None:
    with pytest.raises(AssertionError, match="outside its packed field"):
        pack({"kin": 1 << 10})
