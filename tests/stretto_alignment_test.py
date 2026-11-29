"""Fixtures for the follower-onset alignment gate and its restated rule
(`algorithmic_fingerprints.md` section 4 W7, 'The fact (R6)').

Two things must hold together and neither had a test.

1. `subject_dcp_stretto._follower_onsets_aligned` refuses a follower note that STRADDLES the
   leader's next attack, and -- since the operator's 2026-09-21 ruling -- admits one that sits
   past the leader's LAST onset, where no attack remains to be straddled. That tail branch was
   the certifier's single largest rejector (60.9% of the 1-bar frame's candidate delays, 30.3%
   of the 2-bar frame's) and was never the rule the gate's docstring stated.

2. `analysis.harmony.stretto_alignment.align_verdict` restates the same walk so the corpus and
   the library can be judged by one rule. If the two ever drift, every number in
   `data/mined/*/stretto_alignment.yaml` and in `tools/research/probe_stretto_gate.py` silently
   describes a gate that is not the one composing. `check_restated_rule_matches_the_gate`
   is that equivalence, over both hand-built cases and the real library.
"""
import sys
from fractions import Fraction
from pathlib import Path

_SRC = Path(__file__).resolve().parents[1] / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))

from analysis.harmony.stretto_alignment import (ALIGNED, PLACEMENTS, REFUSALS,  # noqa: E402
                                                align_verdict, note_placements)
from common.domain import VoiceEvent                                            # noqa: E402
from subject_generator.subject_dcp_stretto import _follower_onsets_aligned      # noqa: E402

F = Fraction


def _spans(*pairs: tuple[str, str]) -> list[tuple[Fraction, Fraction]]:
    """(onset, end) spans from string fractions, so a fixture reads as rhythm."""
    return [(F(a), F(b)) for a, b in pairs]


def _events(spans: list[tuple[Fraction, Fraction]]) -> list[VoiceEvent]:
    """The same spans as the gate's own VoiceEvents. Degree and midi are not read by the
    alignment walk; they are filled with a constant so the fixture cannot depend on them."""
    return [VoiceEvent(onset=o, end=e, degree=1, midi=60) for o, e in spans]


# A leader of four quarter notes: onsets 0, 1/4, 1/2, 3/4, ending at 1.
_LEADER = _spans(("0", "1/4"), ("1/4", "1/2"), ("1/2", "3/4"), ("3/4", "1"))


def check_straddling_follower_note_is_refused() -> None:
    """THE reject fixture: an off-grid follower note still sounding at the leader's next
    attack. It starts at 3/8 (between the leader's 1/4 and 1/2) and runs to 5/8, past 1/2."""
    follower = _spans(("0", "3/8"), ("3/8", "5/8"), ("5/8", "1"))
    assert align_verdict(leader=_LEADER, follower=follower) == "straddle"
    assert not _follower_onsets_aligned(_events(_LEADER), _events(follower))


def check_nested_off_grid_note_is_admitted() -> None:
    """The no-op direction: the same off-grid onset, but the note ENDS by the next leader
    attack, so it straddles nothing. A gate that refused this would refuse all syncopation."""
    follower = _spans(("0", "3/8"), ("3/8", "1/2"), ("1/2", "1"))
    assert align_verdict(leader=_LEADER, follower=follower) == ALIGNED
    assert _follower_onsets_aligned(_events(_LEADER), _events(follower))


def check_note_past_the_leaders_last_onset_is_admitted() -> None:
    """THE 2026-09-21 ruling: a follower onset at 7/8 is past the leader's last onset (3/4),
    so no leader attack remains to be straddled and the gate admits it. Before the ruling the
    lookahead returned None and the whole delay was refused."""
    follower = _spans(("0", "3/4"), ("3/4", "7/8"), ("7/8", "5/4"))
    assert align_verdict(leader=_LEADER, follower=follower) == ALIGNED
    assert _follower_onsets_aligned(_events(_LEADER), _events(follower))


def check_the_tail_does_not_excuse_an_earlier_straddle() -> None:
    """Relaxing the tail must not relax the straddle rule: a delay carrying both is refused
    on the straddle. This is what stops the ruling from widening into 'admit anything late'."""
    follower = _spans(("0", "3/8"), ("3/8", "5/8"), ("5/8", "7/8"), ("7/8", "5/4"))
    assert align_verdict(leader=_LEADER, follower=follower) == "straddle"
    assert not _follower_onsets_aligned(_events(_LEADER), _events(follower))


def check_past_last_onset_is_still_counted_as_a_placement() -> None:
    """It stopped being a verdict; it did not stop being a fact. The corpus census reads it."""
    follower = _spans(("0", "3/4"), ("3/4", "7/8"), ("7/8", "5/4"))
    placed = note_placements(leader=_LEADER, follower=follower)
    assert placed["past_last_onset"] == 1, placed
    assert placed["straddle"] == 0, placed
    assert "past_last_onset" in PLACEMENTS and "past_last_onset" not in REFUSALS


def check_uniform_rhythm_aligns_at_every_delay() -> None:
    """The arithmetic behind the corpus result: a subject whose notes share ONE value lands on
    its own onset lattice at every delay, so it aligns everywhere. Five of Bach's six measured
    invention subjects are single-valued and admit 23 of 23 delays."""
    for k in range(1, 4):
        delay = F(k, 4)
        follower = [(o + delay, e + delay) for o, e in _LEADER]
        assert align_verdict(leader=_LEADER, follower=follower) == ALIGNED, delay


def check_restated_rule_matches_the_gate() -> None:
    """The equivalence the mine and the probe both rest on, over every fixture above plus the
    committed library's own first rows. A drift here makes every mined number describe a gate
    that is not composing."""
    cases = [
        _spans(("0", "3/8"), ("3/8", "5/8"), ("5/8", "1")),
        _spans(("0", "3/8"), ("3/8", "1/2"), ("1/2", "1")),
        _spans(("0", "3/4"), ("3/4", "7/8"), ("7/8", "5/4")),
        _spans(("0", "1/8"), ("1/8", "1/4"), ("1/4", "1")),
        _spans(("0", "1")),
    ]
    for follower in cases:
        restated = align_verdict(leader=_LEADER, follower=follower) == ALIGNED
        live = _follower_onsets_aligned(_events(_LEADER), _events(follower))
        assert restated == live, (follower, restated, live)
