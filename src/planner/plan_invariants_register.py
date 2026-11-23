"""Report-only validation of the register plan against its ledger (register_authority_specs.md
S4.5).

Re-walks the solved script and checks every seam obligation: reach (|planned exit - entry| <=
the row's per-type bound), compass (windows within the voice's playable range), order (a
pair row: the pair never crosses, and keeps the row's bound -- a line_line row's is
FIGURATION_SUPPORT_CLEARANCE, judged at each bar's first window, S1.0 C13; a principal_runner row's walk
against its runner's planned root, at every chord window, S1.3), apex_supremacy (from the
frame: a late_singleton keeps its cushioned window below the apex OUTSIDE the apex range, a
corridor class below the ceiling everywhere), and re-entry (a window after a tacet must coincide
with an entry event -- catching a forward-filled tacet). Returns violation strings; report_only
(S1) never raises -- rows promote to throwing per stage (S2), so S7 flips report_only. Signature
note: `bar_length` (anchor seams to event onsets) is an S1 refinement over S4.5, recorded in S12.
"""
from fractions import Fraction

from common.domain import Scoring
from common.domain_register import BarWindow, RegisterFrame, RegisterScript, event_bar
from common.domain_register_ledger import PAIR_CLASS_LINE_LINE, SeamRow
from planner.register_reach_rules import reach_admits


def validate_register_plan(*, ledger: tuple[SeamRow, ...], script: RegisterScript,
                           frame: RegisterFrame, scoring: Scoring, bar_length: Fraction,
                           report_only: bool) -> tuple[str, ...]:
    """Every seam/frame obligation, checked against the script. report_only=False raises."""
    out = (_reach(ledger=ledger, script=script, bar_length=bar_length)
           + _compass(script=script, scoring=scoring)
           + _pairs(ledger=ledger, script=script)
           + _apex(frame=frame, script=script)
           + _reentry(script=script, bar_length=bar_length))
    assert report_only or not out, f"register plan is not provable (gating): {out}"
    return tuple(out)


def _reach(*, ledger: tuple[SeamRow, ...], script: RegisterScript,
           bar_length: Fraction) -> list[str]:
    out: list[str] = []
    for row in ledger:
        if row.kind != "reach":
            continue
        bar = int(row.boundary / bar_length) + 1
        windows = script.bars[row.voice]
        if not (2 <= bar <= len(windows)):
            continue
        before, after = windows[bar - 2], windows[bar - 1]
        if before is None or after is None:
            continue
        delta = abs(after.target - before.target)
        if not reach_admits(before=before.target, after=after.target, bound=row.bound):
            out.append(f"reach v{row.voice} bar {bar}: {delta} > {row.bound} ({row.seam_type})")
    return out


def _compass(*, script: RegisterScript, scoring: Scoring) -> list[str]:
    compass = scoring.voice_compass()
    out: list[str] = []
    for voice, windows in script.bars.items():
        lo, hi = compass[voice]
        for bar, window in enumerate(windows, start=1):
            if window is not None and (window.lo < lo or window.hi > hi):
                out.append(f"compass v{voice} bar {bar}: [{window.lo},{window.hi}] escapes [{lo},{hi}]")
    return out


def _pairs(*, ledger: tuple[SeamRow, ...], script: RegisterScript) -> list[str]:
    """Each pair row in ledger order: a crossing, or a gap short of the row's bound. A line_line row is judged at
    its bar's first window (its later windows are not, S1.0 C13); a principal_runner row at its own window, the
    walk's seat there against the runner root it carries (S1.3), and named by its class and window."""
    out: list[str] = []
    for row in ledger:
        if row.kind != "order" or (row.pair_class == PAIR_CLASS_LINE_LINE and row.window != 0):
            continue
        upper, lower = row.pair
        a, b = _pair_targets(row=row, script=script)
        name = (f"v{upper}/{lower} bar {row.bar}" if row.pair_class == PAIR_CLASS_LINE_LINE
                else f"{row.pair_class} v{upper}/{lower} bar {row.bar} w{row.window}")
        if a < b:
            out.append(f"order {name}: {a} < {b} (crossing)")
        elif a - b < row.bound:
            out.append(f"clearance {name}: {a - b} < {row.bound}")
    return out


def _pair_targets(*, row: SeamRow, script: RegisterScript) -> tuple[int, int]:
    """The (upper, lower) targets a pair row judges: two scripted windows at the row's chord window, or -- an
    ANCHORED row (principal_runner, companion_runner: `row.runner` set) -- the scripted voice's window and the
    runner's planned pitch the row carries (its root, or its lane extreme, KB3.8b)."""
    if row.runner is None:
        a, b = _pair_windows(row=row, script=script)
        return a.target, b.target
    voice = row.pair[1] if row.runner == row.pair[0] else row.pair[0]
    seat = _scripted(voice=voice, row=row, script=script).target
    return (row.anchor, seat) if row.runner == row.pair[0] else (seat, row.anchor)


def _pair_windows(*, row: SeamRow, script: RegisterScript) -> tuple[BarWindow, BarWindow]:
    """The two windows a pair row judges, at its chord window -- both scripted, or the ledger proves another script."""
    upper, lower = row.pair
    return _scripted(voice=upper, row=row, script=script), _scripted(voice=lower, row=row, script=script)


def _scripted(*, voice: int, row: SeamRow, script: RegisterScript) -> BarWindow:
    """*voice*'s window at the row's bar and chord window (w=0 in `bars`, w>=1 in `later`), refused when the script
    seats none there: the ledger was not built from this script."""
    seated = (voice in script.bars and row.bar is not None and row.bar <= len(script.bars[voice])
              and script.bars[voice][row.bar - 1] is not None
              and (row.window == 0 or (voice, row.bar, row.window) in script.later))
    assert seated, (
        f"{row.pair_class} row v{row.pair} bar {row.bar} w{row.window} names a v{voice} window this script does not "
        f"seat (voices {sorted(script.bars)}): the ledger was not built from this script -- build the ledger from "
        f"the script it proves")
    return script.bars[voice][row.bar - 1] if row.window == 0 else script.later[(voice, row.bar, row.window)]


def _apex(*, frame: RegisterFrame, script: RegisterScript) -> list[str]:
    return [f"apex_supremacy v{voice} bar {bar}: seat {window.target} sounds [{window.lo},{window.hi}], "
            f"hi > apex {frame.apex.midi_by_voice[voice]}"
            for voice, windows in script.bars.items() for bar, window in enumerate(windows, start=1)
            if window is not None and frame.breaks_apex(voice=voice, bar=bar, hi=window.hi)]


def _reentry(*, script: RegisterScript, bar_length: Fraction) -> list[str]:
    entry_bars = {event_bar(onset=e.onset, bar_length=bar_length)
                  for e in script.events if e.kind == "entry"}
    out: list[str] = []
    for voice, windows in script.bars.items():
        for bar in range(2, len(windows) + 1):
            if windows[bar - 1] is not None and windows[bar - 2] is None and bar not in entry_bars:
                out.append(f"reentry v{voice} bar {bar}: window after tacet with no entry event")
    return out
