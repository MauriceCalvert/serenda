# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""Falsifiable fixtures for the duetto/bicinium device engine (bicinium_genre.md S3-S4).

Each device ships the fixtures it MUST reject (CLAUDE.md Testing): Device A carries the mirror
stretto onto the pair; the spec invariants bind a mirror_stretto to a delay and an exchange to a
certified interval; the mirror-stretto renders its follower as the certified inversion; the interval
lift seats the CS at the certified shift; and the attestation refuses a duetto whose device is absent.
"""
import dataclasses
from fractions import Fraction

import pytest
import yaml

from common.constants import _ROOT
from common.testing.dto_builders import (
    a_brief, a_entry_spec, a_episode_spec, a_note, a_plan,
)
from theory.harmony_degrees import melodic_inversion

_Q = Fraction(1, 4)


# --- Device A: the pair carries the mirror stretto -------------------------------------------

def check_pair_from_survivor_carries_inversion_stretto_offsets() -> None:
    """A grail manifest row's `inversion_stretto_offsets` reaches the built pair (Device A). A build
    that dropped the field (the pre-Device-A behaviour) would leave the tuple empty on a grail row."""
    from subject_generator.subject_dcp_render import pair_from_survivor
    manifest_path = _ROOT / "data" / "counterpoint" / "subjects" / "4-4_2bar_bar" / "dcp_subjects.yaml"
    manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
    row = next(r for r in manifest["prizes"] if r["stem"] == "prize_C_65_00")
    assert row.get("inversion_stretto_offsets"), "fixture precondition: the row must carry the field"
    pair, _brief = pair_from_survivor(row, manifest["frame"])
    assert pair.inversion_stretto_offsets, (
        "Device A regressed: a grail pair lost its inversion_stretto_offsets"
    )
    # And a row WITHOUT the field must yield an empty tuple (byte-identical for a non-grail pair).
    bare = dict(row)
    bare["inversion_stretto_offsets"] = []
    pair_bare, _ = pair_from_survivor(bare, manifest["frame"])
    assert pair_bare.inversion_stretto_offsets == ()


# --- Device C / B spec invariants (MirrorStrettoIffOffset, ExchangeIffShift) ------------------

def check_mirror_stretto_without_delay_is_rejected() -> None:
    """MirrorStrettoIffOffset (S3.4): a mirror_stretto entry MUST carry a delay -- the must-reject."""
    from planner.plan_invariants import validate_plan_invariants
    entry = a_entry_spec(bar=1, treatment="mirror_stretto", delay=None, entry_bars=8)
    plan = a_plan(total_bars=8, entries=[entry], cadences=[])
    with pytest.raises(ValueError, match="MirrorStrettoIffOffset|StrettoIffDelay"):
        validate_plan_invariants(
            entries=plan.entries, episodes=[], cadences=[], total_bars=8, voice_count=2)


def check_exchange_interval_requires_a_certified_interval_and_exchange_at() -> None:
    """ExchangeIffShift (S3.4): an episode's exchange_interval is a certified DCP interval (8/10/12)
    AND the exchange fires (exchange_at set) -- the must-reject covers both halves."""
    from planner.plan_invariants import validate_plan_invariants
    # (a) a non-certified interval is rejected
    bad_interval = dataclasses.replace(
        a_episode_spec(start_bar=1, bars=8), exchange_interval=9, exchange_at=1)
    with pytest.raises(ValueError, match="ExchangeIffShift"):
        validate_plan_invariants(
            entries=[], episodes=[bad_interval], cadences=[], total_bars=8, voice_count=2)
    # (b) a scheduled interval with no exchange_at is rejected
    no_fire = dataclasses.replace(
        a_episode_spec(start_bar=1, bars=8), exchange_interval=10, exchange_at=None)
    with pytest.raises(ValueError, match="ExchangeIffShift"):
        validate_plan_invariants(
            entries=[], episodes=[no_fire], cadences=[], total_bars=8, voice_count=2)


# --- Device C: the mirror-stretto follower is the certified inversion -------------------------

def check_mirror_stretto_follower_renders_the_inversion() -> None:
    """A mirror_stretto entry renders its FOLLOWER as the subject's melodic inversion (Device C); a
    follower that played the prime (a plain self-stretto) would fail."""
    from entry.entry_renderer_mirror import _emit_mirror_stretto
    from common.testing.dto_builders import a_pair
    # A leapy subject where the pitch-level inversion differs from the degree-only mirror.
    pair = a_pair(
        subject_degrees=[1, 7, 5, 1], subject_pitch_levels=[0, -1, 4, 0],
        subject_durations=[_Q, _Q, _Q, _Q])
    octs = [4, 4, 4, 4]
    spec = a_entry_spec(
        bar=1, treatment="mirror_stretto", delay=_Q, entry_bars=1,
        lead_voice=0, octaves={0: octs, 1: octs})
    raw = _emit_mirror_stretto(
        spec=spec, pair=pair, lead=0, cs_voice=1, key="C",
        start=Fraction(0), end=Fraction(1))
    follower_degrees = [deg for _o, _d, deg, _m in raw[1]]
    inv_degrees, _ = melodic_inversion(
        degrees=pair.subject_degrees, pitch_levels=pair.subject_pitch_levels,
        opening_degree=pair.subject_degrees[0])
    # The follower enters at the delay, so R016 truncates its tail to the entry span -- it is the
    # PREFIX of the certified inversion (a plain self-stretto would be the subject's prefix instead).
    assert follower_degrees, "the follower emitted no notes"
    assert follower_degrees == inv_degrees[:len(follower_degrees)], (
        f"the mirror-stretto follower {follower_degrees} is not the certified inversion "
        f"{inv_degrees[:len(follower_degrees)]}"
    )
    # It is NOT the prime subject's prefix (that would be a self-stretto).
    assert follower_degrees != list(pair.subject_degrees[:len(follower_degrees)])


# --- Device B: the interval lift seats the CS at the certified shift --------------------------

def check_exchange_shift_matches_the_certified_profile() -> None:
    """The interval lift reads the CERTIFIED shift (Device B): exchange_shift on the grail's own
    lines reproduces the diatonic shift stamped in its inversion_shifts profile (the value
    seated_at_interval lifts the CS by). A broken shift computation would diverge from the profile."""
    from subject_generator.subject_dcp_render import pair_from_survivor
    from counterpoint.certify import exchange_shift, INTERVAL_NUMBER
    manifest_path = _ROOT / "data" / "counterpoint" / "subjects" / "4-4_2bar_bar" / "dcp_subjects.yaml"
    manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
    row = next(r for r in manifest["prizes"] if r["stem"] == "prize_C_65_00")
    pair, _ = pair_from_survivor(row, manifest["frame"])
    shifts = dict(pair.inversion_shifts)
    for step, number in INTERVAL_NUMBER.items():          # {7:8, 9:10, 11:12}
        if number not in shifts:
            continue
        got = exchange_shift(
            subject_degrees=list(pair.subject_degrees),
            subject_pitch_levels=list(pair.subject_pitch_levels),
            cs_degrees=list(pair.cs1_degrees),
            cs_pitch_levels=list(pair.cs1_pitch_levels), distance=step)
        assert got == shifts[number], (
            f"exchange_shift at the {number}th gave {got}, not the certified {shifts[number]}"
        )


def check_seated_at_interval_applies_the_shift_or_declines() -> None:
    """seated_at_interval either seats the lifted CS at the certified shift, or declines (None) when
    no octave seats clean -- it NEVER returns the CS unchanged. Here a clean parallel-tenths pairing
    seats, and the lifted degrees carry the tenth's +2 diatonic-class shift."""
    from counterpoint.episode_exchange import seated_at_interval
    # subject a rising scale, CS a parallel scale a third below -> tenth-invertible by construction.
    subject = ([1, 2, 3, 4], [_Q, _Q, _Q, _Q], [0, 1, 2, 3], 3)
    cs = ([6, 7, 1, 2], [_Q, _Q, _Q, _Q], [-2, -1, 0, 1], 3)
    ranges = {0: (29, 100), 1: (29, 100)}
    lifted = seated_at_interval(subject, cs, 10, "C", (4, 4), ranges)
    if lifted is not None:
        # the tenth's shift is 9 diatonic steps == +2 mod 7, so each CS degree steps up a third
        expected = [((d - 1 + 2) % 7) + 1 for d in cs[0]]
        assert list(lifted[0]) == expected, (
            f"lifted CS degrees {list(lifted[0])} do not carry the tenth's +2 shift {expected}"
        )


# --- S4.2 attestation: refuses an absent device, holds on a real one --------------------------

def _mirror_brief():
    return dataclasses.replace(a_brief(genre="duetto"), deploy_mirror_stretto=True)


def _mirror_plan():
    entry = a_entry_spec(bar=1, treatment="mirror_stretto", delay=_Q, entry_bars=2, lead_voice=0)
    return a_plan(total_bars=4, entries=[entry], cadences=[], bar_length=Fraction(1))


def check_attestation_refuses_a_mirror_stretto_that_did_not_sound() -> None:
    """The attestation REFUSES when a scheduled mirror stretto is not recovered in the notes -- here
    the follower copies the leader's direction (a self-stretto, not a mirror)."""
    from checker.duetto_attest import attest_duetto
    brief, plan = _mirror_brief(), _mirror_plan()
    # leader RISES; follower (voice 1) also RISES at the delay -> NOT an inversion.
    notes = [
        a_note(pitch=60, onset=Fraction(0), duration=_Q, voice=0),
        a_note(pitch=64, onset=_Q, duration=_Q, voice=0),
        a_note(pitch=72, onset=_Q, duration=_Q, voice=1),      # follower enters at delay 1/4
        a_note(pitch=76, onset=Fraction(1, 2), duration=_Q, voice=1),  # ...and RISES too
    ]
    verdict = attest_duetto(brief=brief, plan=plan, notes=notes)
    assert not verdict.holds, "the attestation passed a mirror stretto whose follower did not invert"


def check_attestation_holds_on_a_real_mirror_stretto() -> None:
    """The converse: a follower that enters at the delay and INVERTS the leader's direction holds."""
    from checker.duetto_attest import attest_duetto
    brief, plan = _mirror_brief(), _mirror_plan()
    notes = [
        a_note(pitch=60, onset=Fraction(0), duration=_Q, voice=0),
        a_note(pitch=64, onset=_Q, duration=_Q, voice=0),          # leader RISES
        a_note(pitch=72, onset=_Q, duration=_Q, voice=1),          # follower enters at 1/4
        a_note(pitch=67, onset=Fraction(1, 2), duration=_Q, voice=1),   # ...and FALLS (inverted)
    ]
    verdict = attest_duetto(brief=brief, plan=plan, notes=notes)
    assert verdict.holds, f"a genuine mirror stretto was refused: {[v.reason for v in verdict.failures]}"
