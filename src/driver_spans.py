"""Plan-derived span grid, phrase bounds, and seam verticals for the driver.

Split out of ``driver`` (M008 size). ``plan_spans`` turns a ``FormalPlan`` into
the checker's ``PieceSpan`` list; ``_phrase_bounds`` partitions the piece into
exact Fraction phrase spans; the VERTICAL seam helpers read the sounded vertical at a
span boundary (#0008 seam contract). ``driver`` re-imports every name below so callers
resolve them unchanged.

The PER-VOICE seam pitches are a different thing, and since #0518 they do not read the
sounded stream at all: ``planned_stamp_pitches`` states what the plan's own entry and
cadence stamps sound, and the episode carrier takes its band endpoints from there.
"""
from fractions import Fraction

from cadence.cadence_renderer import render_cadence
from common.domain_part_homes import NO_HOMES
from planner.part_home_draw import draw_part_homes
from checker.piece_checker import (
    PieceSpan,
    _note_sounding_at,
    _pair_common_offsets,
)
from common.constants import CADENCE_TEMPLATES_PATH
from common.domain import (
    EntrySpec,
    FormalPlan,
    GeneratedSubjectPair,
    Note,
    ResolvedBrief,
    Scoring,
)
from common.entry_window import entry_window
from composition_model.imitative_sounding import entries_sounding
from counterpoint.entry_seam_law import StampOpening


def plan_spans(plan: FormalPlan) -> list[PieceSpan]:
    bl: Fraction = plan.bar_length
    spans: list[PieceSpan] = []
    by_bar: list[EntrySpec] = sorted(plan.entries, key=lambda e: e.bar)
    for e in by_bar:
        # EVERY imitative entry is invertible imitative play -- the entering voice announces
        # itself by riding into (and briefly across) the other's register, then drops back
        # (L004 invertible counterpoint). Bob (isolated perceptual read, 2026-08-23) confirms
        # this crossing is idiomatic, not a fault, at EVERY entry including the exposition
        # answer -- "exactly how a second entry announces itself on top." So the crossing check
        # stays silent across all entry spans.
        #
        # This WIDENS the old exemption twice: first past the lead_voice==1-only form (which
        # flagged idiomatic upper-voice-led development crossings finding #0318 itself calls NOT
        # the defect), then to include the EXPOSITION answer. Finding #0318 classed the
        # exposition answer as the one in-scope defect (seat it disjoint, BWV 779/781). Three
        # things overturned that mid-session: (a) Bob, whom the operator delegated musical
        # judgement to, hears it as idiomatic; (b) the disjoint seat OBJECTIVELY backfires --
        # dropping the answer an octave makes the exordium gap-penalty pull the counter-subject
        # down onto it, producing exposed-seconds + masked-resolutions (worse than the crossing);
        # (c) a wide subject + CS cannot fit disjoint in the harpsichord compass (the answer
        # would need octave 2, below the low bound). So the exposition answer crossing is
        # accepted as idiomatic too. REVERSIBLE: restore `crossing_exempt=idx >= plan.voice_count`
        # (with `for idx, e in enumerate(by_bar)`) to re-flag the exposition answer.
        # The span is the entry's SOUNDING window (common.entry_window, the renderer's own): entered
        # late where the entry before it overhangs this bar (#0526), so the span opens where the notes
        # do -- otherwise the yielded head reads as a silent span -- and reaching past its claimed bars
        # while a delayed entry's follower finishes and its leader carries cs1's tail under it (#0500),
        # or every continuation note reads span_boundary.
        spans.append(PieceSpan(f"entry@{e.bar}", *entry_window(e, bl), crossing_exempt=True))
    for ep in plan.episodes:
        spans.append(PieceSpan(
            name=f"episode@{ep.start_bar}",
            start=(ep.start_bar - 1) * bl + ep.start_offset,
            end=(ep.start_bar - 1 + ep.bars) * bl,
        ))
    # The plan's PLANNED crossings (#0356), carried from the model that declared them. They ride the
    # FIGURATION spans because those are the body -- a `crossing_exempt` canon emits exactly one,
    # `[bar 1, body_bars)`, ending where the appended close begins. That boundary is the point: the
    # close is composed, not derived, so the images' invertibility does not hold across it and a
    # crossing there is unplanned. `None` is not the same as `()` here: None would exempt EVERY pair
    # (the entry span's meaning), so an empty declaration must leave the span unexempt entirely,
    # which keeps every non-canon genre's span grid byte-identical.
    planned: frozenset[tuple[int, int]] | None = (
        frozenset(plan.crossing_exempt_pairs) if plan.crossing_exempt_pairs else None
    )
    for fg in plan.figurations:
        spans.append(PieceSpan(
            name=f"figuration@{fg.start_bar}",
            start=(fg.start_bar - 1) * bl,
            end=(fg.start_bar - 1 + fg.bars) * bl,
            crossing_exempt=planned is not None,
            exempt_pairs=planned,
        ))
    for c in plan.cadences:
        spans.append(PieceSpan(
            name=f"cadence@{c.bar}",
            start=(c.bar - c.bars) * bl,
            end=c.bar * bl,
        ))
    return sorted(spans, key=lambda s: s.start)


def _phrase_bounds(
    spans: list[PieceSpan],
    total_whole: Fraction,
) -> list[tuple[Fraction, Fraction, bool]]:
    """Partition [0, total_whole) into contiguous phrases at span starts, as
    EXACT (start, end, is_cadential) Fraction spans. A span is cadential when a
    cadence span opens within it. The Fraction core shared by
    `_humanisation_phrases` (the float-stamped humanisation grid) and the
    contrapuntal-function schedule (which needs exact onsets to align its phrase
    rows with the renderer's rep onsets, A007)."""
    starts: list[Fraction] = sorted(
        {s.start for s in spans} | {Fraction(0)})
    cadence_starts: set[Fraction] = {
        s.start for s in spans if s.name.startswith("cadence")}
    bounds: list[Fraction] = [b for b in starts if b < total_whole]
    bounds.append(total_whole)
    spans: list[tuple[Fraction, Fraction, bool]] = []
    for lo, hi in zip(bounds, bounds[1:]):
        is_cadential: bool = any(lo <= cs < hi for cs in cadence_starts)
        spans.append((lo, hi, is_cadential))
    if not spans:
        return [(Fraction(0), total_whole, True)]
    return spans


def _by_voice_sorted(notes: list[Note]) -> dict[int, list[Note]]:
    """Per-voice onset-sorted note lists, one entry per voice present."""
    out: dict[int, list[Note]] = {}
    for v in sorted({n.voice for n in notes}):
        out[v] = sorted((n for n in notes if n.voice == v), key=lambda n: n.onset)
    return out


def _seam_vertical_at(
    by_voice: dict[int, list[Note]],
    pick: int,
    lead: int,
    follower: int,
) -> dict[int, int] | None:
    """The sounded vertical of EVERY present voice at the common offset
    *pick* selects from the shared offsets of the episode's PLANNED pair,
    its *lead* and *follower* (#0008 seam contract; nvoice_parts.md S10.6
    item 127, S72). pick=-1 = the last such offset, 0 = the first. The
    planned pair anchors the offset (the two lines the episode realises,
    the frame the D013 walk compares across the boundary); every other
    voice is sampled too when it sounds there. None when either anchor does
    not sound in the window, or the two share no offset."""
    voices: list[int] = sorted(by_voice)
    if lead not in by_voice or follower not in by_voice:
        return None
    a: list[Note] = by_voice[lead]
    b: list[Note] = by_voice[follower]
    if not a or not b:
        return None
    offsets: list[Fraction] = _pair_common_offsets(a_notes=a, b_notes=b)
    if not offsets:
        return None
    t: Fraction = offsets[pick]
    seam: dict[int, int] = {}
    for v in voices:
        nv: Note | None = _note_sounding_at(vnotes=by_voice[v], position=t)
        if nv is not None:
            seam[v] = nv.pitch
    # The planned pair sounds at a shared offset by construction.
    assert lead in seam and follower in seam
    return seam


def last_vertical_before(
    notes: list[Note],
    boundary: Fraction,
    lead: int,
    follower: int,
) -> dict[int, int] | None:
    """The sounded vertical at the LAST common offset of the episode's
    planned pair (*lead*, *follower*) before *boundary* (#0008 seam
    contract): the frame the D013 walk compares with the next span's
    opening."""
    return _seam_vertical_at(
        by_voice=_by_voice_sorted([n for n in notes if n.onset < boundary]),
        pick=-1, lead=lead, follower=follower,
    )


def planned_stamp_pitches(
    *,
    plan: FormalPlan,
    pair: GeneratedSubjectPair | None,
    brief: ResolvedBrief,
    scoring: Scoring,
) -> tuple[tuple[int, Fraction, int], ...]:
    """(voice, onset, pitch) for every note the PLAN's own stamps state, in onset order.

    This is where the episode carrier's band endpoints come from (#0518). They used to be read
    back out of the rendered stream, which is `register_authority.md` S7's rejected alternative 5
    -- realized-feedback seating -- by name: the plan must own the octave (L025) and the renderer
    proves, never chooses. Both sources below are pure functions of the plan, with no RNG (A005)
    and no read of anything sounded, so an episode's window is statable before a note exists:

    * the ENTRIES through `entries_sounding`, the ONE statement of what an imitative plan's
      entries sound (#0462) -- the exposition through the exordium's own recipe and each later
      entry through `entry_raw`, R016-truncated exactly as it will be rendered, so a stretto
      follower cut off at its entry bar states the note it really ends on rather than the one its
      full line would have reached (measured: the three duetto seams where those differ are the
      only ones `EntrySpec.octaves` alone gets wrong). The pitches are UNSPELLED: a development entry
      on the row's bare degrees -- the unaltered frame the episodes are planned from (M3c.3 (b)), though
      it SOUNDS the row's stored alterations -- every other accidental the harmonic grid's decision, and a
      register is not a spelling.
    * each CADENCE through the stamp `render_cadence` makes of its own spec -- template close and
      retrieved Bach final alike. That is the close stating its own opening register, which is the
      half #0518's first build had no way to state: it gave the 39% of episodes that run into a
      cadence no departure at all, and blind Bob heard the peak "teleported to".

    Episode notes are deliberately absent: an episode is the one adaptive renderer, so its notes
    are the render-time state this read must not depend on."""
    assert pair is not None or not plan.entries, (
        "planned_stamp_pitches was handed a plan with entries but no subject pair; the entries' "
        "own material is what states their register (entries_sounding), and there is no second "
        "source for it")
    rows: list[tuple[int, Fraction, int]] = [
        (n.voice, n.onset, n.pitch)
        for n in entries_sounding(entries=plan.entries, pair=pair, brief=brief, scoring=scoring,
                                  development_alterations=False,
                                  bar_length=plan.bar_length)
    ] if plan.entries else []
    for c in plan.cadences:
        rows.extend(
            (n.voice, n.onset, n.pitch)
            for n in render_cadence(spec=c, metre=brief.metre,
                                    templates_path=CADENCE_TEMPLATES_PATH,
                                    harmonic_grid=plan.harmonic_grid, scoring=scoring,
                                    homes=NO_HOMES if scoring is None else draw_part_homes(scoring=scoring, seed=brief.seed)))
    return tuple(sorted(rows, key=lambda row: (row[1], row[0])))


def planned_pitches_before(
    stamped: tuple[tuple[int, Fraction, int], ...], boundary: Fraction,
) -> dict[int, int]:
    """Each voice's OWN last PLANNED pitch before *boundary* -- the register the voice arrives at
    the boundary with, as the ear tracks it per line (not the episode's planned pair's (lead and
    follower) last common seam vertical, which at an offset attack reads the other voice's later note). Voices with no planned note
    before the boundary are absent."""
    out: dict[int, int] = {}
    for voice, onset, pitch in stamped:
        if onset < boundary:
            out[voice] = pitch
    return out


def planned_pitches_within(
    stamped: tuple[tuple[int, Fraction, int], ...], start: Fraction, end: Fraction,
) -> dict[int, int]:
    """Each voice's OWN first PLANNED pitch inside [start, end) -- where the voice's line resumes
    in the adjacent stamp (a stretto follower's first note, not the pair's first common attack).
    Voices with no planned note in the span are absent."""
    out: dict[int, int] = {}
    for voice, onset, pitch in stamped:
        if start <= onset < end:
            out.setdefault(voice, pitch)
    return out


def stamp_openings(notes: list[Note], start: Fraction, end: Fraction) -> dict[int, StampOpening]:
    """Each voice's OPENING in the stamp [start, end): its first two SOUNDED pitches there and the
    key its first is spelled in (the note's own `local_key`) -- the arrival side of the entry-seam
    law (`counterpoint.entry_seam_law`; fingerprints W1 S4.7c), read off the rendered stamp as the
    #0008 seam verticals are. A voice the stamp does not sound is absent."""
    out: dict[int, StampOpening] = {}
    for voice, line in _by_voice_sorted([n for n in notes if start <= n.onset < end]).items():
        later: list[Note] = [n for n in line if n.onset > line[0].onset]
        assert line[0].local_key is not None, (
            f"voice {voice}'s first note in the stamp at {start} carries no local_key; every "
            f"composed note does (finding 0179), so the stamp's emitter dropped it")
        out[voice] = StampOpening(first=line[0].pitch, second=later[0].pitch if later else None,
                                  key=line[0].local_key)
    return out


def first_vertical_within(
    notes: list[Note],
    start: Fraction,
    end: Fraction,
    lead: int,
    follower: int,
) -> dict[int, int] | None:
    """The sounded vertical at the FIRST common offset of the episode's
    planned pair (*lead*, *follower*) inside [start, end) -- the adjacent
    stamp's opening as the D013 walk sees it (#0008 seam contract)."""
    return _seam_vertical_at(
        by_voice=_by_voice_sorted([n for n in notes if start <= n.onset < end]),
        pick=0, lead=lead, follower=follower,
    )
