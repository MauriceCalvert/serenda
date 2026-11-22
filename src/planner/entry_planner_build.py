"""Development/peroration entry building and the realisation gate.

Splits out of entry_planner.py under the M008 size law. Renders the
proposed treatment across the anchor-candidate grid and judges each
candidate with the piece checker, counting only the faults it adds over
the seam-context baseline. There is NO fallback through the single-line
treatments: the entry always renders AS the treatment the planner chose
(ruling 2026-08-24). A residual checker ERROR refuses the subject (plan_execute.md S7.4.1 (C)); a
WARNING is ranked; a struck 2nd still OPEN at the entry's end is the next episode's (S7.4.1 (A)).

`delay_candidates` (fingerprints W2): when the exhibition ledger owes this entry ONE certified
offset, the grid is seeded with exactly that offset and no other -- the sweep certified this
combination, so a cleaner-sounding neighbour would be a different one, and the ledger holds each
exactly once. Without it the historical seeding applies (the certified list, the mirror list, or
the canonical + beat grid for a legacy scalar), which is the path every non-imitative caller takes.
"""

import logging
from collections import Counter
from fractions import Fraction

from common.constants import PIECE_ENDING_SCOPED_KINDS, STRETTO_MIN_OVERLAP_FRACTION
from common.imitative_parts import companion
from common.domain import (
    DeviceSchedule,
    DramaturgicArc,
    EntrySpec,
    GeneratedSubjectPair,
    GRAIL_DEVICE_TREATMENTS,
    Note,
    Scoring,
)
from planner.entry_seat_ledger import SeatKey, seat_key
from planner.entry_planner_crossing import (
    crossing_vertical_count,
    deep_inversion_count,
    muddy_crossing_count,
)
from planner.entry_planner_lines import _fit_and_assign
from planner.entry_planner_treatment import certified_stretto_delays
from planner.entry_planner_mirror import (
    device_proposals,
    is_scheduled_device,
    mirror_stretto_delay_candidates,
)
from planner.entry_planner_registers import _registers_for_entry
from planner.peroration_seat import PinnedSeat
from planner.entry_planner_seam import _new_faults, decided_faults
from planner.pile_waves import entry_handoff
from checker.pair_scope import PairScope, formation_scope
from planner.entry_planner_veto import chosen
from planner.entry_planner_veto import vetoed as count_vetoed

_logger: logging.Logger = logging.getLogger(__name__)

# Candidate CS anchor intervals, in SEMITONES from the lead's opening pitch, in preference order
# (major sixth, octave, major tenth, fifth, major ninth, twelfth, major thirteenth, double
# octave, fourth). Applied ABOVE or BELOW the lead on the side the formation seats the CS
# (entry_planner_lines._first_target, `Formation.partner_side`): above when its part sits above the lead's.
# The CS's opening degree is the pair's, so each candidate only chooses the octave nearest it --
# and measured from the lead's first note, not its line, it seats a bass-led subject's partner on
# the subject's peak when the subject climbs from that note (#0414, 2026-09-23).
CS_ANCHOR_CANDIDATES: tuple[int, ...] = (9, 12, 16, 7, 14, 19, 21, 24, 5)


def _build_entry(
    bar: int,
    local_key: str,
    lead_voice: int,
    treatment: str,
    entry_bars: int,
    pair: GeneratedSubjectPair,
    arc: DramaturgicArc,
    scoring: Scoring,
    total_bars: int,
    context_notes: list[Note] | None = None,
    may_overhang: bool = False,
    start_offset: Fraction = Fraction(0),
    schedule: DeviceSchedule | None = None,
    delay_candidates: list[Fraction | None] | None = None,
    seats: frozenset[SeatKey] = frozenset(),
    pinned: PinnedSeat | None = None,
) -> EntrySpec:
    """Build a development/peroration entry.

    pinned: the peroration stretto's seat (`peroration_seat`, ruling (a)), which replaces the
    lead-drop x CS-anchor grid by its one aim; None -- every other entry -- searches the grid.

    Realisation-aware treatment gate (v1.1 item 2, #0009): the planned
    treatment is rendered across the anchor-candidate grid and the best
    candidate seated. There is NO fallback chain: the entry ALWAYS renders
    AS the treatment the planner chose -- a statement never quietly becomes
    an inversion, a device never degrades to a statement (fallback is a sin;
    the #0023 statement/inversion fallback is RETIRED, operator ruling
    2026-08-24). A stretto whose realised overlap parallels irreducibly was
    the motivating case for the old fallback; now the octave-anchor grid
    still picks the least-faulty anchor -- a parallel is a WARNING, ranked --
    and never papers it over by a substituted treatment. A best anchor that
    still carries a checker ERROR refuses the SUBJECT (plan_execute.md S7.4.1
    (C)). D010: the choice is made here, deterministically, never adjusted
    after rendering.

    seats: the seats the piece has already sounded (`entry_seat_ledger.seats_taken`), so an
    entry alike in (key, treatment, lead) to an earlier one takes a DIFFERENT clean seat
    rather than repeating its bars note for note. Empty for a caller with no piece behind it.

    context_notes (#0008 seam contract): the adjoining deterministic
    spans' rendered notes; candidates are judged WITH them, counting
    only the faults the candidate adds -- the cross-seam D013 walk then
    rejects seam parallels at selection time.
    """
    # NO fallback chain -- for the duetto a SCHEDULED grail device (self- or mirror-stretto) IS the
    # genre contract, not optional decoration, and for EVERY entry the planned treatment is what the
    # planner chose and owns: neither is ever rewritten to another treatment (fallback is a sin; the
    # #0023 statement/inversion fallback is RETIRED, operator ruling 2026-08-24). The entry always
    # renders AS its treatment -- which the S4.2 attestation gate verifies from the notes for a
    # device. A seat whose best candidate still carries a DECIDED checker ERROR refuses the SUBJECT
    # (plan_execute.md S2, S7.4.1 (C)): the planner asserts, and the block path's plan walk
    # (`driver_weave.plannable`) draws the next subject -- never a faulty seat kept for E010. A clash
    # still OPEN at the entry's end is not such an error: the episode after it settles it (S7.4.1 (A)).
    scheduled_device: bool = is_scheduled_device(schedule, treatment)
    (proposed,) = device_proposals(treatment, scheduled_device)
    spec, faults = _best_candidate_for_treatment(
        bar=bar,
        local_key=local_key,
        lead_voice=lead_voice,
        treatment=proposed,
        entry_bars=entry_bars,
        pair=pair,
        arc=arc,
        scoring=scoring,
        total_bars=total_bars,
        context_notes=context_notes,
        may_overhang=may_overhang,
        start_offset=start_offset,
        delay_candidates=delay_candidates,
        seats=seats,
        pinned=pinned,
    )
    if seat_key(spec=spec) in seats:
        _logger.warning(
            "entry at bar %d (%s, %s, voice %d): every other seat in the delay x lead-drop x "
            "CS-anchor grid renders worse, so it REPEATS a seat this piece has already sounded "
            "-- the bars will be note-for-note identical to that entry's (entry_seat_ledger; "
            "never a degraded seat to avoid it, L021)",
            bar, spec.treatment, local_key, lead_voice,
        )
    assert not faults, (
        f"entry at bar {bar} ({spec.treatment}, {local_key}, lead v{lead_voice}): no "
        f"{'scheduled grail device' if scheduled_device else 'treatment/anchor'} candidate of the delay x "
        f"lead-drop x CS-anchor grid seats free of checker ERRORs; the best carries "
        f"{[(f.kind, str(f.onset)) for f in faults]} -- the subject cannot carry this entry in its station's key "
        f"and context. The plan walk can draw another subject for an unpinned brief (plan_execute.md S7.4.1 (C)).")
    return spec


def _stretto_delay_candidates(
    canonical: Fraction,
    subject_durations: list[Fraction],
    metre: tuple[int, int],
) -> list[Fraction | None]:
    """Stretto entry delays to try, canonical first (#0050).

    The canonical kopfmotiv-length delay leads; the rest are the beat-
    aligned delays that keep a REAL stretto -- the follower overlaps the
    leader for at least STRETTO_MIN_OVERLAP_FRACTION of the subject span,
    so a clang-dodging delay can never degenerate the device into a near-
    sequential entry -- ordered by nearness to the canonical (the tightest
    surviving stretto first). The render-level grid search picks among
    these by realised fault count, so the canonical stands unless a
    cleaner real delay exists."""
    beat: Fraction = Fraction(1, metre[1])
    span: Fraction = sum(subject_durations, Fraction(0))
    max_offset: Fraction = span * (Fraction(1) - STRETTO_MIN_OVERLAP_FRACTION)
    others: list[Fraction] = []
    off: Fraction = beat
    while off <= max_offset:
        if off != canonical:
            others.append(off)
        off += beat
    others.sort(key=lambda o: (abs(o - canonical), o))
    return [canonical, *others]


def _context_baseline(
    context: list[Note],
    pair: GeneratedSubjectPair,
    voice_ranges: dict[int, tuple[int, int]],
    pairs: PairScope,
    entry_onset: Fraction,
) -> Counter:
    """The count-aware fault baseline the seam context carries on its own
    (#0008): candidates answer only for the faults they ADD over this. *pairs* is the
    formation's scope, built once per search (stage M4; item 126 refuses a per-candidate
    re-read): a shared pair reads the order kinds, a distinct pair fusion and collision.

    A struck 2nd the context leaves OPEN at the entry's onset (*entry_onset*: the span before ends on the clash, a voice
    sounding up to the entry) is not the context's: the candidate decides it, so it answers for it (`decided_faults`,
    plan_execute.md S7.4.1 (A)) -- left in the baseline it would excuse every candidate alike."""
    from checker.piece_checker import check_piece

    return Counter(
        (f.kind, f.onset, f.voices, f.detail)
        for f in (
            decided_faults(
                faults=check_piece(notes=context, metre=pair.metre, voice_ranges=voice_ranges, pairs=pairs),
                notes=context, open_at=(entry_onset,))
            if context else []
        )
    )


def _search_anchor_grid(
    bar: int,
    local_key: str,
    lead_voice: int,
    cs_voice: int,
    treatment: str,
    entry_bars: int,
    pair: GeneratedSubjectPair,
    scoring: Scoring,
    base_register: dict[int, tuple[int, int]],
    delay_candidates: list[Fraction | None],
    bl: Fraction,
    context: list[Note],
    voice_ranges: dict[int, tuple[int, int]],
    baseline: Counter,
    seats: frozenset[SeatKey],
    may_overhang: bool,
    start_offset: Fraction,
    pairs: PairScope,
    pinned: PinnedSeat | None = None,
) -> tuple[EntrySpec, list]:
    """Best (spec, faults) across the delay x lead-drop x CS-anchor grid.

    *pinned* (the peroration stretto, ruling (a)) collapses the register grid to its one aim: no
    lead drop, the one spread as the anchor, the leader aimed at `pinned.lead_first`. The delays
    are still searched, and the instrument band still outranks the aim (`pl_anchored_octaves`).

    Canonical delay first across the whole register grid, so a stretto
    whose canonical delay is already best is byte-identical (#0050). The
    gate rejects on ERRORS (D012 tiers, item 10); among error-free
    candidates it prefers the fewest WARNINGS (item 7). Deterministic:
    first candidate with the best (errors, warnings) wins. With seam
    context the candidate answers only for the faults it ADDS (#0008).

    *seats* is what the piece has already sounded (`entry_seat_ledger`): it is the LAST
    term of the key and the early return requires it, so a seat is spent once while an
    equally clean alternative remains, and never at the price of a fault.

    Stage M4 (nvoice_parts.md S5.3): candidates are checked on the formation's pair scope
    (*pairs*), and a distinct pair's FUSION or COLLISION is the key's FIRST term -- a vetoed
    candidate never wins while a clean one exists, and a best one that still carries either
    is refused (L030), never ranked through."""
    from checker.piece_checker import check_piece
    from entry.entry_renderer import render_entry

    best_spec: EntrySpec | None = None
    best_errors: list | None = None
    best_key: tuple[int, int, int, int, int, int, int] | None = None
    lead_drops: tuple[int, ...] = (0, 12, 5, 17) if pinned is None else (0,)
    anchors: tuple[int, ...] = tuple(CS_ANCHOR_CANDIDATES) if pinned is None else (pinned.spread,)
    for delay in delay_candidates:
        for lead_drop in lead_drops:
            for delta in anchors:
                register, octaves = _fit_and_assign(
                    treatment=treatment,
                    pair=pair,
                    key=local_key,
                    register=dict(base_register),
                    lead_voice=lead_voice,
                    cs_voice=cs_voice,
                    scoring=scoring,
                    bar=bar,
                    cs_anchor=delta,
                    lead_drop=lead_drop,
                    # The lead plays cs1's tail on past its own statement while the follower
                    # finishes (#0500), so it is fitted to that longer line. None off the
                    # delayed path, where the lead's line is the subject and nothing else.
                    delay=delay,
                    lead_target=None if pinned is None else pinned.lead_first,
                )
                overhang, carry = entry_handoff(
                    pair=pair, delay=delay, entry_bars=entry_bars, start_offset=start_offset,
                    may_overhang=may_overhang)
                candidate: EntrySpec = EntrySpec(
                    bar=bar,
                    local_key=local_key,
                    lead_voice=lead_voice,
                    treatment=treatment,
                    register=register,
                    delay=delay,
                    entry_bars=entry_bars,
                    octaves=octaves,
                    # Entered late where the entry before this one overhangs this bar (#0526).
                    # The material slides entire, so the slide is owed back below as overhang.
                    start_offset=start_offset,
                    # A delayed entry's follower opens `delay` in and still owes the whole
                    # subject, so its material outlives the bars claimed above (#0500) -- and a
                    # SLID entry owes its slide on top (#0526). Granted only where the chain of
                    # spans it reaches into can absorb it, which the caller has already walked
                    # (`stretto_tail.slide_chain_admissible`): an episode absorbs it as its own
                    # `start_offset`, a following development entry by being entered late in
                    # turn, and a cadence or the recap not at all.
                    #
                    # Applied HERE, per candidate, and NOT in a pass over the finished entry
                    # list: the search below renders this very spec and judges it against
                    # `context`, the adjoining stamps' own notes. An overhang granted afterwards
                    # would be judged in one shape and rendered in another, and where the
                    # neighbour IS a stamp the candidate would overlap it note-on-note -- a D008
                    # co-onset of unequal duration, which is how this was found. `may_overhang`
                    # is a property of the SCHEDULE, not of the candidate, so it is the same for
                    # every candidate in the grid and the judgement stays consistent.
                    #
                    # Zero off the delayed path, so every other treatment is unchanged. Rounded
                    # up to the beat, the leader carrying the difference, so the span after it
                    # opens on one (rulings 2026-09-28, `entry_handoff`).
                    overhang=overhang,
                    carry=carry,
                )
                notes = render_entry(
                    spec=candidate, pair=pair, bar_length=bl,
                )
                # A struck 2nd on the candidate's last notes, a voice sounding up to the span after it, is OPEN when
                # that span is not in *context* -- an episode, planned after the entries (plan_execute.md S7.4.1 (A)):
                # its first attack settles it (`episode.render_seam_clash`), so it is no fault of this seat.
                all_faults = _new_faults(
                    faults=decided_faults(
                        faults=check_piece(
                            notes=context + notes,
                            metre=pair.metre,
                            voice_ranges=voice_ranges,
                            pairs=pairs,
                        ),
                        notes=context + notes,
                        open_at=(max(n.onset + n.duration for n in notes),),
                    ),
                    baseline=baseline,
                )
                # Two kinds this gate does not answer for, for two different reasons.
                # voice_crossing: every entry the entry planner builds is a development/peroration
                # entry, and those are crossing-exempt at the final gate (driver_spans.plan_spans;
                # the entry crossing is idiomatic invertible imitation, not a fault, #0318 / Bob
                # 2026-08-23).
                # PIECE_ENDING_SCOPED_KINDS: an entry is a mid-piece FRAGMENT. `final_sonority`
                # (#0399) judges the latest onset of whatever it is handed, so on a two-bar entry it
                # reads the entry's stopping point as if it were the piece's close -- and it is an
                # ERROR, the FIRST term of the ranking key below, so a phantom ending outranked every
                # real quality term. That is what kept the paralleling canonical stretto delay: the
                # canonical scored 0 errors + 8 parallel_perfect warnings while every parallel-free
                # re-delay scored 1 phantom final_sonority error and lost on term one (#0050's
                # re-delay, regressed by the 2026-09-21 #0399 wiring).
                all_faults = [
                    f for f in all_faults
                    if f.kind != "voice_crossing"
                    and f.kind not in PIECE_ENDING_SCOPED_KINDS
                ]
                errors = [f for f in all_faults if f.severity == "error"]
                warning_count: int = len(all_faults) - len(errors) - (vetoed := count_vetoed(all_faults))
                # Crossing SEVERITY, then register collision -- both tiebreakers AFTER errors and
                # warnings, so neither trades a clean vertical for a fault.
                # crossing: although the crossing itself is exempt, it is a proxy for register
                # OVERLAP, and too much overlap risks REAL faults (parallels / masked resolutions)
                # in the surrounding bars -- so prefer the least-overlapping seat (the one that keeps
                # the upper part above the lower, the formation's sides: `entry_planner_crossing
                # ._upper_lower`). This per-vertical count restores the gradient the now-binary
                # voice_crossing error lost (#0318). muddy (report 2026-07-18): among candidates equal
                # on faults prefer the one whose voices do not smear. STRETTO is exempt from both: its
                # vertical is the canon's DEVICE, not a free register choice, so optimising its
                # separation would second-guess the canon and drive the follower to a register extreme
                # that breaks the (episode-planned-later, so grid-invisible) entry seam -- the ricercar
                # Dm 1000 bar-22 register-seam regression.
                # STRETTO and MIRROR_STRETTO are both self-imitation DEVICES: the vertical is the
                # device (the canon's own relationship), not a free register choice, so optimising
                # separation would second-guess the certified offset. Both are exempt from the
                # crossing/muddy tiebreakers (GRAIL_DEVICE_TREATMENTS).
                crossing: int = (
                    0 if treatment in GRAIL_DEVICE_TREATMENTS
                    else crossing_vertical_count(
                        notes=notes, lead_voice=lead_voice, cs_voice=cs_voice,
                        formation=scoring.formation,
                    )
                )
                muddy: int = (
                    muddy_crossing_count(
                        notes=notes, lead_voice=lead_voice, cs_voice=cs_voice,
                        formation=scoring.formation,
                    )
                    if treatment not in GRAIL_DEVICE_TREATMENTS else 0
                )
                # ROLE INVERSION (#0358) -- NOT exempt for a device, and ranked above warnings.
                # The grid may seat the lead a whole octave down (`lead_drop` 12/17), and for a
                # stretto every term that could price that is switched off: voice_crossing is
                # dropped from the tally above, and crossing/muddy are zeroed for the device. The
                # device exemption is right about the certified OFFSET and wrong about the free
                # OCTAVE, so an octave-dropped lead used to win whenever it shaved one warning --
                # invention C/1000 put the bass 15 semitones ABOVE the soprano through bars 27 and
                # 33 at 0 errors. Above `warning_count` because the warnings it trades against are
                # calibrated Bach-LEGAL (checker_bach_calibration.md) while turning the parts upside
                # down is not a thing Bach does: his fifteen two-part inventions cross at 0.1% of
                # shared attacks and never beyond 4 semitones, so they score 0 on this term.
                inverted: int = deep_inversion_count(
                    notes=notes, lead_voice=lead_voice, cs_voice=cs_voice,
                    formation=scoring.formation,
                )
                # SEAT REUSE -- the last tiebreaker, below every quality term: two entries
                # alike in (key, treatment, lead) render identical bars at the same seat, and
                # the grid has 36 seats to spend (entry_seat_ledger).
                reused: int = 1 if seat_key(spec=candidate) in seats else 0
                if (not vetoed and not errors and inverted == 0 and warning_count == 0
                        and crossing == 0 and muddy == 0 and reused == 0):
                    return candidate, []
                key: tuple[int, int, int, int, int, int, int] = (
                    vetoed, len(errors), inverted, warning_count, crossing, muddy, reused,
                )
                if best_key is None or key < best_key:
                    best_key = key
                    best_spec = candidate
                    best_errors = errors

    return chosen(best_spec=best_spec, best_errors=best_errors, best_key=best_key,
                  where=f"entry at bar {bar} (lead v{lead_voice}, counter v{cs_voice}, {treatment})")


def _best_candidate_for_treatment(
    bar: int,
    local_key: str,
    lead_voice: int,
    treatment: str,
    entry_bars: int,
    pair: GeneratedSubjectPair,
    arc: DramaturgicArc,
    scoring: Scoring,
    total_bars: int,
    context_notes: list[Note] | None = None,
    may_overhang: bool = False,
    start_offset: Fraction = Fraction(0),
    delay_candidates: list[Fraction | None] | None = None,
    seats: frozenset[SeatKey] = frozenset(),
    pinned: PinnedSeat | None = None,
) -> tuple[EntrySpec, list]:
    """Best (spec, faults) over the anchor-candidate grid for one
    treatment; faults == [] means the realisation gate passed. With
    context_notes the check runs over context + candidate and counts
    only the faults the candidate ADDS (#0008 seam contract).

    `delay_candidates`, when given, is the ONLY offset the grid tries: the exhibition ledger owes
    this entry that certified combination and no other (W2). An entry that renders no fault-free
    candidate at it keeps its treatment -- never another offset, never another treatment -- and a residual
    ERROR refuses the subject (`_build_entry`, plan_execute.md S7.4.1 (C))."""
    # The CS is the lead's COMPANION (common.imitative_parts.companion, nvoice_parts.md S10.6 item 122):
    # the foundation beside the formation's first part, the first part beside every other lead -- an
    # interior lead (a development entry can lead from the middle) included, so the CS never collides
    # with it. Full interior counterpoint is the layered-middle work (T1b step 3).
    cs_voice: int = companion(scoring.formation, lead_voice)
    base_register: dict[int, tuple[int, int]] = _registers_for_entry(
        voices=sorted([lead_voice, cs_voice]),
        bar=bar,
        arc=arc,
        scoring=scoring,
        total_bars=total_bars,
    )
    # Stretto entry delay (#0050). The canonical kopfmotiv-length offset
    # is tried FIRST, then the nearest beat-aligned delays that keep a
    # REAL stretto (the follower overlaps the leader for at least
    # STRETTO_MIN_OVERLAP_FRACTION of the subject span). The grid search
    # below picks the delay whose REALISED entry adds the fewest faults,
    # at the ACTUAL registers -- so a delay that lands the follower's
    # sustained leading tone on the leader's strong beat (the #0050
    # subject-vs-subject clang the CS-solve price cannot reach) is dropped
    # when a cleaner delay exists, and the canonical delay stands when it
    # does not. Canonical-first makes the result byte-identical wherever
    # the canonical delay is already best.
    seeded: list[Fraction | None] | None = delay_candidates
    delay_candidates = [None]
    if seeded is not None:
        delay_candidates = list(seeded)
    elif treatment == "stretto":
        # A DCP pair carries the sweep's CERTIFIED viable offsets (best first);
        # they seed the grid directly -- each is a proven invertible-consonant
        # stretto, so no beat-grid padding is needed (padding would re-admit
        # uncertified delays the sweep already rejected). An old-generator pair
        # carries only the scalar offset, so it keeps the canonical + beat-grid
        # search (byte-identical: its certified list is empty).
        certified: list[Fraction] = certified_stretto_delays(pair)
        if certified:
            delay_candidates = list(certified)
        else:
            assert pair.stretto_offset is not None, (
                "stretto treatment selected without a viable stretto offset"
            )
            delay_candidates = _stretto_delay_candidates(
                canonical=pair.stretto_offset,
                subject_durations=pair.subject_durations,
                metre=pair.metre,
            )
    elif treatment == "mirror_stretto":
        # The MIRROR stretto seeds the grid from the certified inversion-stretto offsets, exactly
        # as the self-stretto does -- each a proven invertible-consonant mirror stretto (Device C).
        delay_candidates = mirror_stretto_delay_candidates(pair)

    bl: Fraction = Fraction(pair.metre[0], pair.metre[1])
    # Hard range for candidate evaluation = each voice's PER-BODY compass
    # (#0111: `Scoring.voice_compass()`), not a piece-wide union of every
    # instrument's range. The union was a falsely-permissive backstop on a
    # consort -- it green-lit an entry candidate handed another instrument's
    # register (the consort-collapse hole #0074 closed for the checker, here
    # closed for the realisation gate). A keyboard's two hands share one body,
    # so voice_compass() returns the same union both hands had -> byte-identical;
    # a consort gates each voice on its own instrument (S001: hand
    # redistribution stays performance practice within a body).
    voice_ranges: dict[int, tuple[int, int]] = scoring.voice_compass()
    context: list[Note] = context_notes if context_notes is not None else []
    pairs: PairScope = formation_scope(scoring.formation)
    baseline: Counter = _context_baseline(
        context=context, pair=pair, voice_ranges=voice_ranges, pairs=pairs,
        entry_onset=(bar - 1) * bl + start_offset,
    )
    return _search_anchor_grid(
        bar=bar,
        local_key=local_key,
        lead_voice=lead_voice,
        cs_voice=cs_voice,
        treatment=treatment,
        entry_bars=entry_bars,
        pair=pair,
        scoring=scoring,
        base_register=base_register,
        delay_candidates=delay_candidates,
        bl=bl,
        context=context,
        voice_ranges=voice_ranges,
        baseline=baseline,
        seats=seats,
        may_overhang=may_overhang,
        start_offset=start_offset,
        pairs=pairs,
        pinned=pinned,
    )
