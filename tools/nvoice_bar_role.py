"""What ROLE a voice plays in a bar: the five tokens, and the thresholds that assign them.

One vocabulary at every N and in both selection families. The TOKENS are code because every reader
switches on them; the THRESHOLDS are `data/selection/families.yaml` -> `nvoice_settings.ROLES`.

R1 (ruling R1(a)) is the ruled runner: IOIs no longer than a 16th, the last note to the bar end
counted, covering half the bar. The revision-2 ONSET runner is kept beside it because fig3 was
selected under it before R1 was ruled, and a population is read under the criterion that chose it.
"""
from __future__ import annotations

from typing import Sequence

from nvoice_settings import EPS, ROLES


# --- roles (one vocabulary at every N) ------------------------------------------------------------
# The tokens stay CODE: every reader switches on them, and a YAML re-spelling could only drift. The
# THRESHOLDS that assign them are `data/selection/families.yaml` -> `ROLES` above.
ROLE_RUNNER = "R"

ROLE_ONSET_RUNNER = "R'"       # onset-dense but not an R1 runner; never counted as R

ROLE_COMPANION = "C"

ROLE_HELD = "H"

ROLE_TACET = "T"

SIXTEENTH = ROLES.runner_ioi_max             # the ruled runner note value (R1)

R1_COVERAGE_MIN = ROLES.r1_coverage_min      # R1: IOIs <= a 16th cover half the bar

ONSET_RUNNER_SLOT_SHARE = ROLES.onset_runner_slot_share

ONSET_RUNNER_UNIT_SHARE = ROLES.onset_runner_unit_share

HELD_COVERAGE_MIN = ROLES.held_coverage_min

HELD_SLOTS_PER_ONSET = ROLES.held_slots_per_onset

CURRENCY_IOI_MAX = ROLES.currency_ioi_max

MIN_GATE = ROLES.min_gate

def runner_r1(onsets: Sequence[float], start: float, end: float) -> bool:
    """R1: time covered by IOIs <= a 16th (the last onset to the bar end counted) is >= half the bar."""
    if not onsets:
        return False
    gaps = [b - a for a, b in zip(onsets, onsets[1:])] + [end - onsets[-1]]
    return sum(g for g in gaps if g <= SIXTEENTH + EPS) >= R1_COVERAGE_MIN * (end - start) - EPS

def onset16_runner(onsets: Sequence[float], bar_len: float) -> bool:
    """Revision 2's FIGURAL-SELECTION runner (wf1 texture.py role_abs): onsets fill half the bar's 16th slots
    and half the in-bar IOIs are <= a 16th. It chose fig3 before R1 was ruled; it is a selection statistic only."""
    if len(onsets) < 2:
        return False
    iois = [b - a for a, b in zip(onsets, onsets[1:])]
    fast = sum(1 for x in iois if x <= SIXTEENTH + EPS) / len(iois)
    return len(onsets) >= ONSET_RUNNER_SLOT_SHARE * bar_len / SIXTEENTH - EPS and fast >= ONSET_RUNNER_UNIT_SHARE

def onset_role(onset_count: int, coverage: float, unit_share: float, slots: float) -> str:
    """Revision 2's per-bar onset role (texload.role_of)."""
    if onset_count == 0:
        return ROLE_HELD if coverage >= HELD_COVERAGE_MIN else ROLE_TACET
    if onset_count >= ONSET_RUNNER_SLOT_SHARE * slots - EPS and unit_share >= ONSET_RUNNER_UNIT_SHARE:
        return ROLE_RUNNER
    if onset_count <= max(1, round(slots / HELD_SLOTS_PER_ONSET)):  # lawcheck: L028 slots is a COUNT (bar / currency unit); revision 2's corpus role test, a measurement, not a musical decision
        return ROLE_HELD
    return ROLE_COMPANION

def bar_role(onset_role_: str, runner: bool) -> str:
    """R1 decides R; an onset-runner that is not an R1 runner is R', kept out of R/C/H/T."""
    if runner:
        return ROLE_RUNNER
    return ROLE_ONSET_RUNNER if onset_role_ == ROLE_RUNNER else onset_role_
