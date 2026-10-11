"""Pass 1 of the walk by construction (design_fortspinnung.md S8.14.3, S8.14.9): the batch Viterbi (``weave_ep_walk``)
is EXACT -- on the synthetic episode (``tests.weave_walk_fixture``: bars 3-4, A minor) with Bach's figures cut to the
first three of each key so every walk can be enumerated, and every run node admitted at no cost (a stub of the sets):
- the scalar transition (``weave_ep_trans``) charges each walk exactly the whole-line preference count
  (``weave_ep_events.whole_line``, the lapped circles, the arrival into the aim);
- the batch's best-first walks come in the enumeration's sorted order, the best equal to its minimum.
Two frames: the foundation free at the episode's start, and free a quaver after its second half bar (a lead-in, the
first walking half bar closing its bar alone, Y5).
"""
from fractions import Fraction
from types import SimpleNamespace

import pytest

import weave.weave_ep_content as content_mod
from tests.weave_walk_fixture import note, walk_context, walk_frame
from weave.weave_ep_content import contents, walking
from weave.weave_ep_trans import add, arrival_pref, bar_code, first, step
from weave.weave_ep_walk import forward
from weave.weave_ep_walk_paths import paths
from weave.weave_walk_contour import circles
from weave.weave_ep_events import whole_line
from weave.weave_walk_somewhere import half_of
from weave.weave_walk_step import prev_bass

F = Fraction
_FIGURES: int = 3


class _Open:
    """Every bar admits its one node, clean and spaced, at no cost."""

    def __init__(self, fr, walked: frozenset = frozenset()) -> None:
        self.walked = walked
        self.bars = [SimpleNamespace(nodes=[0], le=[1]) for _ in range(fr.ep.bars)]
        self.fr = fr

    def of(self, c):
        return {self.fr.bar_index(n.onset): (1, 1, 1) for n in c.lead + c.notes if n.onset >= self.fr.start}

    def bound(self, bar, admit, clean):
        return 0

    def unspaced(self, admit, spaced):
        return 0


def _frames():
    late = [n for n in walk_context() if n.voice != 2] + [note(2, 52, F(1), F(1) + F(3, 8))]
    return [walk_frame(), walk_frame(notes=late)]


def _enumerate(fr, walked: frozenset = frozenset()):
    before = prev_bass(fr)
    pitch = before[-1].pitch
    ks = walking(fr)
    layers = [contents(fr, k, before, j == 0) for j, k in enumerate(ks)]
    out = []
    stack = [(first(fr, c, before, pitch), [c]) for c in layers[0]]
    while stack:
        got, path = stack.pop()
        if got is None:
            continue
        if len(path) == len(ks):
            out.append((got[0], path))
            continue
        for c in layers[len(path)]:
            if c.seat == path[-1].nxt:
                nxt = step(fr, path[-1], got[1], c, pitch, walked)
                stack.append((None if nxt is None else (add(got[0], nxt[0]), nxt[1]), path + [c]))
    return before, out


def _reference(fr, before, path) -> int:
    line = list(before[-1:]) + list(path[0].lead) + [n for c in path for n in c.notes]
    lapped = sum(sum(1 for j in circles([n.pitch for n in line]) if half_of(fr, line[j]) == c.k)
                 for p, c in zip(path, path[1:])
                 if fr.bar_index(fr.halves[p.k]) == fr.bar_index(fr.halves[c.k]) and p.offs == c.offs)
    return whole_line(fr, line) + lapped + arrival_pref(fr, path[-1])


@pytest.fixture(autouse=True)
def _few_figures(monkeypatch):
    real = content_mod.figures_for
    monkeypatch.setattr(content_mod, "figures_for", lambda fr, k, interval: real(fr, k, interval)[:_FIGURES])


@pytest.mark.parametrize("which", [0, 1])
def check_the_transitions_charge_the_whole_line_count(which: int) -> None:
    fr = _frames()[which]
    before, walks = _enumerate(fr)
    assert len(walks) > 20, f"the fixture must offer walks to compare, got {len(walks)}"
    for vec, path in walks:
        assert vec[1] == _reference(fr, before, path), [n.pitch for c in path for n in c.notes]


@pytest.mark.parametrize("which", [0, 1])
def check_the_batch_walks_come_in_the_enumerations_order(which: int) -> None:
    fr = _frames()[which]
    before, walks = _enumerate(fr)
    sets = _Open(fr)
    layers = forward(fr, sets, lambda c: 0, before, before[-1].pitch)
    got = []
    for vec, _path in paths(fr, sets, layers):
        got.append(vec)
        if len(got) == 40:
            break
    assert got == sorted(vec for vec, _path in walks)[:40]


def check_the_walks_memory_charges_a_bar_heard_before_in_both_forms() -> None:
    fr = _frames()[0]
    before, walks = _enumerate(fr)
    best = min(walks, key=lambda w: w[0])[1]
    heard = frozenset(bar_code([n.pitch for n in p.notes + c.notes]) for p, c in zip(best, best[1:])
                      if fr.bar_index(fr.halves[p.k]) == fr.bar_index(fr.halves[c.k]))
    assert heard, "the best walk holds full bars"
    _before, remembered = _enumerate(fr, heard)
    again = next(vec for vec, path in remembered if path == best)
    assert again[1] == min(walks)[0][1] + len(heard), "each remembered bar is one preference breach"
    sets = _Open(fr, heard)
    got = []
    for vec, _path in paths(fr, sets, forward(fr, sets, lambda c: 0, before, before[-1].pitch)):
        got.append(vec)
        if len(got) == 40:
            break
    assert got == sorted(vec for vec, _path in remembered)[:40]



def check_only_the_first_walking_half_bar_joins_the_note_before_the_walk() -> None:
    """The note before the walk joins its FIRST half bar only; a later half bar is joined to the one before it by the
    walk's DP (Fm/1011, Bb/1012 in capriccio_work: every later half bar's figures were refused for not joining a bass
    note half a dozen half bars back, and the episode admitted no walk). MUST-REJECT: the first half bar, after a
    note two octaves off, offers nothing that joins it."""
    from dataclasses import replace
    fr = walk_frame()
    before = prev_bass(fr)
    far = [replace(before[-1], pitch=before[-1].pitch + 24)]
    ks = walking(fr)
    later = ks[-1]
    assert contents(fr, later, far, False) == contents(fr, later, before, False) != []
    assert contents(fr, ks[0], before, True) and not contents(fr, ks[0], far, True)
