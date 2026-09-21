"""Report-only validation of the register plan against its ledger (register_authority_specs.md
S4.5).

Re-walks the solved script and checks every seam obligation: reach (|planned exit - entry| <=
the row's per-type bound), compass (windows within the voice's playable range), order + clearance
(shared-body pairs never cross and keep FIGURATION_SUPPORT_CLEARANCE), apex_supremacy (from the
frame: a late_singleton keeps its cushioned window below the apex OUTSIDE the apex range, a
corridor class below the ceiling everywhere), and re-entry (a window after a tacet must coincide
with an entry event -- catching a forward-filled tacet). Returns violation strings; report_only
(S1) never raises -- rows promote to throwing per stage (S2), so S7 flips report_only. Signature
note: `bar_length` (anchor seams to event onsets) is an S1 refinement over S4.5, recorded in S12.
"""
from fractions import Fraction

from common.constants import FIGURATION_SUPPORT_CLEARANCE
from common.domain import Scoring
from common.domain_register import RegisterFrame, RegisterScript, event_bar
from common.domain_register_ledger import SeamRow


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
        if delta > row.bound:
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
    out: list[str] = []
    for upper, lower in {row.pair for row in ledger if row.kind == "order"}:
        wu, wl = script.bars[upper], script.bars[lower]
        for bar in range(1, min(len(wu), len(wl)) + 1):
            a, b = wu[bar - 1], wl[bar - 1]
            if a is None or b is None:
                continue
            if a.target < b.target:
                out.append(f"order v{upper}/{lower} bar {bar}: {a.target} < {b.target} (crossing)")
            elif a.target - b.target < FIGURATION_SUPPORT_CLEARANCE:
                out.append(f"clearance v{upper}/{lower} bar {bar}: {a.target - b.target} < "
                           f"{FIGURATION_SUPPORT_CLEARANCE}")
    return out


def _apex(*, frame: RegisterFrame, script: RegisterScript) -> list[str]:
    out: list[str] = []
    for voice, windows in script.bars.items():
        apex_midi = frame.apex.midi_by_voice[voice]
        singleton = frame.shape[voice] == "late_singleton"
        for bar, window in enumerate(windows, start=1):
            if window is None or window.hi <= apex_midi:
                continue
            if not singleton or bar < frame.apex.bar_lo or bar > frame.apex.bar_hi:
                out.append(f"apex_supremacy v{voice} bar {bar}: seat {window.target} sounds "
                           f"[{window.lo},{window.hi}], hi > apex {apex_midi}")
    return out


def _reentry(*, script: RegisterScript, bar_length: Fraction) -> list[str]:
    entry_bars = {event_bar(onset=e.onset, bar_length=bar_length)
                  for e in script.events if e.kind == "entry"}
    out: list[str] = []
    for voice, windows in script.bars.items():
        for bar in range(2, len(windows) + 1):
            if windows[bar - 1] is not None and windows[bar - 2] is None and bar not in entry_bars:
                out.append(f"reentry v{voice} bar {bar}: window after tacet with no entry event")
    return out
