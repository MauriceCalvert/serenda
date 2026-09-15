"""Pure-core tests for the prelude break-grammar mine (`analysis.form.break_*`).

The core is pure over already-rebarred rows and window numbers, so it needs no DB. Every
classifier ships with a fixture it must REJECT or a state it must NOT report: a break
alphabet that fires on every piece is worthless.
"""
import pytest

from analysis.form.break_contract import (
    bass_running_share, busy_shares, contract, overdispersion,
)
from analysis.form.break_events import classify
from analysis.form.break_windows import (
    WindowNumbers, currency_class, currency_index, faster, piece_windows, window_numbers,
)
from analysis.io.corpus_reader import Row


def _row(offset: float, midi: int, duration: float, track: str, bar: int) -> Row:
    return Row(offset=offset, midi=midi, duration=duration, track=track, bar=bar, beat=1.0, pitch="")


def _bar(bar: int, *, treble: int, bass: int, treble_dur: float = 1 / 16, bass_dur: float = 1 / 8) -> list[Row]:
    """One 4/4 bar: `treble` even onsets up high, `bass` even onsets down low."""
    rows = [_row(bar - 1 + i / treble, 72 + (i % 3), treble_dur, "t", bar) for i in range(treble)]
    rows += [_row(bar - 1 + i / bass, 48 + 7 * (i % 2), bass_dur, "b", bar) for i in range(bass)]
    return rows


def _win(lo: int, *, npb: float, treble: int, bass: int, homo: float, curr: str = "16th") -> WindowNumbers:
    return WindowNumbers(lo=lo, hi=lo + 3, notes_per_bar=npb, treble=treble, bass=bass,
                         homorhythm=homo, currency=curr)


# --- windows ------------------------------------------------------------------------------

def check_currency_index_bins_by_class_floor():
    assert currency_index(0.25) == 0 and currency_index(0.125) == 0       # 8th or slower
    assert currency_index(0.0625) == 1                                      # 16th
    assert currency_index(1 / 24) == 2                                      # triplet 16th
    assert currency_index(0.03125) == 3 and currency_index(0.0052) == 3    # 32nd floor


def check_currency_class_ignores_a_grace_note_below_the_floor_share():
    durations = [0.0625] * 20 + [0.0052]
    assert currency_class(durations) == "16th"
    assert currency_class([0.0625] * 20 + [0.03125] * 3) == "32nd"


def check_currency_class_rejects_an_empty_window():
    with pytest.raises(AssertionError):
        currency_class([])


def check_faster_orders_the_classes_and_rejects_unknown():
    assert faster("32nd", "16th") and faster("16th_triplet", "16th") and not faster("8th", "16th")
    with pytest.raises(AssertionError):
        faster("64th", "16th")


def check_window_numbers_use_the_real_bar_count_and_mean_pitch_streams():
    rows = _bar(33, treble=16, bass=4) + _bar(34, treble=16, bass=4) + _bar(35, treble=16, bass=4)
    w = window_numbers(win=rows, lo=33, hi=35)
    assert w.notes_per_bar == 20.0 and w.treble == 16 * 3 and w.bass == 12 and w.currency == "16th"
    assert w.homorhythm == 0.25       # the bass strikes every fourth treble onset


def check_window_numbers_single_stream_reports_bass_zero():
    rows = [_row(i / 8, 70, 1 / 8, "t", 1) for i in range(8)]
    w = window_numbers(win=rows, lo=1, hi=1)
    assert w.bass == 0 and w.homorhythm == 0.0


def check_piece_windows_cuts_four_bars_and_a_short_tail():
    rows = [r for bar in range(1, 10) for r in _bar(bar, treble=8, bass=2)]
    ws = piece_windows(rows=rows, max_bar=9)
    assert [(w.lo, w.hi) for w in ws] == [(1, 4), (5, 8), (9, 9)]


# --- events -------------------------------------------------------------------------------

def check_classify_too_short_is_none_not_flat():
    assert classify(windows=[_win(1, npb=16, treble=64, bass=16, homo=0.25),
                             _win(5, npb=16, treble=64, bass=16, homo=0.25)], far=None) is None


def check_classify_invariant_piece_is_flat():
    ws = [_win(lo, npb=16, treble=64, bass=16, homo=0.25) for lo in (1, 5, 9, 13, 17)]
    assert classify(windows=ws, far=None) == []


def check_classify_seam_is_the_last_body_window_bass_doubling():
    # BWV 850's shape: 64:16 every window, then 64:32 before the close.
    ws = [_win(lo, npb=20, treble=64, bass=16, homo=0.25) for lo in (1, 5, 9, 13, 17, 21, 25)]
    ws += [_win(29, npb=24, treble=64, bass=32, homo=0.5), _win(33, npb=15, treble=54, bass=9, homo=0.0)]
    events = classify(windows=ws, far=(29, 31))
    assert [(e.kind, e.lo, e.at_far_point) for e in events] == [("seam", 29, True)]


def check_classify_swell_and_migration_crest_at_the_peak():
    # BWV 860's shape: a treble-led opening, density rising to a bass-heavier fourth window.
    ws = [_win(1, npb=30, treble=86, bass=34, homo=0.28), _win(5, npb=31, treble=64, bass=60, homo=0.44),
          _win(9, npb=31.8, treble=63, bass=64, homo=0.48), _win(13, npb=38.8, treble=70, bass=85, homo=0.69),
          _win(17, npb=20, treble=52, bass=30, homo=0.58)]
    kinds = {(e.kind, e.lo) for e in classify(windows=ws, far=(10, 16))}
    assert kinds == {("swell", 13), ("migration", 9)}


def check_classify_loosening_needs_the_full_drop():
    ws = [_win(1, npb=20, treble=40, bass=30, homo=0.61), _win(5, npb=20, treble=40, bass=30, homo=0.5),
          _win(9, npb=20, treble=40, bass=30, homo=0.30), _win(13, npb=20, treble=40, bass=30, homo=0.6),
          _win(17, npb=10, treble=20, bass=10, homo=0.6)]
    assert [e.kind for e in classify(windows=ws, far=None)] == ["loosening"]
    shallow = [w if w.lo != 9 else _win(9, npb=20, treble=40, bass=30, homo=0.4) for w in ws]
    assert classify(windows=shallow, far=None) == []


def check_classify_staircase_is_a_sustained_gear_up_only():
    # A one-window flicker to 32nds that the next window drops is NOT a staircase ...
    flicker = [_win(1, npb=20, treble=40, bass=20, homo=0.3), _win(5, npb=20, treble=40, bass=20, homo=0.3, curr="32nd"),
               _win(9, npb=20, treble=40, bass=20, homo=0.3), _win(13, npb=10, treble=20, bass=10, homo=0.3)]
    assert classify(windows=flicker, far=None) == []
    # ... unless it overlaps the far point, or the following window keeps the currency.
    assert [e.kind for e in classify(windows=flicker, far=(6, 7))] == ["staircase"]
    held = [flicker[0], flicker[1], _win(9, npb=20, treble=40, bass=20, homo=0.3, curr="32nd"), flicker[3]]
    assert [(e.kind, e.lo) for e in classify(windows=held, far=None)] == [("staircase", 5)]


# --- contract -----------------------------------------------------------------------------

def check_contract_bins_the_four_textures():
    assert contract(opening=_win(1, npb=20, treble=64, bass=16, homo=0.25), bass_leap=1.0, bass_running=0.0) == "fixed_leaping_bass"
    assert contract(opening=_win(1, npb=20, treble=64, bass=16, homo=0.25), bass_leap=0.2, bass_running=0.0) == "slow_bass"
    assert contract(opening=_win(1, npb=28, treble=53, bass=60, homo=0.6), bass_leap=0.5, bass_running=0.9) == "interlocked_bass_engine"
    assert contract(opening=_win(1, npb=30, treble=86, bass=34, homo=0.28), bass_leap=0.6, bass_running=0.3) == "swap_dialogue"


def check_contract_rejects_a_single_stream_opening_and_bad_shares():
    with pytest.raises(AssertionError):
        contract(opening=_win(1, npb=8, treble=32, bass=0, homo=0.0), bass_leap=0.5, bass_running=0.0)
    with pytest.raises(AssertionError):
        contract(opening=_win(1, npb=8, treble=32, bass=8, homo=0.0), bass_leap=1.5, bass_running=0.0)


def check_bass_running_share_reads_the_treble_modal_value():
    treble = [_row(i / 16, 72, 1 / 16, "t", 1) for i in range(16)]
    bass = [_row(i / 4, 48, 1 / 4, "b", 1) for i in range(4)] + [_row(0.5, 50, 1 / 16, "b", 1)]
    assert bass_running_share(treble=treble, bass=bass) == 0.2
    with pytest.raises(AssertionError):
        bass_running_share(treble=treble, bass=[])


def check_busy_shares_count_only_bars_where_both_sound():
    bars = {1: {"t": [0] * 4, "b": [0] * 2}, 2: {"t": [0] * 2, "b": [0] * 3},
            3: {"t": [0] * 2, "b": [0] * 2}, 4: {"t": [0] * 5}}
    assert busy_shares(bars=bars, upper="t", lower="b") == (1, 1, 1)
    with pytest.raises(AssertionError):
        busy_shares(bars=bars, upper="t", lower="t")


def check_overdispersion_is_near_one_for_one_rate_and_large_for_two():
    assert overdispersion(pairs=[(5, 20), (5, 20), (5, 20), (5, 20)]) == 0.0
    assert overdispersion(pairs=[(0, 20), (0, 20), (20, 20), (20, 20)]) > 10.0
    with pytest.raises(AssertionError):
        overdispersion(pairs=[(5, 20)])
    with pytest.raises(AssertionError):
        overdispersion(pairs=[(0, 20), (0, 20)])
