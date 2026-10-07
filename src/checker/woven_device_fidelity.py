# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""DEVICE FIDELITY: the woven plan's devices sound as planned (docs/Tier3_Design/fortspinnung/plan_fidelity_spec.md S6, checks
E6-E10 and E13; the stretto checks E7, E8, E10 live in ``woven_device_fidelity_stretto``).

- **E6** each planned device entry (``GRAIL_DEVICE_TREATMENTS`` and the inversion) sounded as that device: the
  record's kind is the planned treatment, and the notes agree -- an inversion's lead reads the subject INVERTED, a
  stretto's lead and follower both read it (the follower inverted or prime for a mirror; E10 measures its
  direction). A recorded DEVICE_SUBSTITUTED is UNLAWFUL; a different kind with nothing recorded is UNRECORDED.
- **E9** an inversion sounds all N notes of the inverted subject at the subject's onsets (on a paced part too:
  ``pace_for``'s contract), and it is the inversion ``counterpoint.inversion_counter`` CERTIFIES for the played
  pair. That function certifies the mirror about the subject's FIRST degree (``inverted_subject_degrees``), which
  is the weave's ``inverted(line, axis)`` at axis ``2 * (first degree - 1)`` (the identity ``weave_stretto.
  mirror_line`` states), and it certifies it against its own counter-line. So the recorded axis must be that axis
  (or the pair certifies no inversion at all), some other part must sound that counter-line, and the record's axis
  must be the one the notes sound (the reference position the inverted read finds, its level undone). An axis or
  companion other than the certified one is INVERSION_UNCERTIFIED (pending R22).
- **E13** every entry the ledger exhibits (``EntrySpec.combination``) sounded as its device and E6 verified it on
  the notes ("L1 Exhibition claims ..."); and a woven plan exhibits no exchange (the woven body has none). The
  ledger's exchange is the episode's CERTIFIED ``exchange_interval`` (its panel station); a bare ``exchange_at``
  with no interval is the block path's generic swap, no ledger claim -- a woven-plan field R4's whitelist owns.
"""
from fractions import Fraction

from checker.subject_statement_scan import statement_at
from checker.woven_device_fidelity_stretto import (
    MIRROR, entry_onset, planned_rows, read, recorded, sounds, stretto_breaches)
from checker.woven_fidelity_types import FidelityBreach, FidelityInput, classify
from common.constants_figuration import DIATONIC_DEGREE_COUNT
from common.domain_deviation import Deviation
from common.domain_plan import GRAIL_DEVICE_TREATMENTS, EntrySpec
from common.domain_realisation_entry import EntryRealisation
from counterpoint.inversion_counter import CounterLine, inversion_counter

_INVERSION: str = "inversion"
_DEVICES: frozenset[str] = GRAIL_DEVICE_TREATMENTS | {_INVERSION}


def _surface_fault(inp: FidelityInput, row: EntryRealisation) -> str | None:
    """What of the recorded device the notes do not sound, or None when they sound it (module docstring, E6)."""
    onset: Fraction = entry_onset(inp, row.bar)
    if not sounds(inp, read(inp, row.lead, onset, row.kind == _INVERSION)):
        return f"the lead (part {row.lead}) sounds no {row.kind} subject at its onset {onset}"
    if row.kind == _INVERSION:
        return None
    if row.follower is None or row.delay is None:
        return f"the record names no follower or delay for its {row.kind} (follower {row.follower}, delay {row.delay})"
    at: Fraction = onset + row.delay
    heard: bool = any(sounds(inp, read(inp, row.follower, at, inv)) for inv in ((False, True) if row.kind == MIRROR
                                                                                 else (False,)))
    return None if heard else f"the follower (part {row.follower}) sounds no subject at {at}"


def _e6(inp: FidelityInput, entry: EntrySpec, row: EntryRealisation) -> FidelityBreach | None:
    if row.kind != entry.treatment:
        return classify(fact="E6", bar=row.bar, part=entry.lead_voice, detail=f"planned {entry.treatment}, "
                        f"sounded {row.kind}", member=recorded(row, Deviation.DEVICE_SUBSTITUTED))
    fault: str | None = _surface_fault(inp, row)
    return None if fault is None else classify(fact="E6", bar=row.bar, part=row.lead, detail=fault, member=None)


def _certified_axis(inp: FidelityInput) -> int | None:
    """The weave axis of the inversion ``inversion_counter`` certifies (module docstring), None when it certifies
    none for the played pair."""
    if inversion_counter(inp.pair) is None:
        return None
    return (2 * (inp.pair.subject_degrees[0] - 1)) % DIATONIC_DEGREE_COUNT  # lawcheck: L028 diatonic-degree wrap (an identity)


def _counter_heard(inp: FidelityInput, row: EntryRealisation, line: CounterLine) -> bool:
    """Some part other than the lead sounds the certified counter-line whole from the entry's onset."""
    return any(statement_at(voice_notes=inp.voice_notes(v), onset=entry_onset(inp, row.bar),
                            durations=list(line.durations), levels=list(line.pitch_levels), inverted=False,
                            reading=inp.reading).whole for v in {n.voice for n in inp.notes} - {row.lead})


def _e9(inp: FidelityInput, row: EntryRealisation) -> list[FidelityBreach | None]:
    st = read(inp, row.lead, entry_onset(inp, row.bar), True)
    n: int = len(inp.pair.subject_durations)
    first: int = inp.pair.subject_degrees[0] - 1
    heard: int | None = None if st.reference is None else (
        (st.reference - row.level + first) % DIATONIC_DEGREE_COUNT)  # lawcheck: L028 diatonic-degree wrap (an identity)
    certified: int | None = _certified_axis(inp)
    line: CounterLine | None = inversion_counter(inp.pair)
    uncertified: Deviation | None = recorded(row, Deviation.INVERSION_UNCERTIFIED)
    return [
        classify(fact="E9", bar=row.bar, part=row.lead, member=None, detail=(
            f"the inverted subject sounds {len(st.kept)}/{n} notes at its onsets (missing {st.missing}, late "
            f"{st.late}, short {st.short}, off {st.off})")) if not st.whole else None,
        classify(fact="E9", bar=row.bar, part=row.lead, member=None, detail=(
            f"the record says axis {row.axis}; the notes sound axis {heard}")) if heard not in (None, row.axis) else None,
        classify(fact="E9", bar=row.bar, part=row.lead, member=uncertified, detail=(
            f"axis {row.axis}; inversion_counter certifies "
            f"{'no inversion of this pair' if certified is None else f'axis {certified}'}"))
        if row.axis != certified else None,
        classify(fact="E9", bar=row.bar, part=row.lead, member=uncertified, detail=(
            "no companion sounds the certified counter-line")) if line and not _counter_heard(inp, row, line) else None]


def _e13(inp: FidelityInput, verified_not: set[int]) -> list[FidelityBreach | None]:
    rows: dict[int, EntryRealisation] = {r.bar: r for r in inp.record.entries}
    found: list[FidelityBreach | None] = []
    for entry in (e for e in inp.plan.entries if e.combination is not None):
        row: EntryRealisation | None = rows.get(entry.bar)
        sounded: str = "nothing" if row is None else row.kind
        if sounded == entry.treatment and entry.bar not in verified_not:
            continue
        unverified: str = ", not verified on the notes (E6)" if sounded == entry.treatment else ""
        found.append(classify(fact="E13", bar=entry.bar, part=entry.lead_voice, detail=(
            f"L1 Exhibition claims {entry.treatment} (combination {entry.combination}) at bar {entry.bar}; sounded "
            f"{sounded}{unverified}"), member=None if row is None else recorded(row, Deviation.DEVICE_SUBSTITUTED)))
    return found + [classify(fact="E13", bar=ep.start_bar, part=None, member=None, detail=(
        f"L1 Exhibition claims an exchange at the {ep.exchange_interval}th at episode bar {ep.start_bar}; a woven "
        f"body has none")) for ep in inp.plan.episodes if ep.exchange_interval is not None]


def device_breaches(inp: FidelityInput) -> list[FidelityBreach]:
    """E6-E10 and E13 over the woven piece *inp* (module docstring), in check order."""
    e6: list[FidelityBreach] = [b for e, r in planned_rows(inp, _DEVICES) if (b := _e6(inp, e, r)) is not None]
    e9: list[FidelityBreach | None] = [b for e, r in planned_rows(inp, frozenset({_INVERSION})) if r.kind == _INVERSION
                                       for b in _e9(inp, r)]
    rest: list[FidelityBreach | None] = e9 + _e13(inp, {b.bar for b in e6})
    return e6 + stretto_breaches(inp) + [b for b in rest if b is not None]
