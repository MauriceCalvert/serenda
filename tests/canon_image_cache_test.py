"""The per-solve MINT CACHE (`canon_image_cache`, canon_breathing P3).

A cell's minted pitches depend on the cell, its contour offset, its voice and the local keys its
notes fall in -- never on the node. Only the onsets are the node's. These fixtures hold the cache
to exactly that claim: it must re-onset, and it must NOT merge two mints that differ in a key.
"""

from dataclasses import FrozenInstanceError
from fractions import Fraction

import pytest

from canon.canon_image_cache import cached, local_keys
from weave.weave_line import WeaveLine
from weave.weave_note import Placed

# A body end past every fixture note, so the cache's body-end trim leaves the readings whole.
_END: Fraction = Fraction(100)


def _line() -> WeaveLine:
    return WeaveLine(degrees=(1, 2, 3, 4), durations=(Fraction(1, 4),) * 4,
                     pitch_levels=(0, 1, 2, 3), name="S[0:4]")


def _padded() -> WeaveLine:
    """The SAME line under the same name, its link note a different length -- what
    `canon_span_domain.linked` produces when the span leaves different room. Keying the cache on the
    name served one of these the other's durations and composed a different canon."""
    line = _line()
    return WeaveLine(degrees=line.degrees, durations=line.durations[:-1] + (Fraction(1, 8),),
                     pitch_levels=line.pitch_levels, name=line.name)


def _placed(onsets) -> list[Placed]:
    return [Placed(pitch=60 + i, onset=o, duration=Fraction(1, 4), voice=1, degree=1 + i,
                   role="S", prov="fixture") for i, o in enumerate(onsets)]


def check_local_keys_reads_one_key_per_note_at_its_own_onset():
    """Each note is minted in the key sounding where IT falls, not where the cell starts -- a cell
    straddling a station boundary is the case the cache key exists for."""
    line = _line()
    keys = local_keys(cell=line, key_at=lambda o: "C" if o < Fraction(1, 2) else "G",
                      gen_base=Fraction(1, 4))
    assert keys == ("C", "G", "G", "G")
    assert len(keys) == len(line.degrees)


def check_the_mint_runs_once_and_the_notes_are_re_onset_per_node():
    """The cache's whole claim: two nodes offering the same cell at the same offset mint once, and
    the second reading is the first's notes shifted by that node's generator length."""
    store: dict = {}
    calls: list[int] = []

    def mint():
        calls.append(1)
        return _placed([Fraction(0), Fraction(1, 4)])

    first = cached(store=store, voice=1, cell=_line(), offsets=(0, 3), body_end=_END, keys=("C", "C"),
                   mint=mint, shift=Fraction(2))
    second = cached(store=store, voice=1, cell=_line(), offsets=(0, 3), body_end=_END, keys=("C", "C"),
                    mint=mint, shift=Fraction(5, 2))
    assert len(calls) == 1, "the same cell at the same offset was minted twice"
    assert [p.onset for p in first] == [Fraction(2), Fraction(9, 4)]
    assert [p.onset for p in second] == [Fraction(5, 2), Fraction(11, 4)]
    assert [p.pitch for p in first] == [p.pitch for p in second]     # only the onsets are the node's
    assert first is not second and first[0] is not second[0]         # never a shared mutable note


def check_a_difference_the_mint_depends_on_is_a_different_entry():
    """The rejection half (E007): voice, LINE, contour offset and the local KEYS all change the mint, so each
    must miss. A cache that merged any of them would sound one station's notes in another's -- and
    the last entry is the measured defect: two lines of one NAME whose durations differ, which is
    every link-padded candidate at two different span budgets."""
    base = dict(store={}, cell=_line(), keys=("C", "C"), shift=Fraction(0))
    minted: list[tuple] = []

    def mint_for(tag):
        def mint():
            minted.append(tag)
            return _placed([Fraction(0), Fraction(1, 4)])
        return mint

    cached(**base, voice=1, offsets=(0, 3), body_end=_END, mint=mint_for("base"))
    cached(**base, voice=2, offsets=(0, 3), body_end=_END, mint=mint_for("voice"))         # another image voice
    cached(**base, voice=1, offsets=(0, 4), body_end=_END, mint=mint_for("level"))         # another contour offset
    cached(**{**base, "keys": ("C", "G")}, voice=1, offsets=(0, 3), body_end=_END, mint=mint_for("keys"))
    cached(**{**base, "cell": _padded()}, voice=1, offsets=(0, 3), body_end=_END, mint=mint_for("cell"))
    assert minted == ["base", "voice", "level", "keys", "cell"]   # the padded line missed
    cached(**base, voice=1, offsets=(0, 3), body_end=_END, mint=mint_for("repeat"))        # the original, again
    assert "repeat" not in minted, "the repeat re-minted instead of hitting the entry it wrote"


def check_the_store_is_the_solves_own():
    """The cache lives on the solve context, so a fresh store mints afresh -- nothing leaks between
    two solves of different material (L017)."""
    calls: list[int] = []
    mint = lambda: (calls.append(1), _placed([Fraction(0)]))[1]      # noqa: E731 -- counting mint
    for store in ({}, {}):
        cached(store=store, voice=1, cell=_line(), offsets=(0, 0), body_end=_END, keys=("C",), mint=mint,
               shift=Fraction(0))
    assert len(calls) == 2


def check_a_cached_entry_is_immutable_across_readings():
    """`replace` on a frozen `Placed` builds a new note, so re-onsetting one node's reading can
    never move another's."""
    store: dict = {}
    args = dict(store=store, voice=1, cell=_line(), offsets=(0, 0), body_end=_END, keys=("C",))
    a = cached(**args, mint=lambda: _placed([Fraction(0)]), shift=Fraction(1))
    with pytest.raises(FrozenInstanceError):
        a[0].onset = Fraction(99)                                   # a note is frozen (L022)
    b = cached(**args, mint=lambda: _placed([Fraction(0)]), shift=Fraction(3))
    assert a[0].onset == Fraction(1) and b[0].onset == Fraction(3)
