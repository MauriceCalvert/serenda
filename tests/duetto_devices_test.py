# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""Falsifiable fixtures for the duetto/duetto device engine (duetto_genre.md S3-S4).

Each device ships the fixtures it MUST reject (CLAUDE.md Testing): Device A carries the mirror
stretto onto the pair; the spec invariants bind a mirror_stretto to a delay and an exchange to a
certified interval; the mirror-stretto renders its follower as the certified inversion; the interval
lift seats the CS at the certified shift; and the attestation refuses a duetto whose OWED device --
scheduled by the brief AND certified by the subject -- was never placed or did not sound (#0370), with a
refuse/hold pair per owed device (mirror stretto, self-stretto, each exchange interval).

M010 / #0284 review-gate (E007): the `genre="duetto"` here is CLEARED, not a hard-code to
parameterise. The devices under test -- mirror/self stretto, invertible-counterpoint interval
lift, the pseudo-third voice -- are the double-counterpoint TECHNIQUES the duetto is the genre
built to exhibit, and none of these fixtures reads the genre name: `attest_devices` and the plan
invariants judge the SCHEDULE and the notes. Re-examined 2026-09-22, when the operator re-opened
exchange and mirror stretto for the INVENTION (#0496 axis 1) and the duetto stopped being the only
declarer -- the fixtures are unaffected and stay as they are, because parameterising a name none
of them reads would add nothing. Examined and kept.
"""
import dataclasses
from fractions import Fraction

import pytest
import yaml

from common.constants import _ROOT
from common.testing.dto_builders import (
    a_brief, a_entry_spec, a_episode_spec, a_grid, a_note, a_pair, a_plan, a_slot,
)
from theory.harmony_degrees import melodic_inversion

_Q = Fraction(1, 4)


# --- Device A: the pair carries the mirror stretto -------------------------------------------

def check_pair_from_survivor_carries_inversion_stretto_offsets() -> None:
    """A grail manifest row's `inversion_stretto_offsets` reaches the built pair (Device A). A build
    that dropped the field (the pre-Device-A behaviour) would leave the tuple empty on a grail row."""
    from subject_generator.subject_dcp_render import pair_from_survivor
    manifest_path = _ROOT / "data" / "counterpoint" / "subjects" / "4-4_1bar_bar_2v" / "subject_prizes.yaml"
    manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
    # Select a grail row by the PROPERTY under test, not a hard-coded stem: the committed
    # library is re-swept (ce988511), so a fixed stem drifts. A grail carries the field.
    row = next(r for r in manifest["prizes"] if r.get("inversion_stretto_offsets"))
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
    # The lead also carries cs1's tail under the follower's overhang (#0500), so voice 0's
    # octave list is that much longer; the follower's is the subject's own length.
    from counterpoint.stretto_tail import cs1_tail
    lead_octs = octs + [4] * len(cs1_tail(pair=pair, delay=_Q)[0])
    spec = a_entry_spec(
        bar=1, treatment="mirror_stretto", delay=_Q, entry_bars=1,
        lead_voice=0, octaves={0: lead_octs, 1: octs})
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
    manifest_path = _ROOT / "data" / "counterpoint" / "subjects" / "4-4_1bar_bar_2v" / "subject_prizes.yaml"
    manifest = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
    # Select a grail row by the certified profile it must carry, not a hard-coded stem (the
    # committed library is re-swept, so a fixed stem drifts).
    row = next(r for r in manifest["prizes"] if r.get("inversion_shifts"))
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
    no octave seats clean -- it NEVER returns the CS unchanged. Here a genuinely tenth-invertible
    pairing seats, and the lifted degrees carry the tenth's +2 diatonic-class shift.

    Corrected 2026-09-15. This fixture used to pair the subject with a CS in parallel THIRDS below
    and called it "tenth-invertible by construction". It is not: at the tenth a third inverts to an
    octave, so the lift was the subject itself in parallel octaves at every seat and the function
    rightly declined -- while `if lifted is not None` let the check pass on zero assertions."""
    from counterpoint.episode_exchange import seated_at_interval
    lifted = seated_at_interval(
        subject=_EXCHANGE_SUBJECT, cs=_EXCHANGE_CS, interval=10, key="C", metre=(4, 4),
        voice_ranges={0: (29, 100), 1: (29, 100)})
    assert lifted is not None, "a tenth-invertible pairing in a generous compass must seat"
    # the tenth's shift is 9 diatonic steps == +2 mod 7, so each CS degree steps up a third
    expected = [((d - 1 + 2) % 7) + 1 for d in _EXCHANGE_CS[0]]
    assert list(lifted[0]) == expected, (
        f"lifted CS degrees {list(lifted[0])} do not carry the tenth's +2 shift {expected}"
    )
    assert list(lifted[0]) != list(_EXCHANGE_CS[0]), "the lift returned the CS unchanged"


def check_seated_at_interval_declines_when_no_octave_seats() -> None:
    """REJECT: the SAME pairing that seats above, with the lifted voice's compass capped at MIDI 55.
    Its lowest clean seat (C-B-B-A over the subject) is then out of range, the higher octaves more
    so, and the lower octaves cross below the subject -- so the lift must DECLINE (None) rather than
    seat an out-of-compass or crossing line. The cap alone is what changed."""
    from counterpoint.episode_exchange import seated_at_interval
    assert seated_at_interval(
        subject=_EXCHANGE_SUBJECT, cs=_EXCHANGE_CS, interval=10, key="C", metre=(4, 4),
        voice_ranges={0: (29, 100), 1: (29, 55)}) is None


# Subject C-D-E-F rising; CS A-G-G-F below it in contrary/oblique motion. The verticals are a 3rd,
# 5th, 6th and octave, which invert at the tenth to an octave, 6th, 5th and 3rd: consonant, and no
# two perfect intervals in a row either way.
_EXCHANGE_SUBJECT = ([1, 2, 3, 4], [_Q, _Q, _Q, _Q], [0, 1, 2, 3], 3)
_EXCHANGE_CS = ([6, 5, 5, 4], [_Q, _Q, _Q, _Q], [-2, -3, -3, -4], 3)


# --- S4.2 attestation: the schedule INTERSECTED with the subject's certification (#0370) ------
# A device the brief schedules AND the subject certifies is OWED: it must be placed and must sound.
# Each owed device ships a refuse/hold pair; a scheduled device the subject does not certify is not owed.

_BAR = Fraction(1)
_CERTIFIED_OFFSETS = ((_Q, 0.5, 1.0),)   # (offset, overlap, quality): the gate reads presence, not quality


def _certified_pair(*, invertible_at: tuple[int, ...] = (), stretto: bool = False, mirror: bool = False):
    """The fixture pair certifying exactly the named capabilities, nothing else."""
    return dataclasses.replace(
        a_pair(), invertible_at=invertible_at,
        stretto_offsets=_CERTIFIED_OFFSETS if stretto else (),
        inversion_stretto_offsets=_CERTIFIED_OFFSETS if mirror else (),
    )


def _mirror_brief():
    return dataclasses.replace(a_brief(genre="duetto"), deploy_mirror_stretto=True)


def _mirror_plan():
    entry = a_entry_spec(bar=1, treatment="mirror_stretto", delay=_Q, entry_bars=2, lead_voice=0)
    return a_plan(total_bars=4, entries=[entry], cadences=[], bar_length=_BAR)


def _exchange_brief(*, stretto: str = "none"):
    """The duetto's own exchange schedule (duetto.yaml: 8, 10, 12) at the given stretto level."""
    return dataclasses.replace(a_brief(genre="duetto", stretto=stretto), deploy_exchange=(8, 10, 12))


def _exchange_episode(*, interval: int):
    """A one-bar bar-1 episode exhibiting `interval`, exchanging from its first repetition."""
    return dataclasses.replace(
        a_episode_spec(start_bar=1, bars=1), exchange_interval=interval, exchange_at=0)


def _exchange_plan(*, interval: int, entries=None):
    return a_plan(
        total_bars=2, entries=entries if entries is not None else [],
        episodes=[_exchange_episode(interval=interval)], cadences=[], bar_length=_BAR)


def _bar_one_vertical(*, upper: int):
    """Bar 1 as two held voices over a C4 bass: `upper` 76 (E5) is a major TENTH (class 4), 79 (G5) a
    TWELFTH (class 7)."""
    return [
        a_note(pitch=upper, onset=Fraction(0), duration=_BAR, voice=0),
        a_note(pitch=60, onset=Fraction(0), duration=_BAR, voice=1),
    ]


def check_attestation_refuses_a_mirror_stretto_that_did_not_sound() -> None:
    """The attestation REFUSES when a scheduled mirror stretto is not recovered in the notes -- here
    the follower copies the leader's direction (a self-stretto, not a mirror)."""
    from checker.device_attest import attest_devices
    brief, plan = _mirror_brief(), _mirror_plan()
    # leader RISES; follower (voice 1) also RISES at the delay -> NOT an inversion.
    notes = [
        a_note(pitch=60, onset=Fraction(0), duration=_Q, voice=0),
        a_note(pitch=64, onset=_Q, duration=_Q, voice=0),
        a_note(pitch=72, onset=_Q, duration=_Q, voice=1),      # follower enters at delay 1/4
        a_note(pitch=76, onset=Fraction(1, 2), duration=_Q, voice=1),  # ...and RISES too
    ]
    verdict = attest_devices(brief=brief, plan=plan, notes=notes, pair=_certified_pair(mirror=True))
    assert not verdict.holds, "the attestation passed a mirror stretto whose follower did not invert"


def check_attestation_holds_on_a_real_mirror_stretto() -> None:
    """The converse: a follower that enters at the delay and INVERTS the leader's direction holds."""
    from checker.device_attest import attest_devices
    brief, plan = _mirror_brief(), _mirror_plan()
    notes = [
        a_note(pitch=60, onset=Fraction(0), duration=_Q, voice=0),
        a_note(pitch=64, onset=_Q, duration=_Q, voice=0),          # leader RISES
        a_note(pitch=72, onset=_Q, duration=_Q, voice=1),          # follower enters at 1/4
        a_note(pitch=67, onset=Fraction(1, 2), duration=_Q, voice=1),   # ...and FALLS (inverted)
    ]
    verdict = attest_devices(brief=brief, plan=plan, notes=notes, pair=_certified_pair(mirror=True))
    assert verdict.holds, f"a genuine mirror stretto was refused: {[v.reason for v in verdict.failures]}"


def _repeated_head_notes(*, follower_second_move: int) -> list:
    """A leader whose head REPEATS its opening pitch and then rises a third (C4 C4 E4), and a follower at the
    delay that repeats its own opening pitch and then moves by *follower_second_move* semitones."""
    return [
        a_note(pitch=60, onset=Fraction(0), duration=_Q, voice=0),
        a_note(pitch=60, onset=_Q, duration=_Q, voice=0),
        a_note(pitch=64, onset=Fraction(1, 2), duration=_Q, voice=0),
        a_note(pitch=72, onset=_Q, duration=_Q, voice=1),
        a_note(pitch=72, onset=Fraction(1, 2), duration=_Q, voice=1),
        a_note(pitch=72 + follower_second_move, onset=Fraction(3, 4), duration=_Q, voice=1),
    ]


def check_attestation_holds_on_a_mirror_stretto_of_a_repeated_note_head() -> None:
    """#0388 HOLD: prize_C_16_17's head repeats its opening pitch (levels 0, 0, 2, ...). Its mirror repeats and
    then FALLS where the leader rises. The first move had been a repeat in both lines, so every such entry was
    refused as having no move to test."""
    from checker.device_attest import attest_devices
    notes = _repeated_head_notes(follower_second_move=-5)
    verdict = attest_devices(brief=_mirror_brief(), plan=_mirror_plan(), notes=notes,
                             pair=_certified_pair(mirror=True))
    assert verdict.holds, f"a mirror of a repeated-note head was refused: {[v.reason for v in verdict.failures]}"


def check_attestation_refuses_a_same_direction_follower_of_a_repeated_note_head() -> None:
    """#0388 MUST-REJECT: past the repeat, a follower that RISES with the leader is a self-stretto, not a mirror."""
    from checker.device_attest import attest_devices
    notes = _repeated_head_notes(follower_second_move=4)
    verdict = attest_devices(brief=_mirror_brief(), plan=_mirror_plan(), notes=notes,
                             pair=_certified_pair(mirror=True))
    assert not verdict.holds, "the attestation passed a same-direction follower of a repeated-note head"


def check_attestation_refuses_a_certified_mirror_stretto_that_was_never_placed() -> None:
    """REFUSE: the mirror stretto is scheduled and certified but no mirror_stretto entry reached the
    plan -- an owed device the planner never placed is a failed grail, not a vacuous pass."""
    from checker.device_attest import attest_devices
    plan = a_plan(total_bars=4, entries=[], cadences=[], bar_length=_BAR)
    verdict = attest_devices(brief=_mirror_brief(), plan=plan, notes=[], pair=_certified_pair(mirror=True))
    assert [v.device for v in verdict.failures] == ["mirror_stretto"], verdict.failures


def check_attestation_refuses_an_exchange_whose_interval_never_sounds() -> None:
    """REFUSE (Device B, the owed exchange pair): a certified, placed 12th exchange whose episode
    sounds only a tenth -- the 12th's fifth class never sounds, so the interval did not seat."""
    from checker.device_attest import attest_devices
    verdict = attest_devices(
        brief=_exchange_brief(), plan=_exchange_plan(interval=12),
        notes=_bar_one_vertical(upper=76), pair=_certified_pair(invertible_at=(12,)))
    assert [v.device for v in verdict.failures] == ["exchange@12"], verdict.failures


def check_attestation_holds_on_an_exchange_that_sounds() -> None:
    """HOLD: the same placed 12th exchange whose episode sounds a real twelfth (G5 over C4)."""
    from checker.device_attest import attest_devices
    verdict = attest_devices(
        brief=_exchange_brief(), plan=_exchange_plan(interval=12),
        notes=_bar_one_vertical(upper=79), pair=_certified_pair(invertible_at=(12,)))
    assert verdict.holds, [v.reason for v in verdict.failures]


def check_attestation_refuses_a_certified_exchange_interval_with_no_episode() -> None:
    """REFUSE (#0370 hole 1): the brief schedules 8/10/12, the subject certifies the 10th AND the 12th,
    and the plan exhibits only the 10th (which sounds). The certified 12th never got an episode -- the
    old gate skipped it and passed."""
    from checker.device_attest import attest_devices
    verdict = attest_devices(
        brief=_exchange_brief(), plan=_exchange_plan(interval=10),
        notes=_bar_one_vertical(upper=76), pair=_certified_pair(invertible_at=(10, 12)))
    assert [v.device for v in verdict.failures] == ["exchange@12"], verdict.failures


def check_attestation_does_not_owe_an_uncertified_exchange_interval() -> None:
    """HOLD: the same plan and notes with a subject certified at the 10th only. The scheduled 8th and
    12th are not owed -- a subject cannot exhibit what it does not certify -- and the owed 10th sounds."""
    from checker.device_attest import attest_devices
    verdict = attest_devices(
        brief=_exchange_brief(), plan=_exchange_plan(interval=10),
        notes=_bar_one_vertical(upper=76), pair=_certified_pair(invertible_at=(10,)))
    assert verdict.holds, [v.reason for v in verdict.failures]


def check_attestation_refuses_an_exhibited_self_stretto_that_was_never_placed() -> None:
    """REFUSE (#0370 hole 2): the brief exhibits stretto (`stretto: required`, duetto.yaml) and the
    subject certifies an offset, but no stretto entry reached the plan (e.g. the peroration landed on a
    structural arrival). The old gate attested only the stretto entries that existed, so it passed."""
    from checker.device_attest import attest_devices
    verdict = attest_devices(
        brief=_exchange_brief(stretto="required"), plan=_exchange_plan(interval=10),
        notes=_bar_one_vertical(upper=76), pair=_certified_pair(invertible_at=(10,), stretto=True))
    assert [v.device for v in verdict.failures] == ["self_stretto"], verdict.failures


def check_attestation_holds_on_a_placed_self_stretto_that_sounds() -> None:
    """HOLD: the same exhibition with a bar-2 stretto entry whose follower enters at the certified
    1/4 delay."""
    from checker.device_attest import attest_devices
    entry = a_entry_spec(bar=2, treatment="stretto", delay=_Q, entry_bars=1, lead_voice=0)
    notes = _bar_one_vertical(upper=76) + [
        a_note(pitch=72, onset=_BAR, duration=_Q, voice=0),                 # leader at bar 2
        a_note(pitch=74, onset=_BAR + _Q, duration=_Q, voice=0),
        a_note(pitch=60, onset=_BAR + _Q, duration=_Q, voice=1),            # follower 1/4 later
        a_note(pitch=62, onset=_BAR + 2 * _Q, duration=_Q, voice=1),
    ]
    verdict = attest_devices(
        brief=_exchange_brief(stretto="required"), plan=_exchange_plan(interval=10, entries=[entry]),
        notes=notes, pair=_certified_pair(invertible_at=(10,), stretto=True))
    assert verdict.holds, [v.reason for v in verdict.failures]


def _delayed_entry_notes(*, follower: int) -> list:
    """A bar-1 leader (part 0) that RISES and, one certified delay later, a follower in part *follower* that FALLS:
    a true imitation at the delay, and a true inversion, whichever part sounds it."""
    return [
        a_note(pitch=72, onset=Fraction(0), duration=_Q, voice=0),
        a_note(pitch=76, onset=_Q, duration=_Q, voice=0),
        a_note(pitch=60, onset=_Q, duration=_Q, voice=follower),
        a_note(pitch=55, onset=Fraction(1, 2), duration=_Q, voice=follower),
    ]


@pytest.mark.parametrize("mirror", [False, True], ids=["self_stretto", "mirror_stretto"])
def check_a_delayed_entry_follower_outside_its_seated_parts_is_refused(mirror: bool) -> None:
    """MUST-REJECT (nvoice_parts.md S10.6 item 122): the follower is the part the plan SEATED beside the lead (the
    entry's `octaves` keys), never whichever other part sounds. An entry seating parts {0, 1} over which only parts
    0 and 2 sound is refused as one voice sounding -- reading any other sounding part would accept part 2. The
    control: the same notes in the seated part 1 hold."""
    from checker.device_attest_recover import recover_delayed_imitation
    entry = a_entry_spec(bar=1, treatment="mirror_stretto" if mirror else "stretto", delay=_Q, entry_bars=1,
                         lead_voice=0, octaves={0: [0], 1: [0]})
    outside = recover_delayed_imitation(entry=entry, notes=_delayed_entry_notes(follower=2), bar_length=_BAR,
                                        mirror=mirror)
    assert not outside.holds, "a follower in an unseated part was taken for the entry's follower"
    assert "only one voice sounds" in outside.reason
    seated = recover_delayed_imitation(entry=entry, notes=_delayed_entry_notes(follower=1), bar_length=_BAR,
                                       mirror=mirror)
    assert seated.holds, seated.reason


def check_attestation_does_not_owe_a_self_stretto_the_brief_leaves_optional() -> None:
    """HOLD: `stretto: optional` does not exhibit stretto, so a certified offset with no stretto entry
    is not owed -- only `required` owes it."""
    from checker.device_attest import attest_devices
    verdict = attest_devices(
        brief=_exchange_brief(stretto="optional"), plan=_exchange_plan(interval=10),
        notes=_bar_one_vertical(upper=76), pair=_certified_pair(invertible_at=(10,), stretto=True))
    assert verdict.holds, [v.reason for v in verdict.failures]


def _duetto_genre() -> dict:
    """The shipped duetto genre file, as the resolver's merged dict starts from it."""
    return yaml.safe_load((_ROOT / "data" / "genres" / "duetto.yaml").read_text(encoding="utf-8"))


def check_stretto_expected_is_refused_after_its_merge_into_required() -> None:
    """REFUSE: `expected` was merged into `required` (operator ruling 2026-09-28) and is no longer a
    stretto level, so a genre or recorded brief still naming it fails loudly at resolve instead of
    silently dropping the self-stretto the publish attestation owes."""
    from composition_model.imitative import ImitativeModel
    with pytest.raises(ValueError, match="stretto must be in"):
        ImitativeModel().resolve_knobs(merged={**_duetto_genre(), "stretto": "expected"}, thematic_voices=2)


def check_duetto_resolves_at_the_required_stretto_level() -> None:
    """HOLD: the shipped duetto resolves, at `required` -- the level that owes the self-stretto."""
    from composition_model.imitative import ImitativeModel
    assert ImitativeModel().resolve_knobs(merged=_duetto_genre(), thematic_voices=2).stretto == "required"


# --- Device D: the pseudo-third voice (S3.3a) -------------------------------------------------
# The checker tolerates the double-stop by reading its head; the double is certified clean at
# GENERATION (parallels dropped); and the double is a diatonic third above the subject.

def check_split_by_voice_collapses_a_chord_to_its_head() -> None:
    """A co-onset equal-duration double-stop (Device D) collapses to its LOWEST member -- the head
    the checker reads -- so every vertical check sees the subject line, not the added third."""
    from checker.piece_checker_timeline import _split_by_voice
    notes = [
        a_note(pitch=60, onset=Fraction(0), duration=_Q, voice=0),   # subject (head)
        a_note(pitch=64, onset=Fraction(0), duration=_Q, voice=0),   # the pseudo-third, a 3rd above
        a_note(pitch=48, onset=Fraction(0), duration=_Q, voice=1),
    ]
    by_voice = _split_by_voice(notes)
    assert [n.pitch for n in by_voice[0]] == [60], "the chord did not collapse to its head"
    assert [n.pitch for n in by_voice[1]] == [48]


def check_split_by_voice_rejects_a_partial_overlap() -> None:
    """The chord tolerance is NARROW: only an equal-duration co-onset pair is a chord. A partial
    overlap (distinct onsets, durations overlapping) is still the D008 renderer bug the assert names."""
    from checker.piece_checker_timeline import _split_by_voice
    notes = [
        a_note(pitch=60, onset=Fraction(0), duration=_Q, voice=0),       # 0 .. 1/4
        a_note(pitch=64, onset=Fraction(1, 8), duration=_Q, voice=0),    # 1/8 .. 3/8 -- overlaps
    ]
    with pytest.raises(AssertionError, match="overlapping notes|monophonic"):
        _split_by_voice(notes)


def check_split_by_voice_rejects_an_unequal_duration_simultaneity() -> None:
    """A co-onset pair of UNEQUAL duration is a partial overlap, not a chord -- still refused (D008)."""
    from checker.piece_checker_timeline import _split_by_voice
    notes = [
        a_note(pitch=60, onset=Fraction(0), duration=_Q, voice=0),
        a_note(pitch=64, onset=Fraction(0), duration=Fraction(1, 8), voice=0),
    ]
    with pytest.raises(AssertionError, match="unequal duration|monophonic"):
        _split_by_voice(notes)


def check_pseudo_third_drops_a_double_that_parallels_the_bass() -> None:
    """Certify-at-generation (S3.3a): a double moving in parallel OCTAVES with a real voice is
    DROPPED (the texture recedes to two lines), so the piece never ships the parallel perfect."""
    from episode.pseudo_third import _drop_parallels
    # double 72->74 over bass 60->62: an octave, both rising a tone -> parallel octaves.
    double = [
        a_note(pitch=72, onset=Fraction(0), duration=_Q, voice=0),
        a_note(pitch=74, onset=_Q, duration=_Q, voice=0),
    ]
    bass = [
        a_note(pitch=60, onset=Fraction(0), duration=_Q, voice=1),
        a_note(pitch=62, onset=_Q, duration=_Q, voice=1),
    ]
    kept = _drop_parallels(candidates=double, real_notes=bass)
    assert _Q not in [n.onset for n in kept], "the parallel-octave double was not dropped"


def check_pseudo_third_holds_a_clean_double() -> None:
    """The converse: a double in parallel SIXTHS (an imperfect consonance) is legal and is kept --
    the certify drops only the perfect-parallel doubles, never a clean one."""
    from episode.pseudo_third import _drop_parallels
    # double 69->71 over bass 60->62: a major sixth throughout -> imperfect, legal.
    double = [
        a_note(pitch=69, onset=Fraction(0), duration=_Q, voice=0),
        a_note(pitch=71, onset=_Q, duration=_Q, voice=0),
    ]
    bass = [
        a_note(pitch=60, onset=Fraction(0), duration=_Q, voice=1),
        a_note(pitch=62, onset=_Q, duration=_Q, voice=1),
    ]
    kept = _drop_parallels(candidates=double, real_notes=bass)
    assert len(kept) == 2, "a clean parallel-sixths double was dropped"


def check_pseudo_third_double_is_a_diatonic_tenth_above_the_lower_line() -> None:
    """The double is a diatonic TENTH above the lower line, in that line's OWN voice (a double-stop),
    spelled in-key -- Fux's third part in tenths, the certified invertible interval (S3.3a)."""
    from episode.pseudo_third import _candidates_from_seeds
    from episode.render_grids_pitch import _pl_to_midi
    from theory.harmony import MAJOR_SCALE_ST, parse_key
    root_pc, _mode = parse_key(key="C")
    base_pos, pl, lv = 35, 0, 0
    _d, _o, low_midi = _pl_to_midi(pl=pl, base_pos=base_pos, root_pc=root_pc, scale=MAJOR_SCALE_ST)
    _sd, _o2, exp_midi = _pl_to_midi(pl=pl + 9, base_pos=base_pos, root_pc=root_pc, scale=MAJOR_SCALE_ST)
    grid = a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(1)),))
    doubles = _candidates_from_seeds(
        seeds=[(Fraction(0), _Q, pl, base_pos, lv)],
        key="C", harmonic_grid=grid, register={0: (29, 100), 1: (29, 100)},
    )
    assert len(doubles) == 1, "the clean double was not emitted"
    got = doubles[0]
    assert got.voice == lv, "the double is not in the doubled line's own voice"
    assert got.pitch == exp_midi, f"the double {got.pitch} is not the diatonic tenth above {low_midi}"
    assert 15 <= got.pitch - low_midi <= 16, "the double is not a diatonic tenth above the lower line"


def check_pseudo_third_respects_the_compass_cap() -> None:
    """A double that would overflow the leader's own range is dropped, not shipped out of compass."""
    from episode.pseudo_third import _candidates_from_seeds
    from episode.render_grids_pitch import _pl_to_midi
    from theory.harmony import MAJOR_SCALE_ST, parse_key
    root_pc, _mode = parse_key(key="C")
    base_pos, pl, lv = 35, 0, 0
    _sd, _o, subj_midi = _pl_to_midi(pl=pl, base_pos=base_pos, root_pc=root_pc, scale=MAJOR_SCALE_ST)
    grid = a_grid(slots=(a_slot(start=Fraction(0), end=Fraction(1)),))
    # A ceiling one below the subject forces the third above out of compass -> dropped.
    doubles = _candidates_from_seeds(
        seeds=[(Fraction(0), _Q, pl, base_pos, lv)],
        key="C", harmonic_grid=grid, register={0: (29, subj_midi - 1)},
    )
    assert doubles == [], "an out-of-compass double was not dropped"


def check_pseudo_third_drops_an_orphan_double_off_the_real_attacks() -> None:
    """The seeds are read off the RAW per-rep grid, but a tie can merge the real lower-line attack a
    double shadowed into the previous note (render_finalise ties BEFORE appending the double). A
    double left at that now-absent onset has no head to chord with -- it would OVERLAP the sustained
    real note (D008). `_bind_to_real_attacks` drops it (the S3.3a recede-to-two-lines)."""
    from episode.pseudo_third import _bind_to_real_attacks
    # Real (post-tie) voice-1 line: one note sustained 0 .. 1/4 (the tie merged the 1/8 attack away).
    real = [a_note(pitch=40, onset=Fraction(0), duration=_Q, voice=1)]
    # A double seeded at 1/8 -- an onset the real voice no longer ATTACKS (it is mid-sustain there).
    orphan = [a_note(pitch=56, onset=Fraction(1, 8), duration=Fraction(1, 16), voice=1)]
    assert _bind_to_real_attacks(candidates=orphan, real_notes=real) == [], (
        "an orphan double off the real attacks was not dropped -- it would overlap the sustained note")


def check_pseudo_third_binds_a_double_to_its_heads_duration() -> None:
    """A double that DOES coincide with a real attack is kept and adopts that attack's DURATION, so it
    is a legal equal-duration double-stop the checker collapses to its head (checker.
    piece_checker_timeline._chord_head) -- never a co-onset pair of unequal duration (a D008 partial
    overlap)."""
    from episode.pseudo_third import _bind_to_real_attacks
    # Real attack at 1/4, duration 1/8 (a tie left it shorter than the raw grid's 1/4 seed).
    real = [a_note(pitch=41, onset=_Q, duration=Fraction(1, 8), voice=1)]
    # A co-onset double carrying the raw grid duration 1/4 (mismatched with its head).
    double = [a_note(pitch=57, onset=_Q, duration=_Q, voice=1)]
    bound = _bind_to_real_attacks(candidates=double, real_notes=real)
    assert len(bound) == 1, "the coincident double was dropped"
    assert bound[0].onset == _Q and bound[0].duration == Fraction(1, 8), (
        "the double did not adopt its head's duration")
    assert bound[0].pitch == 57, "the double's pitch changed"


def check_pseudo_third_bind_keeps_a_matching_double_untouched() -> None:
    """A double already co-onset AND equal-duration with its head is returned unchanged -- so a
    currently-clean episode's doubles are byte-identical (the bind is a filter, not a rewrite)."""
    from episode.pseudo_third import _bind_to_real_attacks
    real = [a_note(pitch=41, onset=_Q, duration=_Q, voice=1)]
    double = a_note(pitch=57, onset=_Q, duration=_Q, voice=1)
    bound = _bind_to_real_attacks(candidates=[double], real_notes=real)
    assert bound == [double], "a matching double was not passed through unchanged"


def _bar_35() -> list:
    """D/37 bar 35's left hand (the operator's ruling 2026-10-06): A3 -> F#2 -> E2 -> C2 -> C3 in sixteenths."""
    return [a_note(pitch=p, onset=k * Fraction(1, 16), duration=Fraction(1, 16), voice=1)
            for k, p in enumerate((57, 42, 40, 36, 48))]


def check_pseudo_third_drops_every_double_over_a_leap() -> None:
    """No double over a leap (must-reject): bar 35's tenths sit on F#2 (reached by a tenth), E2 (left by a third) and
    C2 (reached by a third) -- all three dropped, though F#2 -> E2 alone is a step."""
    from episode.pseudo_third import _drop_leapt
    real = _bar_35()
    doubles = [a_note(pitch=n.pitch + 15, onset=n.onset, duration=n.duration, voice=1) for n in real[1:4]]
    assert _drop_leapt(candidates=doubles, real_notes=real) == []


def check_pseudo_third_keeps_a_double_over_a_stepwise_line() -> None:
    """A head reached and left by a step keeps its double; a voice's first and last notes have no neighbour on that
    side, and a repeated pitch is no leap."""
    from episode.pseudo_third import _drop_leapt
    real = [a_note(pitch=p, onset=k * Fraction(1, 16), duration=Fraction(1, 16), voice=1)
            for k, p in enumerate((45, 43, 43, 41))]
    doubles = [a_note(pitch=n.pitch + 15, onset=n.onset, duration=n.duration, voice=1) for n in real]
    assert _drop_leapt(candidates=doubles, real_notes=real) == doubles
