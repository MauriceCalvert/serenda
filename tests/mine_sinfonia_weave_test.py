"""Falsifiable checks for the sinfonia weave miner (tools/research/mine_sinfonia_weave.py).

Pure measurement functions on SYNTHETIC voices with hand-computed expected values -- no DB
(the corpus run is the tool's own report). The load-bearing reject is rest detection: a cell
splits on a NOTATED rest (Duration < inter-onset interval), which an IOI-only reader would
miss -- so `check_cells_split_on_notated_rest_not_ioi` fixes a voice an IOI reader would read
as one unbroken cell and asserts it is two.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "research"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from analysis.io.corpus_reader import Row  # noqa: E402
import mine_sinfonia_weave as W  # noqa: E402


def _n(offset: float, midi: int, duration: float, bar: int = 1) -> Row:
    return Row(offset=offset, midi=midi, duration=duration, track="v",
               bar=bar, beat=1.0, pitch="")


# ---- A1 chop ----------------------------------------------------------------

def check_cells_split_on_notated_rest_not_ioi() -> None:
    # Two notes end at 0.5, next onset at 1.0: Duration 0.25 < IOI 0.5 -> a rest follows.
    # An IOI-only reader (Duration := next_onset - onset) would see one 3-note cell.
    voice = [_n(0.0, 72, 0.25), _n(0.25, 74, 0.25), _n(1.0, 72, 0.5)]
    cs = W.cells(voice)
    assert len(cs) == 2, f"a notated rest must split the cell, got {len(cs)} cells"
    assert [len(c) for c in cs] == [2, 1]
    # contiguous voice (Duration fills the IOI) stays a single cell
    solid = [_n(0.0, 72, 0.25), _n(0.25, 74, 0.25), _n(0.5, 76, 0.25)]
    assert len(W.cells(solid)) == 1


def check_cell_span_is_first_onset_to_last_release() -> None:
    cell = [_n(0.0, 72, 0.25), _n(0.25, 74, 0.25)]
    assert W.cell_span(cell) == 0.5           # 2 beats
    assert W.cell_span(cell) / W.BEAT == 2.0


# ---- A2 rest grammar --------------------------------------------------------

def check_rests_report_start_and_length() -> None:
    voice = [_n(0.0, 72, 0.25), _n(0.25, 74, 0.25), _n(1.0, 72, 0.5)]
    rs = W.rests(voice)
    assert rs == [(0.5, 0.5)], rs           # rest starts at 0.5, lasts 0.5 (2 beats)
    assert W.beat_position(0.5) == 3        # half-way through the bar -> beat 3


def check_beat_position_wraps_within_the_bar() -> None:
    assert W.beat_position(0.0) == 1
    assert W.beat_position(0.25) == 2
    assert W.beat_position(2.75) == 4       # bar 3, last beat


# ---- A3 currency ------------------------------------------------------------

def check_currency_buckets_pool_sub16th_and_name_the_rest() -> None:
    cur = W.Counter({0.0625: 4, 0.125: 2, 0.25: 1, 0.0208: 3, 0.3125: 1})
    b = W.currency_buckets(cur)
    assert b["16th"] == round(100 * 4 / 11, 1)
    assert b["sub16th"] == round(100 * 3 / 11, 1)   # the 0.0208 grain
    assert b["other"] == round(100 * 1 / 11, 1)     # 0.3125 is unnamed but >= a 16th


# ---- the sounding model -----------------------------------------------------

def check_pitch_at_returns_the_covering_note_else_none() -> None:
    voice = [_n(0.0, 72, 0.5)]
    assert W.pitch_at(voice, 0.0) == 72
    assert W.pitch_at(voice, 0.25) == 72
    assert W.pitch_at(voice, 0.5) is None    # released exactly at 0.5 -> silent
    assert W.pitch_at(voice, 0.75) is None


def check_attacks_in_is_half_open_on_the_slot() -> None:
    voice = [_n(0.25, 72, 0.25)]
    assert W.attacks_in(voice, 0.25, 0.3125) is True
    assert W.attacks_in(voice, 0.1875, 0.25) is False   # onset at the slot end is the next slot


# ---- B4/B6 weave ------------------------------------------------------------

def check_coincidence_counts_attacks_among_all_sounding_slots() -> None:
    # treble 16ths throughout bar 1; inner holds a half then a half; bass holds a whole.
    treble = [_n(i * W.SIXTEENTH, 72, W.SIXTEENTH) for i in range(16)]
    inner = [_n(0.0, 64, 0.5), _n(0.5, 64, 0.5)]
    bass = [_n(0.0, 52, 1.0)]
    voices = {"treble": treble, "inner": inner, "bass": bass}
    co = W.coincidence_all_sounding(voices, 1.0)
    # every 16th slot has all three sounding; treble attacks all 16; inner attacks at 0.0 & 0.5;
    # bass attacks at 0.0. So slot 0 -> 3 attack; slot 8 (t=0.5) -> 2 attack; the other 14 -> 1.
    assert co[3] == 1 and co[2] == 1 and co[1] == 14, dict(co)
    assert sum(co.values()) == 16


# ---- B5 rotation ------------------------------------------------------------

def check_bar_leads_and_switch_rate() -> None:
    voices = {
        "treble": [_n(0.0, 72, 0.25, bar=1)],                       # bar1: treble busiest
        "inner": [_n(1.0, 64, 0.25, bar=2), _n(1.25, 64, 0.25, bar=2)],   # bar2: inner busiest
        "bass": [_n(0.0, 52, 0.25, bar=1)],
    }
    leads = W.bar_leads(voices, 2)
    assert leads == ["treble", "inner"], leads
    assert W.lead_switch_rate(leads) == 1.0        # switched at the one boundary


def check_subject_entries_find_exact_head_restatement_only() -> None:
    # treble head intervals [+2,+2,+2,+2]; inner restates them exactly (a real answer up an
    # octave) -> found. A tonal answer that alters an interval would NOT match (documented).
    treble = [_n(i * 0.25, 60 + 2 * i, 0.25) for i in range(5)]
    inner = [_n(1.0 + i * 0.25, 72 + 2 * i, 0.25) for i in range(5)]
    bass = [_n(0.0, 48, 1.0)]
    hits = W.subject_entries({"treble": treble, "inner": inner, "bass": bass})
    roles = sorted(r for _, r in hits)
    assert "treble" in roles and "inner" in roles, hits


# ---- B7 pairing -------------------------------------------------------------

def check_pairing_orders_by_momentary_pitch_and_flags_crossing() -> None:
    # at t=0 the inner (66) sits ABOVE the treble (64): a crossing; gaps by pitch order.
    voices = {
        "treble": [_n(0.0, 64, 1.0)],
        "inner": [_n(0.0, 66, 1.0)],
        "bass": [_n(0.0, 52, 1.0)],
    }
    pr = W.pairing_at_attacks(voices)
    assert pr.total == 1 and pr.crossings == 1
    assert pr.top_gaps == [66 - 64] and pr.bottom_gaps == [64 - 52]   # hi-mid, mid-lo
