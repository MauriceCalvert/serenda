"""P1, the open-string pedal partner of the literal-repeat HARD gate (`checker.repetition_pedal`, D019):
every must-accept and must-reject of `docs/Tier3_Design/violin_prelude.md` S11.8, on literal notes
(`tests/repetition_pedal_fixtures.py`; the DB is never read).

E007: every accepted fixture that is a loop TODAY is also shown refused with P1 withheld -- so the test
proves P1 is what accepts it -- and every refused one ships beside the accepted twin it differs from by
one thing (the string, the viola, a held bar). The open strings are the instruments' own
(`data/instruments/<name>.yaml` through the scoring), never a literal here.

The checker's own path is exercised: `_check_literal_repeats` over `_split_by_voice`, exactly what
`check_piece` runs, and `check_piece` itself for the scope.
"""
from __future__ import annotations

from fractions import Fraction

import pytest

from functools import partial

from checker import piece_checker
from checker.pair_scope import PAIR_DEFAULT
# The checker on the scoring-free pair input (checker.pair_scope): these fixtures carry no scoring. Aliased:
# pytest collects check_* names.
_check_piece = partial(piece_checker.check_piece, pairs=PAIR_DEFAULT)
from checker.piece_checker_repetition import _check_literal_repeats
from checker.piece_checker_timeline import _split_by_voice
from checker.repetition import _MIN_LOOP_BARS, find_loops
from checker.repetition_pedal import pedal_exempt
from checker.repetition_scan import literal_runs
from common.domain import Note
from common.testing.scoring_builders import a_lines_scoring
from tests import repetition_pedal_fixtures as fx
from theory.metre import bar_length

_WALK: list[int] = [71, 69, 68, 66, 64, 63, 61, 59]   # a walker stepping down under E5, B4 to B3


def _opens(instrument: str) -> frozenset[int]:
    """The instrument's own open strings, as the driver hands them to `check_piece`."""
    return a_lines_scoring(stems=(instrument,)).voice_open_strings()[0]


def _loops(*, notes: list[Note], metre: tuple[int, int], opens: frozenset[int] | None) -> list[tuple[int, int]]:
    """The (start_bar, end_bar) of every hard literal loop in the one-voice line; `opens` None withholds P1.

    Read through `find_loops`, and checked against the checker's own `_check_literal_repeats` -- what
    `check_piece` runs -- which must report exactly those loops, one `literal_repeat` each."""
    by_voice: dict[int, list[Note]] = _split_by_voice(notes=notes)
    strings: dict[int, frozenset[int]] | None = None if opens is None else {0: opens}
    loops = [(w.start_bar, w.end_bar) for w in find_loops(by_voice, metre, True, open_strings=strings)]
    faults = _check_literal_repeats(by_voice=by_voice, metre=metre, open_strings=strings)
    length: Fraction = bar_length(metre=metre)
    assert [int(f.onset // length) + 1 for f in faults] == [start for start, _end in loops], (
        f"the checker's literal_repeat faults {faults} are not the loops {loops}")
    return loops


_A1: list[Note] = fx.passage(text=fx.BWV1006_1_BARS_13_31, metre=fx.THREE_FOUR)
_A2: list[Note] = fx.passage(text=fx.BWV1006_1_BARS_60_83, metre=fx.THREE_FOUR)

# (name, notes, metre, instrument): a loop today, accepted under P1.
_ACCEPT_BY_P1 = [
    ("1006/1 bars 13-31, the open-E5 pedal", _A1, fx.THREE_FOUR, "violin"),
    ("1006/1 bars 60-83, the open-A4 pedal", _A2, fx.THREE_FOUR, "violin"),
    ("R2b: 1006/1 bars 60-83 on the viola, whose A4 is open", _A2, fx.THREE_FOUR, "viola"),
    ("R2c: 1006/1 bars 13-31 down a fifth on the viola, the pedal its open A4",
     fx.shifted(notes=_A1, semitones=-7), fx.THREE_FOUR, "viola"),
    ("1007/1 bars 31-34, the open-A3 bariolage",
     fx.passage(text=fx.BWV1007_1_BARS_31_34, metre=fx.FOUR_FOUR), fx.FOUR_FOUR, "cello"),
    ("1009/1 bars 45-48, the open-G2 pedal",
     fx.passage(text=fx.BWV1009_1_BARS_45_48, metre=fx.THREE_FOUR), fx.THREE_FOUR, "cello"),
    ("V1's open PEDAL on E5, O held across both bar lines, 3 bars",
     fx.seated(bars=[fx.pedal_bar(walker=w, pin=76, other=80) for w in _WALK[:3]]), fx.THREE_FOUR, "violin"),
    ("V1's open PEDAL on E5, 8 bars",
     fx.seated(bars=[fx.pedal_bar(walker=w, pin=76, other=80) for w in _WALK]), fx.THREE_FOUR, "violin"),
    ("V1's M2 PEDAL on the open A4, walker F#4 to B3, O = D5 held, 5 bars (S11.12, G and B minor)",
     fx.seated(bars=[fx.pedal_bar(walker=w, pin=69, other=74) for w in (66, 64, 62, 61, 59)]),
     fx.THREE_FOUR, "violin"),
    ("V1's PEDAL on the open D4 into the next passage, which opens on the last walker pitch F#4 (the "
     "partial copy literal_runs carries onto it)",
     fx.seated(bars=[[78, 62, 57, 62] * 3, [76, 62, 55, 62] * 3, [74, 62, 57, 62] * 3, [66, 62, 57, 62] * 3,
                     [66, 78, 73, 70, 78, 73, 70, 73, 78, 70, 73, 70]]), fx.THREE_FOUR, "violin"),
]

# (name, notes, metre, instrument): refused WITH P1.
_REFUSE = [
    ("R1: 1006/1 bars 13-31 a semitone up, the pedal a stopped F5",
     fx.shifted(notes=_A1, semitones=1), fx.THREE_FOUR, "violin"),
    ("R2a: 1006/1 bars 13-31 on the viola, where E5 is stopped", _A1, fx.THREE_FOUR, "viola"),
    ("R3: 1006/1 bar 18 held for three bars inside the open-E5 pedal",
     fx.bar_held(notes=_A1, metre=fx.THREE_FOUR, bar=6, extra=2), fx.THREE_FOUR, "violin"),
    ("R4: our cello, seed 1001, bars 55-64 -- the A2-G2 wobble around the open G2",
     fx.passage(text=fx.CELLO_SEED_1001_BARS_55_64, metre=fx.THREE_FOUR), fx.THREE_FOUR, "cello"),
    ("R5: 1005/4 bars 33-38, the open E5 a figure member, not a pedal",
     fx.passage(text=fx.BWV1005_4_BARS_33_38, metre=fx.THREE_FOUR), fx.THREE_FOUR, "violin"),
    ("R6: 1006/1 bar 92's stopped cell stated six times",
     fx.cell_restated(cell=fx.passage(text=fx.BWV1006_1_BARS_92_93, metre=fx.THREE_FOUR)[2:6], copies=6),
     fx.THREE_FOUR, "violin"),
    ("D019: three identical `fall` bars on the violin",
     fx.seated(bars=[fx.fall_bar(bass=64, inner=68, upper=71, top=76)] * 3), fx.THREE_FOUR, "violin"),
    ("V1's PEDAL cycle on a STOPPED pin a semitone up (F5), 3 bars",
     fx.seated(bars=[fx.pedal_bar(walker=w + 1, pin=77, other=81) for w in _WALK[:3]]), fx.THREE_FOUR, "violin"),
    ("V1's M2 PEDAL a semitone down, the pin a STOPPED G#4, 5 bars",
     fx.seated(bars=[fx.pedal_bar(walker=w, pin=68, other=73) for w in (65, 63, 61, 60, 58)]),
     fx.THREE_FOUR, "violin"),
]

# (name, notes, metre, instrument): no literal run is reported, with P1 or without.
_CLEAN = [
    ("1006/1 bars 3-13", fx.passage(text=fx.BWV1006_1_BARS_3_13, metre=fx.THREE_FOUR), fx.THREE_FOUR, "violin"),
    ("1005/4 bars 97-106", fx.passage(text=fx.BWV1005_4_BARS_97_106, metre=fx.THREE_FOUR), fx.THREE_FOUR, "violin"),
    ("1005/4 bars 157-166",
     fx.passage(text=fx.BWV1005_4_BARS_157_166, metre=fx.THREE_FOUR), fx.THREE_FOUR, "violin"),
    ("V1's stopped HELD cycle, 8 bars",
     fx.seated(bars=[fx.held_bar(walker=w, pin=65, other=62) for w in (82, 81, 79, 77, 75, 74, 72, 70)]),
     fx.THREE_FOUR, "violin"),
]


@pytest.mark.parametrize(("name", "notes", "metre", "instrument"), _ACCEPT_BY_P1, ids=[c[0] for c in _ACCEPT_BY_P1])
def check_an_open_string_pedal_is_a_loop_today_and_p1_accepts_it(
        name: str, notes: list[Note], metre: tuple[int, int], instrument: str) -> None:
    """MUST ACCEPT, and only because of P1: withheld, the gate calls it a loop."""
    assert _loops(notes=notes, metre=metre, opens=None), f"{name}: no loop even without P1 -- the fixture tests nothing"
    assert _loops(notes=notes, metre=metre, opens=_opens(instrument)) == [], f"{name}: P1 must accept it"


@pytest.mark.parametrize(("name", "notes", "metre", "instrument"), _REFUSE, ids=[c[0] for c in _REFUSE])
def check_what_is_not_an_open_string_pedal_stays_a_loop(
        name: str, notes: list[Note], metre: tuple[int, int], instrument: str) -> None:
    """MUST REJECT: P1 leaves the loop in place."""
    assert _loops(notes=notes, metre=metre, opens=_opens(instrument)), f"{name}: P1 must NOT accept it"


@pytest.mark.parametrize(("name", "notes", "metre", "instrument"), _CLEAN, ids=[c[0] for c in _CLEAN])
def check_a_clean_line_stays_clean(name: str, notes: list[Note], metre: tuple[int, int], instrument: str) -> None:
    """MUST ACCEPT both ways: no literal loop to exempt."""
    assert _loops(notes=notes, metre=metre, opens=None) == [], f"{name}: a loop without P1"
    assert _loops(notes=notes, metre=metre, opens=_opens(instrument)) == [], f"{name}: a loop with P1"


def check_r3_leaves_the_held_bars_and_nothing_else() -> None:
    """R3's residue is exactly the held bar and its two copies (fixture bars 6-9 in the study), so P1
    still accepts every pedal bar around it -- the refusal is (b), not a lost pedal."""
    held = fx.bar_held(notes=_A1, metre=fx.THREE_FOUR, bar=6, extra=2)
    assert _loops(notes=held, metre=fx.THREE_FOUR, opens=_opens("violin")) == [(6, 9)]


def _runs(notes: list[Note], metre: tuple[int, int]) -> list[tuple[int, int, int]]:
    return literal_runs(symbols=[(n.pitch, n.duration) for n in notes], bl=bar_length(metre=metre), hard=True)


def check_the_chain_must_cover_the_floor_in_whole_bars() -> None:
    """(a)'s floor is `_MIN_LOOP_BARS` WHOLE bars of chain: the same open PEDAL is refused at two bars and
    accepted at three."""
    opens = _opens("violin")
    for bars, exempt in ((_MIN_LOOP_BARS - 1, False), (_MIN_LOOP_BARS, True)):
        notes = fx.seated(bars=[fx.pedal_bar(walker=w, pin=76, other=80) for w in _WALK[:bars]])
        verdicts = {pedal_exempt(events=notes, run=run, metre=fx.THREE_FOUR, open_strings=opens,
                                 min_bars=_MIN_LOOP_BARS) for run in _runs(notes, fx.THREE_FOUR)}
        assert verdicts == {exempt}, f"{bars} bars of pedal: {verdicts}, expected {exempt}"


def check_a_run_holding_two_whole_bars_is_never_exempt() -> None:
    """(b): the same pedal bar sounded twice is ONE literal run holding two whole bars -- refused on the open
    string it rings, where the one-bar runs around it are exempt."""
    bar = fx.pedal_bar(walker=71, pin=76, other=80)
    notes = fx.seated(bars=[fx.pedal_bar(walker=73, pin=76, other=80), bar, bar,
                            fx.pedal_bar(walker=69, pin=76, other=80)])
    opens = _opens("violin")
    runs = _runs(notes, fx.THREE_FOUR)
    wide = [run for run in runs if run[1] - run[0] >= 2 * len(bar)]
    assert wide, "the fixture holds no two-bar run"
    verdicts = {run: pedal_exempt(events=notes, run=run, metre=fx.THREE_FOUR, open_strings=opens,
                                  min_bars=_MIN_LOOP_BARS) for run in runs}
    assert verdicts == {run: run not in wide for run in runs}, verdicts


def check_a_beat_the_run_only_grazes_is_not_judged() -> None:
    """(a) reads the beats WHOLLY inside the run: a run whose last copy spills one note onto a beat that
    does not carry the pin is still exempt (the partial copy of the fixture above)."""
    notes = fx.seated(bars=[fx.pedal_bar(walker=w, pin=62, other=57) for w in (78, 76, 74)]
                      + [[74, 69, 71, 73, 74, 76, 78, 79, 81, 79, 78, 76]])
    opens = _opens("violin")
    spilled = [run for run in _runs(notes, fx.THREE_FOUR) if run[1] > 36]
    assert spilled, "the fixture's last run does not reach the next passage"
    assert all(pedal_exempt(events=notes, run=run, metre=fx.THREE_FOUR, open_strings=opens,
                            min_bars=_MIN_LOOP_BARS) for run in spilled)


def check_p1_reads_an_unaccompanied_bowed_line_only() -> None:
    """SCOPE (the bowed solo): the accepted open PEDAL is a loop again beside a second voice, on a keyboard
    (no open strings) and when `check_piece` is told no open strings at all."""
    pedal = fx.seated(bars=[fx.pedal_bar(walker=w, pin=76, other=80) for w in _WALK[:3]])
    bass = [Note(pitch=52, onset=Fraction(3, 4) * bar, duration=Fraction(3, 4), voice=1, degree=1)
            for bar in range(3)]

    def literal(notes: list[Note], strings: dict[int, frozenset[int]] | None) -> list[str]:
        return [f.kind for f in _check_piece(notes=notes, metre=fx.THREE_FOUR, open_strings=strings)
                if f.kind == "literal_repeat"]

    violin = _opens("violin")
    assert literal(pedal, {0: violin}) == [], "the bowed solo's pedal must be accepted through check_piece"
    assert literal(pedal, None), "no open strings given: P1 must exempt nothing"
    assert literal(pedal, {0: frozenset()}), "a body with no open string: P1 must exempt nothing"
    assert literal(pedal + bass, {0: violin, 1: _opens("cello")}), "an accompanied line is out of P1's scope"
