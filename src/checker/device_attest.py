# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""Device attestation for scheduled grail devices (bicinium_genre.md S4.2; deployed for the duetto).

The deploy-without-degrade rule (S4.1) proves a scheduled grail device was PLACED; this proves it
SURVIVES AUDIBLY IN THE NOTES -- the mirror stretto, the self-stretto, and each certified voice
EXCHANGE -- and REFUSES (the Verdict reads not-green) rather than passing vacuously when a scheduled
device did not sound. Modelled on the prelude round-trip gate (analysis.proof.roundtrip_vm, retired
2026-09-15; its refuse-rather-than-pass discipline lives on here): the PLAN
says what was scheduled, the NOTES say what sounds, and the two must agree. A STANDALONE publish gate
(operator ruling 2026-08-23: not a universal PIECE_FAULT_KIND), wired beside E010's
assert_audition_clean in publisher.publish, so a duetto whose grail did not sound throws before render.

The per-device recovery lives in checker.device_attest_recover (M008 split); this owns the
plan-driven enumeration and the whole-piece verdict.
"""
from __future__ import annotations

from dataclasses import dataclass

from common.domain import EntrySpec, EpisodeSpec, FormalPlan, Note, ResolvedBrief
from checker.device_attest_recover import (
    DeviceVerdict,
    recover_delayed_imitation,
    recover_exchange,
)


@dataclass(frozen=True)
class AttestationVerdict:
    """The whole duetto's device attestation. `holds` is True iff EVERY scheduled device's signature
    was recovered AND at least one device was scheduled (it refuses vacuously: an empty verdict list
    is a duetto whose grail was never deployed, which is a failed piece)."""
    verdicts: tuple[DeviceVerdict, ...]

    @property
    def holds(self) -> bool:
        return bool(self.verdicts) and all(v.holds for v in self.verdicts)

    @property
    def failures(self) -> tuple[DeviceVerdict, ...]:
        return tuple(v for v in self.verdicts if not v.holds)


def attest_devices(
    *, brief: ResolvedBrief, plan: FormalPlan, notes: list[Note],
) -> AttestationVerdict:
    """Recover every scheduled grail device from the rendered notes (bicinium_genre.md S4.2). Called
    only when the brief carries a device schedule (a duetto). Covers the mirror stretto (if
    scheduled), every self-stretto entry, and each certified exchange interval that has a planned
    episode. Refuses vacuously -- no scheduled device recovered is a failed grail."""
    bl = plan.bar_length
    verdicts: list[DeviceVerdict] = []

    if brief.deploy_mirror_stretto:
        mirror_entries: list[EntrySpec] = [e for e in plan.entries if e.treatment == "mirror_stretto"]
        if not mirror_entries:
            verdicts.append(DeviceVerdict(
                "mirror_stretto", False,
                "the mirror stretto is scheduled but no mirror_stretto entry reached the plan -- the "
                "device silently vanished (the climax entry did not deploy it)",
            ))
        for e in mirror_entries:
            verdicts.append(recover_delayed_imitation(entry=e, notes=notes, bar_length=bl, mirror=True))

    for e in (e for e in plan.entries if e.treatment == "stretto"):
        verdicts.append(recover_delayed_imitation(entry=e, notes=notes, bar_length=bl, mirror=False))

    if brief.deploy_exchange:
        exchange_eps: list[EpisodeSpec] = [ep for ep in plan.episodes if ep.exchange_interval is not None]
        if not exchange_eps:
            verdicts.append(DeviceVerdict(
                "exchange", False,
                "voice exchanges are scheduled but no episode carries a certified interval",
            ))
        # Each scheduled interval that HAS a planned episode must sound in at least one of them; an
        # interval the pair does not certify (never planned) is not a failure to exhibit.
        for interval in brief.deploy_exchange:
            for_this: list[EpisodeSpec] = [ep for ep in exchange_eps if ep.exchange_interval == interval]
            if not for_this:
                continue
            per_ep: list[DeviceVerdict] = [
                recover_exchange(episode=ep, notes=notes, bar_length=bl) for ep in for_this
            ]
            verdicts.append(
                DeviceVerdict(f"exchange@{interval}", True, "the certified interval sounds")
                if any(v.holds for v in per_ep) else per_ep[0]
            )

    return AttestationVerdict(tuple(verdicts))
