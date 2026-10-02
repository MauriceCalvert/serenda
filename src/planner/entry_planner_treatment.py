"""Treatment selection for a planned entry: which contrapuntal device the subject enters under.

Split from entry_planner_lines under M008 (2026-09-17, when #0368 made the inversion a capability). A device is
proposed only where the pair admits it: a stretto needs a certified offset, a mirror stretto a certified inversion
offset, and an inversion a free counter-line constructed against the inverted subject
(counterpoint.inversion_counter) -- all three certifications are read ONCE, into the piece's
exhibition ledger (planner.exhibition_ledger), not re-tested per entry.

The table below reads that LEDGER and the entry's STATION, never the tension curve (fingerprints
W2). The retired plateau gave the tightest device to every development entry above
STRETTO_DEV_TENSION and then added another at the peroration, so a piece's devices were a function
of `f(bar / total_bars)` and one combination could sound three times. The ledger holds each
certified device x offset exactly once, in build order, and the stations W1's causes create are
where they land.
"""

from fractions import Fraction

from common.domain import (
    TRAVEL_HOST_CAUSES,
    TRAVEL_STATION,
    Combination,
    ExhibitionLedger,
    GeneratedSubjectPair,
)


def certified_stretto_delays(pair: GeneratedSubjectPair) -> list[Fraction]:
    """The pair's certified viable stretto entry delays, best first (highest
    quality, then widest overlap). A DCP subject-library row carries these
    (offset, overlap, quality) certifications; empty for a pair that certifies
    no viable stretto (or a non-DCP pair). These are the offsets the render grid
    seeds from, so the deployed delay is one the DCP sweep proved a real,
    invertible-consonant stretto -- not a beat-grid guess re-judged after the fact."""
    return [
        off for off, _overlap, _quality
        in sorted(pair.stretto_offsets, key=lambda t: (-t[2], -t[1]))
    ]


def stretto_viable(pair: GeneratedSubjectPair) -> bool:
    """Whether the subject admits a stretto entry: the legacy single offset the
    old generator stores once its stretto gates pass, OR the DCP library's
    certified viable offsets (`stretto_offsets`). A DCP pair leaves the scalar
    unset, so viability must read the certified list too, else stretto never
    fires on a certified subject."""
    return pair.stretto_offset is not None or bool(pair.stretto_offsets)


def treatment_for(
    *,
    span: str,
    cause: str,
    ledger: ExhibitionLedger,
    station: str | None,
    on_structural_arrival: bool,
) -> tuple[str, Combination | None]:
    """The DEVICE this entry enters under, and the ledger combination it EXHIBITS.

    The ledger already encodes both the pair's certification and the genre's device schedule
    (`exhibition_ledger.build_ledger`), so neither reaches here. `cause` is carried for the trace
    alone; `station` (`domain_development.DevelopmentPlan.station_for`) is what selects:

      * `first_arrival` -- the inversion, whose independently constructed counter-line (#0368) can
        plant the new key's chord root, which is why an inversion ON an arrival is legal;
      * `far_point_pile` -- the next pile combination (a mirror stretto, then any further self
        stretto). REFUSED on a structural arrival: a stretto states the subject in both voices, so
        it has no independent bass to plant the arrival's root;
      * `peroration` -- the best certified self offset whose overhang lands on a beat (`exhibition_ledger._peroration_offset`), the piece's last word;
      * `travel` -- the next stretto the capped pile could not hold (operator ruling 2026-09-28),
        on a host the development chose off every arrival (`DevelopmentPlan.travel_bars`).

    Every other caused entry is a statement. There is no fallback: `device_proposals` returns
    exactly the planned treatment (ruling 2026-08-24), and an entry that renders no fault-free
    candidate surfaces its residual fault for E010 rather than becoming something else."""
    if span == "exposition":
        return "statement", None
    if span == "peroration":
        assert not on_structural_arrival, (
            f"the peroration ({cause!r}) lands on a structural arrival; W1's journey reservation "
            f"(fingerprints_w1_form.md S4.7) puts the recap at least one subject after the tonic "
            f"return, so no W1 plan can reach here")
        return _placed(ledger.next_for(station="peroration"))
    assert span == "development", f"Unknown span {span!r}"
    if station == "first_arrival":
        return _placed(ledger.next_for(station="first_arrival"))
    if station == "far_point_pile" and not on_structural_arrival:
        return _placed(ledger.next_for(station="far_point_pile"))
    if station == TRAVEL_STATION:
        assert not on_structural_arrival, (
            f"a travelling stretto ({cause!r}) was hosted on a structural arrival, where a stretto "
            f"has no independent bass to plant the root: `development_travel` hosts only "
            f"{sorted(TRAVEL_HOST_CAUSES)} entries, which never cover a key start or a cadence bar")
        return _placed(ledger.next_for(station=TRAVEL_STATION))
    return "statement", None


def _placed(combination: Combination | None) -> tuple[str, Combination | None]:
    """The treatment a combination renders as, or a plain statement when the ledger holds none for
    that station (a pair that certifies nothing -- lawful for the invention's line frame)."""
    if combination is None:
        return "statement", None
    return combination.treatment(), combination
