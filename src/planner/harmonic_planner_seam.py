"""The elided harmonic pivot at interior key seams (harmonic_journey_spine.md).

Split out of harmonic_planner_dominant (M008). Voices an interior key change as a secondary
dominant of the incoming key on the last outgoing bar -- an elided V/incoming -> I carried by the
running figure, no cadence, no rhythm change. Reuses the clash-free `secondary_target` branch of
`_resolve_chord` (local_key stays the outgoing key), NOT a re-keying of `local_key` -- the seam
tonicisation pass that did that threw a spelling clash and was deleted 2026-09-15.

Two passes, one per model's owners. The device schedule's figuration seams take the plain V/V
pivot. The imitative model's episode seams take the GRADE drawn for each arrival
(fingerprints W3: `seam_grade_draw` draws, `harmonic_planner_seam_grade` stamps); a seam a
carried cadence joins is left to that cadence, and traced.
"""
from __future__ import annotations

from dataclasses import replace
from fractions import Fraction

from common.domain import CadenceSpec
from planner.harmonic_planner_dominant import _APPLIED_DOMINANT_SKIP_FAMILIES
from planner.harmonic_planner_proto import Proto, _bar_window
from planner.harmonic_planner_seam_grade import blocking_dominant, seam_trace_line, stamp_episode_seam
from planner.key_planner import dominant, key_at_bar
from planner.seam_grade_draw import SeamGrade, SeamGrades
from tracer import NULL_TRACER, Tracer


def voices_seam(*, from_key: str, incoming: str, outgoing_family: "str | None", arrival_owned: bool) -> bool:
    """Whether a figuration->figuration key seam is voiced as the elided pivot: a fifth-up modulation
    (a V/incoming names the right applied root only there), whose outgoing family can spin the raised
    leading tone (not the pedal drone or the dialogue peer, which would false-relate on it), and whose
    ARRIVAL bar no authored approach owns -- the final prep's V/V or the gather's arc is itself the
    joint, as a carried cadence is on the imitative seams (`_cadence_joint`); a pivot there sounded V
    before the V/V, or V then the gather's V7 on one root (#0527). The one predicate the pass reads and
    the device schedule's body planner reads to know which bars the pivot will sound."""
    return (dominant(key=from_key) == incoming and outgoing_family not in _APPLIED_DOMINANT_SKIP_FAMILIES
            and not arrival_owned)


def _apply_seam_applied_dominant(
    protos: list[Proto],
    key_journey: list[tuple[int, str]],
    owner: dict[int, tuple[str, object]],
    total_bars: int,
    bl: Fraction,
    tracer: Tracer = NULL_TRACER,
    authored: frozenset[int] = frozenset(),
) -> list[Proto]:
    """Voice each interior key SEAM as an ELIDED harmonic pivot, carried by the running figure with
    no cadence and no change of rhythm (operator 2026-07-08: "a subtle cadence when switching keys,
    without losing rhythm"; 2026-08-14: an elided pivot carried by the surface -- Bach never states a
    blunt interior cadence, and neither do we).

    At every figuration->figuration key change the LAST outgoing bar is re-stamped a secondary
    dominant OF THE INCOMING KEY (V/incoming), so the boundary downbeat -- the incoming area's tonic
    -- is a real V/incoming -> I arrival, but ELIDED: no CadenceSpec, no landing bar, the next block's
    spin launches straight off it. `local_key` stays the OUTGOING key so the spun figure's seat and
    spelling stay in frame; `_resolve_chord`'s secondary branch computes the chord and its root pc
    from `secondary_target`, so the only chromatic note is the incoming key's raised leading tone,
    which the figure spins. NOT the seam tonicisation pass (deleted 2026-09-15), which re-keyed
    `local_key` and threw the "5 semitones off" spelling clash.

    Dialogue peer / held pedal seams are left un-voiced (they would false-relate on the leading tone
    -- the same skip the sequence bloom takes); a seam abutting a cadence is left alone; a non-fifth
    arrival is traced and skipped (secondary_target=incoming only names the right V/x for a fifth-up);
    and a seam whose arrival bar is a dominant-prep bar or an *authored* bar is left un-voiced, that
    approach being the joint (`voices_seam`, #0527)."""
    by_window: dict[tuple[Fraction, Fraction], int] = {
        (p.start, p.end): i for i, p in enumerate(protos)
    }
    out: list[Proto] = list(protos)
    for b in range(2, total_bars + 1):
        incoming: str = key_at_bar(key_journey=key_journey, bar=b)
        from_key: str = key_at_bar(key_journey=key_journey, bar=b - 1)
        if incoming == from_key:
            continue
        if owner[b][0] != "figuration" or owner[b - 1][0] != "figuration":
            continue                                    # a cadence owns its own approach
        arrival: Proto = out[by_window[_bar_window(bar=b, bl=bl)]]
        if not voices_seam(from_key=from_key, incoming=incoming,
                           outgoing_family=getattr(owner[b - 1][1], "figure_family", None),
                           arrival_owned=arrival.is_dominant_prep or b in authored):
            tracer.trace_decision(
                f"L2h Harmony: seam bar {b - 1} {from_key} -> {incoming} left un-voiced (not a fifth-up "
                f"modulation, a family that cannot spin the leading tone, or an authored arrival)")
            continue
        window: tuple[Fraction, Fraction] = _bar_window(bar=b - 1, bl=bl)
        assert window in by_window, (
            f"seam bar {b - 1} has no whole-bar proto (figuration bars are whole-bar slots)"
        )
        idx: int = by_window[window]
        pb: Proto = out[idx]
        if pb.is_dominant_prep or pb.force_dominant or pb.secondary_target is not None:
            continue                                    # already a functioning dominant (a cadence's prep abuts)
        out[idx] = replace(pb, secondary_target=incoming, numeral_override="V/V")
        tracer.trace_decision(
            f"L2h Harmony: seam bar {b - 1} elides a pivot into {incoming} "
            f"(V/{incoming} -> I at bar {b}, carried by the figure, no cadence)"
        )
    return out


def _cadence_joint(*, before: tuple[str, object], at: tuple[str, object]) -> str:
    """Why a CADENCE, not a seam grade, joins this key change -- or "" when none does.

    W1's ArrivalPrecededByEpisode accepts an interior cadence as the joint before an arrival (the
    stronger joint of the two). A carried cadence (#0490) resolves in the OUTGOING key on the bar
    before the arrival, and a cadence-owned arrival bar states its own approach; either way the
    cadence's own protos stand and the drawn grade is traced, not stamped."""
    if before[0] == "cadence":
        spec: object = before[1]
        assert isinstance(spec, CadenceSpec), f"a cadence-owned bar carries {spec!r}, not a CadenceSpec"
        return (f"the {spec.template or spec.cadence_type} cadence in {spec.local_key} on the bar "
                f"before is the joint")
    return "the arrival bar is cadence-owned, so the cadence is the joint" if at[0] == "cadence" else ""


def _apply_seam_applied_dominant_imitative(
    protos: list[Proto],
    key_journey: list[tuple[int, str]],
    owner: dict[int, tuple[str, object]],
    total_bars: int,
    bl: Fraction,
    seam_grades: SeamGrades | None = None,
    tracer: Tracer = NULL_TRACER,
) -> list[Proto]:
    """The graded pivot for the IMITATIVE model, whose modulating span before an arrival is an
    EPISODE (two half-bar protos per bar), not the device schedule's whole-bar figuration. Sibling
    of `_apply_seam_applied_dominant`: a figuration-owned seam is that pass's and a no-op here, so
    calling both is model-agnostic and the device-schedule path stays byte-identical.

    Each interior arrival's drawn grade (fingerprints W3) is stamped on the outgoing episode bar's
    two halves by `stamp_episode_seam` -- light, approach or dwell, a secondary dominant OF THE
    INCOMING KEY on the last half, so the arrival downbeat -- the incoming entry's tonic -- is a real
    V/incoming -> I, ELIDED: no CadenceSpec, no rhythm change (D017 elided, axes.md S7). `local_key`
    stays the OUTGOING key so the episode figure's spelling frame holds.

    Not every drawn seam is stamped, and each one that is not is TRACED with its reason: a seam a
    cadence joins (a carried interior cadence on the bar before, or a cadence-owned arrival bar)
    keeps the cadence's own protos, and a half the grade would re-stamp that is already a
    functioning dominant is left as is. An ENTRY-owned bar before an arrival is refused (a W3 hard
    stop: W1's ArrivalPrecededByEpisode promises a joint inside the development span), and so is an
    imitative seam with no drawn grades."""
    by_window: dict[tuple[Fraction, Fraction], int] = {
        (p.start, p.end): i for i, p in enumerate(protos)
    }
    out: list[Proto] = list(protos)
    for b in range(2, total_bars + 1):
        incoming: str = key_at_bar(key_journey=key_journey, bar=b)
        from_key: str = key_at_bar(key_journey=key_journey, bar=b - 1)
        if incoming == from_key or owner[b - 1][0] == "figuration":
            continue                    # no seam, or the device schedule's pass owns it
        assert owner[b - 1][0] != "entry", (
            f"the {incoming} arrival at bar {b} follows an ENTRY at bar {b - 1}, which leaves the seam "
            f"nothing to pivot on -- a W3 hard stop: the plan needs an episode or a cadence as the "
            f"joint (W1's ArrivalPrecededByEpisode, which checks only the development span)")
        assert seam_grades is not None, (
            f"the imitative seam into {incoming} at bar {b} has no drawn grade: the model turned on "
            f"`pivot_seams` without `seam_grades=draw_seam_grades(...)` (fingerprints W3)")
        seam: SeamGrade = seam_grades.at(arrival_bar=b, incoming=incoming)
        joint: str = _cadence_joint(before=owner[b - 1], at=owner[b])
        if joint:
            tracer.trace_decision(seam_trace_line(seam=seam, stamped=None, reason=joint))
            continue
        start, end = _bar_window(bar=b - 1, bl=bl)
        first, second = by_window.get((start, start + bl / 2)), by_window.get((start + bl / 2, end))
        assert first is not None and second is not None, (
            f"the episode bar {b - 1} before the {incoming} arrival has no pair of half-bar protos: "
            f"`_episode_bar_protos` plans two halves per episode bar and no pass may change them")
        stamped: tuple[Proto, Proto] | None = stamp_episode_seam(
            first=out[first], second=out[second], seam=seam)
        tracer.trace_decision(seam_trace_line(
            seam=seam, stamped=stamped,
            reason=blocking_dominant(first=out[first], second=out[second], seam=seam)))
        if stamped is not None:
            out[first], out[second] = stamped
    return out
