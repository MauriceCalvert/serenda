# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""Device attestation for scheduled grail devices (bicinium_genre.md S4.2).

Deployed for every genre declaring the `duetto:` device-schedule block: the duetto, and the
INVENTION since the operator's 2026-09-22 ruling re-opening exchange and mirror stretto there
(#0496 axis 1). An invention publish therefore now owes the octave exchange its line frame
certifies on every row, and a mirror stretto wherever the drawn row certifies one.

The deploy-without-degrade rule (S4.1) proves a scheduled grail device was PLACED; this proves it
SURVIVES AUDIBLY IN THE NOTES -- the mirror stretto, the self-stretto, and each certified voice
EXCHANGE -- and REFUSES (the Verdict reads not-green) rather than passing vacuously when a scheduled
device did not sound. Modelled on the prelude round-trip gate (analysis.proof.roundtrip_vm, retired
2026-09-15; its refuse-rather-than-pass discipline lives on here). A STANDALONE publish gate
(operator ruling 2026-08-23: not a universal PIECE_FAULT_KIND), wired beside E010's
assert_audition_clean in publisher.publish, so a piece whose scheduled device did not sound throws
before render.

It attests the SCHEDULE INTERSECTED WITH THE SUBJECT'S CERTIFICATION, not what the plan happened to
place (#0370): a device the brief schedules AND the drawn pair certifies is OWED, and an owed device the
planner never placed refuses exactly like one it placed that did not sound.
  - mirror stretto: owed when `deploy_mirror_stretto` and the pair certifies `inversion_stretto_offsets`;
  - self-stretto: owed when the brief EXHIBITS stretto (`required`) and the pair certifies
    `stretto_offsets`;
  - voice exchange: every interval of `deploy_exchange` the pair certifies (`invertible_at`) is owed an
    episode, and at least one of its episodes must sound the interval's vertical class.
Every PLACED stretto / mirror_stretto entry is recovered whether owed or not. `pseudo_third_voice` and
`implied_polyphony` are UNATTESTED and do not trigger the gate (operator ruling 2026-09-15, #0370): the
design gives no falsifiable surface criterion for them, and Device D recedes to two lines by design.

The per-device recovery lives in checker.device_attest_recover (M008 split); this owns the owed-device
enumeration and the whole-piece verdict.
"""
from __future__ import annotations

from dataclasses import dataclass

from common.constants import VALID_STRETTO
from common.domain import EntrySpec, EpisodeSpec, FormalPlan, GeneratedSubjectPair, Note, ResolvedBrief
from checker.device_attest_recover import (
    DeviceVerdict,
    recover_delayed_imitation,
    recover_exchange,
)

# The brief `stretto` level (grammar.md ResolvedBrief) under which the piece EXHIBITS the self-stretto,
# so a certified one is owed. `optional` may omit it and `none` never shows it. (`expected` was this
# same level and was merged into it, 2026-09-28.)
_EXHIBITED_STRETTO: str = "required"


@dataclass(frozen=True)
class AttestationVerdict:
    """The whole piece's device attestation. `holds` is True iff EVERY owed or placed device's
    signature was recovered AND at least one device was attested (it refuses vacuously: an empty verdict
    list is a device-scheduled piece whose devices were never deployed, which is a failed piece)."""
    verdicts: tuple[DeviceVerdict, ...]

    @property
    def holds(self) -> bool:
        return bool(self.verdicts) and all(v.holds for v in self.verdicts)

    @property
    def failures(self) -> tuple[DeviceVerdict, ...]:
        return tuple(v for v in self.verdicts if not v.holds)


def _attest_delayed_imitation(
    *, treatment: str, owed: bool, plan: FormalPlan, notes: list[Note],
) -> list[DeviceVerdict]:
    """Recover every placed entry of one delay-bearing device treatment (stretto / mirror_stretto);
    refuse when the device is OWED (scheduled and certified) but the planner placed no entry of it."""
    mirror: bool = treatment == "mirror_stretto"
    entries: list[EntrySpec] = [e for e in plan.entries if e.treatment == treatment]
    verdicts: list[DeviceVerdict] = [
        recover_delayed_imitation(entry=e, notes=notes, bar_length=plan.bar_length, mirror=mirror)
        for e in entries
    ]
    if owed and not entries:
        verdicts.insert(0, DeviceVerdict(
            "mirror_stretto" if mirror else "self_stretto", False,
            f"the device is scheduled and the subject certifies it, but no {treatment} entry reached the "
            f"plan -- the planner never placed it (entry_planner_treatment.treatment_for refuses it on a "
            f"structural arrival); fix the placement, not the gate",
        ))
    return verdicts


def _attest_exchange_interval(
    *, interval: int, plan: FormalPlan, notes: list[Note], metre: tuple[int, int],
) -> DeviceVerdict:
    """One OWED exchange interval: refused when no episode carries it, held when at least one of its
    episodes sounds the interval's vertical class, else the first episode's recovery failure."""
    carrying: list[EpisodeSpec] = [ep for ep in plan.episodes if ep.exchange_interval == interval]
    if not carrying:
        placed: set[int | None] = {ep.exchange_interval for ep in plan.episodes} - {None}
        return DeviceVerdict(
            f"exchange@{interval}", False,
            f"the {interval}th is scheduled and certified but no episode carries it (the plan exhibits "
            f"{sorted(placed)}) -- the episode planner ran out of exchange gaps before cycling to it "
            f"(episode_planner_build._exchange_and_compound)",
        )
    per_ep: list[DeviceVerdict] = [
        recover_exchange(episode=ep, notes=notes, bar_length=plan.bar_length, metre=metre)
        for ep in carrying
    ]
    if any(v.holds for v in per_ep):
        return DeviceVerdict(f"exchange@{interval}", True, "the certified interval sounds")
    return per_ep[0]


def attest_devices(
    *, brief: ResolvedBrief, plan: FormalPlan, notes: list[Note], pair: GeneratedSubjectPair | None,
) -> AttestationVerdict:
    """Recover every OWED and every placed grail device from the rendered notes (bicinium_genre.md
    S4.2). Called only when the brief carries a device schedule -- the duetto, and the invention
    since the 2026-09-22 ruling (#0496 axis 1). `pair` is the subject that
    PLAYED (driver.ComposeResult.pair) -- its certification decides which scheduled devices are owed."""
    assert pair is not None, (
        "a device-scheduled brief must have played a subject pair: the attestation owes exactly the "
        "devices the brief schedules AND the subject certifies, so it cannot judge a piece with no pair"
    )
    assert brief.stretto in VALID_STRETTO, (
        f"brief.stretto {brief.stretto!r} is not one of {sorted(VALID_STRETTO)} (grammar.md ResolvedBrief)"
    )
    owed_mirror: bool = brief.deploy_mirror_stretto and bool(pair.inversion_stretto_offsets)
    owed_self: bool = brief.stretto == _EXHIBITED_STRETTO and bool(pair.stretto_offsets)
    owed_intervals: list[int] = [i for i in brief.deploy_exchange if i in pair.invertible_at]
    return AttestationVerdict((
        *_attest_delayed_imitation(treatment="mirror_stretto", owed=owed_mirror, plan=plan, notes=notes),
        *_attest_delayed_imitation(treatment="stretto", owed=owed_self, plan=plan, notes=notes),
        *(_attest_exchange_interval(interval=i, plan=plan, notes=notes, metre=brief.metre)
          for i in owed_intervals),
    ))
