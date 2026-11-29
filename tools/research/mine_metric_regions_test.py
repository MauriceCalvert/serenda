"""Falsifiable fixtures for M3.0's miner (`tools/research/mine_metric_regions.py`, output/nvoice_parts/m3/design.md S2).

Registration fixtures are the COMMITTED file, mutated; refusal fixtures are hand-built canonical-schema corpora; region
fixtures are hand-built movement reads whose class members are known. None reads composed output (E008).
"""
from __future__ import annotations

import shutil
from fractions import Fraction
from pathlib import Path

import pytest
import yaml

from checker.piece_checker_faults import MetricMember
from common.domain import Note
from tests.analysis.analysis_slice_fixture import MovementSpec, build

import metric_regions_items as it
import mine_metric_regions as mm
import nvoice_preregistration as pre
from metric_regions_read import MovementRead, Window, class_members, refusal

Q: Fraction = Fraction(1, 4)
BAR: Fraction = Fraction(1)


def _n(pitch: int, onset: Fraction, voice: int, duration: Fraction = Q) -> Note:
    return Note(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=1)


def _member(t1: Fraction, va: int = 0, vb: int = 1) -> MetricMember:
    a, b = _n(72, t1, va), _n(60, t1, vb)
    return MetricMember(t1=t1, t2=t1 + Q, grid="beat", step=Q, va=va, vb=vb, a1=a, b1=b, a2=a, b2=b, reported=False)


def _read(*, members: tuple[MetricMember, ...], statements: tuple[Window, ...] = (),
          runs: tuple[tuple[int, int, int], ...] = (), n_bars: int = 8) -> MovementRead:
    joints = tuple(sorted({(b - 1) * BAR for first, length, _s in runs for b in range(first + 1, first + length)}))
    return MovementRead(work="0", metre=(4, 4), bar=BAR, n_bars=n_bars, by_voice={0: [], 1: []}, members=members,
                        kind=0, runs=runs, joints=joints, statements=statements, countersubjects=(),
                        areas=((1, n_bars, "C"),))


# --- the registration -----------------------------------------------------------------------------------------------
def check_the_committed_registration_reads_whole() -> None:
    body = mm.registration()
    assert sorted(body["populations"]) == sorted(mm.SLICES)


@pytest.mark.parametrize("mutate", [lambda raw: raw.update(extra=1), lambda raw: raw.pop("f4_table"),
                                    lambda raw: raw["f3_reproduce"]["refused"].append(["999", "tempo"]),
                                    lambda raw: raw["populations"].update(duetti="no_such_population")])
def check_a_registration_the_tool_does_not_implement_is_refused(tmp_path: Path, mutate) -> None:
    raw = yaml.safe_load((mm.HOME / pre.REGISTRATION_FILE).read_text(encoding="utf-8"))
    mutate(raw)
    (tmp_path / pre.REGISTRATION_FILE).write_text(yaml.safe_dump(raw, sort_keys=False), encoding="utf-8")
    with pytest.raises(AssertionError):
        mm.registration(tmp_path)


def check_a_registration_mismatch_stops_and_writes_nothing(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """MUST REJECT: one F3 cell off by one stops the run with exit 2 and an empty staging folder."""
    body = mm.registration()
    body["f3_reproduce"]["duetti"][0] = [body["f3_reproduce"]["duetti"][0][0], 9, 8]
    reads = {name: [_read(members=())] for name in mm.SLICES}
    monkeypatch.setattr(mm, "registration", lambda: body)
    monkeypatch.setattr(mm, "open_ro", lambda db: None)
    monkeypatch.setattr(mm, "read_slices", lambda conn, pops: (reads, []))
    out = mm.REPO / "output" / "_metric_regions_test_stop"
    shutil.rmtree(out, ignore_errors=True)
    assert mm.main(["--db", "unused.db", "--out", str(out)]) == 2
    assert not out.exists(), "a failed STOP wrote something"


def check_f3_names_every_missed_cell() -> None:
    f3 = {"inventions": [["772", 1, 1]], "duetti": [], "sinfonias": [], "refused": [["779", "double_stop"]]}
    reads = {"inventions": [_read(members=(_member(Fraction(0)),))], "duetti": [], "sinfonias": []}
    reads["inventions"][0] = MovementRead(**{**reads["inventions"][0].__dict__, "work": "772", "kind": 1})
    assert mm.f3_checks(reads, [["779", "double_stop", "why"]], f3) == []
    assert mm.f3_checks(reads, [["801", "metre", "why"]], f3), "a different refusal must miss"
    f3["inventions"] = [["772", 2, 1]]
    assert len(mm.f3_checks(reads, [["779", "double_stop", "why"]], f3)) == 1


# --- the refusals: never reach check_piece ----------------------------------------------------------------------------
def check_a_double_stop_is_refused() -> None:
    conn = build(MovementSpec(movement=8, actuators=1, notes=4, double_stop_at=2))
    assert "at once" in refusal(conn, 8)


def check_a_thirty_second_denominator_is_refused_never_passed_to_the_checker() -> None:
    """a 9/32 bar: refused by `movement_metre_refusal`, so `check_piece` never sees it."""
    conn = build(MovementSpec(movement=12, actuators=2, notes=4, time_num=9, time_den=32))
    assert "9/32" in refusal(conn, 12)


def check_a_readable_movement_is_not_refused() -> None:
    conn = build(MovementSpec(movement=9, actuators=2, notes=4))
    assert refusal(conn, 9) == ""


# --- the class over pairs ---------------------------------------------------------------------------------------------
def check_three_voices_are_read_once_per_pair_higher_voice_first() -> None:
    """Parallel fifths between voices 0 and 2 only (voice 1 holds): one member, named (0, 2), never (2, 0)."""
    by_voice = {0: [_n(74, Fraction(0), 0), _n(72, Q, 0)], 1: [_n(64, Fraction(0), 1, BAR / 2)],
                2: [_n(67, Fraction(0), 2), _n(65, Q, 2)]}
    members = class_members(by_voice, (4, 4))
    assert [(m.va, m.vb, m.t2) for m in members] == [(0, 2, Q)]


# --- regions --------------------------------------------------------------------------------------------------------
def check_a_member_inside_a_window_inside_a_run_is_statement() -> None:
    window = Window(lo=Fraction(1), hi=Fraction(3), voice=0, exact=True)
    r = _read(members=(_member(Fraction(5, 4)),), statements=(window,), runs=((1, 4, 1),))
    assert it.region(r.members[0], r, it.windows_of(r, "exact")) == "statement"


def check_a_window_excluding_the_entering_voice_labels_no_pair() -> None:
    """On a sinfonia a window does not label a pair that excludes its entering voice."""
    window = Window(lo=Fraction(1), hi=Fraction(3), voice=2, exact=True)
    r = _read(members=(_member(Fraction(5, 4)),), statements=(window,))
    assert it.region(r.members[0], r, it.windows_of(r, "all")) == "rest"


def check_a_member_straddling_an_entry_start_is_seam() -> None:
    window = Window(lo=Fraction(1), hi=Fraction(3), voice=0, exact=False)
    r = _read(members=(_member(Fraction(3, 4)),), statements=(window,), runs=((1, 4, 1),))
    assert it.region(r.members[0], r, it.windows_of(r, "all")) == "seam"
    assert it.region(r.members[0], r, it.windows_of(r, "exact")) == "joint", "no exact entry starts there"


def check_a_member_straddling_a_run_exit_barline_is_not_joint() -> None:
    """Run bars 1-2: its interior barline is 1; its EXIT barline 2 is no joint."""
    r = _read(members=(_member(Fraction(7, 4)),), runs=((1, 2, 1),))
    assert r.joints == (Fraction(1),)
    assert it.region(r.members[0], r, ()) == "rest"


def check_extents_follow_precedence() -> None:
    window = Window(lo=Fraction(1), hi=Fraction(2), voice=0, exact=True)
    r = _read(members=(), statements=(window,), runs=((1, 4, 1),), n_bars=8)
    assert it.extents(r, (window,)) == {"statement": 1, "run": 3, "rest": 4, "seam": 1, "joint": 3}


# --- F4 ---------------------------------------------------------------------------------------------------------------
def check_the_diatonic_position_counts_from_the_tonic() -> None:
    assert it.diatonic(72, "G") - it.diatonic(67, "G") == 3        # G4 -> C5, a fourth
    assert it.diatonic(66, "G") - it.diatonic(62, "G") == 2        # D4 -> F#4, a third
    assert it.diatonic(68, "Am") == it.diatonic(67, "Am")          # G#4 sits on G's step


def check_a_restatement_differing_only_in_its_link_is_exact_but_link() -> None:
    """Bar 1 C D E then a step up into bar 2; bar 2 D E F then a leap into bar 3: exact but the link."""
    notes = [_n(p, o, 0) for p, o in ((60, Fraction(0)), (62, Q), (64, 2 * Q), (62, BAR), (64, BAR + Q),
                                       (65, BAR + 2 * Q), (72, 2 * BAR))]
    r = _read(members=(), n_bars=3)
    assert it.restatement(notes, r, 1, chromatic=False) == "exact-but-link"
    assert it.restatement(notes, r, 1, chromatic=True) == "none", "C D E and D E F differ chromatically"
    assert it.restatement(notes[:3], r, 1, chromatic=False) == "absent"


def check_the_decision_band_reads_both_ways() -> None:
    hi, lo = Fraction(2, 3), Fraction(1, 3)
    assert it.reading(Fraction(2, 3), reads_at_least=hi, converse_at_most=lo) == "reads"
    assert it.reading(Fraction(1, 3), reads_at_least=hi, converse_at_most=lo) == "converse"
    assert it.reading(Fraction(1, 2), reads_at_least=hi, converse_at_most=lo) == "no reading"
    assert it.reading(None, reads_at_least=hi, converse_at_most=lo) == "no data"
