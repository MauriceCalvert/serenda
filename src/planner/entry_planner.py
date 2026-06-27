"""Entry planner — bars, voices, treatments, registers, explicit octaves.

Plans the entry sequence over the as-built GeneratedSubjectPair (the
generator's product; the hand-authored SubjectPair library is
retired). Octave assignment is L025-explicit: every entry stores one
octave per note for every active voice; renderers never infer
register. Spec: docs/Tier4_Specs/entry_planner.md.
"""

import logging
import math
import random
from collections import Counter
from fractions import Fraction

from common.constants import (
    CADENCE_TEMPLATES_PATH,
    DOMINANT_PREP_BARS_FINAL,
    DOMINANT_PREP_BARS_INTERMEDIATE,
    LEAD_STRATEGY_DEFAULT,
    PL_ANCHOR_REGISTER_MARGIN_SEMITONES,
    STRETTO_MIN_OVERLAP_FRACTION,
)
from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    EntrySpec,
    GeneratedSubjectPair,
    LeadSchedule,
    Note,
    Scoring,
)
from planner import arc_planner
from planner.key_planner import key_at_bar
from subject_generator.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
)

_logger: logging.Logger = logging.getLogger(__name__)

MIDI_OCTAVE_MIN: int = 1
MIDI_OCTAVE_MAX: int = 7
S10_MIN_SEPARATION: int = 3
S11_MAX_GAP: int = 16
MIN_REGISTER_WIDTH: int = arc_planner.MIN_REGISTER_WIDTH


# ---------------------------------------------------------------------------
# Octave assignment (L025)
# ---------------------------------------------------------------------------


def _degree_octave_midi(degree: int, octave: int, key: str) -> int:
    """Natural-scale MIDI for an explicit (degree, octave) in *key*."""
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    return diatonic_pos_to_midi(
        pos=octave * 7 + (degree - 1), root_pc=root_pc, scale=scale,
    )


def assign_octaves(
    degrees: list[int],
    key: str,
    register: tuple[int, int],
    first_target: int | None = None,
) -> list[int]:
    """One octave per degree, greedy nearest-octave with register preference.

    First note: the octave putting it closest to *first_target* (the
    register centre when None), within [lo, hi] (ValueError if none
    exists). Subsequent notes: prefer in-register octaves nearest the
    previous pitch; fall back to [lo-12, hi+12]; finally the globally
    nearest. Ties prefer the lower octave. L025-compliant: pitches come
    from explicit (degree, octave), never proximity inference at render
    time.
    """
    assert len(degrees) > 0, "assign_octaves: empty degree list"
    lo, hi = register
    assert lo < hi, f"assign_octaves: invalid register ({lo}, {hi})"
    centre: int = (lo + hi) // 2 if first_target is None else first_target

    octaves: list[int] = []
    first_candidates: list[tuple[int, int]] = []  # (octave, midi)
    for o in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1):
        midi: int = _degree_octave_midi(degree=degrees[0], octave=o, key=key)
        if lo <= midi <= hi:
            first_candidates.append((o, midi))
    if not first_candidates:
        raise ValueError(
            f"No octave places degree {degrees[0]} in register ({lo}, {hi}) "
            f"for key {key!r}"
        )
    best_o, _best_midi = min(
        first_candidates, key=lambda t: (abs(t[1] - centre), t[0]),
    )
    octaves.append(best_o)

    prev_midi: int = _degree_octave_midi(degree=degrees[0], octave=best_o, key=key)
    for degree in degrees[1:]:
        all_octaves: list[tuple[int, int]] = [
            (o, _degree_octave_midi(degree=degree, octave=o, key=key))
            for o in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1)
        ]
        in_register: list[tuple[int, int]] = [
            (o, m) for o, m in all_octaves if lo <= m <= hi
        ]
        near_register: list[tuple[int, int]] = [
            (o, m) for o, m in all_octaves if lo - 12 <= m <= hi + 12
        ]
        pool: list[tuple[int, int]] = (
            in_register if in_register
            else near_register if near_register
            else all_octaves
        )
        o, m = min(pool, key=lambda t: (abs(t[1] - prev_midi), t[0]))
        octaves.append(o)
        prev_midi = m
    return octaves


def register_fits(
    degrees: list[int],
    key: str,
    register: tuple[int, int],
) -> bool:
    """True if assign_octaves keeps every note inside *register*."""
    lo, hi = register
    if lo >= hi:
        return False
    first_possible: bool = any(
        lo <= _degree_octave_midi(degree=degrees[0], octave=o, key=key) <= hi
        for o in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1)
    )
    if not first_possible:
        return False
    octaves: list[int] = assign_octaves(degrees=degrees, key=key, register=register)
    pitches: list[int] = [
        _degree_octave_midi(degree=d, octave=o, key=key)
        for d, o in zip(degrees, octaves)
    ]
    return all(lo <= p <= hi for p in pitches)


# ---------------------------------------------------------------------------
# Treatment selection
# ---------------------------------------------------------------------------


def treatment_for(
    section: str,
    tension: float,
    voice_count: int,
    pair: GeneratedSubjectPair,
) -> str:
    """Treatment table (entry_planner.md). Stretto requires a viable
    offset on the pair (the generator only stores one after its stretto
    gates pass, so presence == viability).

    The table PROPOSES; _build_entry's realisation gate disposes: a
    proposed treatment is admitted only if some anchor candidate
    renders fault-free, otherwise the entry falls back to statement
    (v1.1 item 2, finding #0009)."""
    stretto_viable: bool = pair.stretto_offset is not None
    if section == "exposition":
        return "statement"
    if section == "development":
        if tension >= 0.7 and voice_count >= 2:
            return "stretto" if stretto_viable else "inversion"
        if 0.5 <= tension < 0.7 and voice_count >= 2:
            return "inversion"
        if 0.3 <= tension < 0.5:
            return "fragmentation"
        return "statement"
    if section == "peroration":
        if tension >= 0.6 and voice_count >= 2 and stretto_viable:
            return "stretto"
        return "statement"
    assert False, f"Unknown section {section!r}"


# ---------------------------------------------------------------------------
# Register derivation per entry
# ---------------------------------------------------------------------------


def _registers_for_entry(
    voices: list[int],
    bar: int,
    arc: DramaturgicArc,
    scoring: Scoring,
    total_bars: int,
) -> dict[int, tuple[int, int]]:
    """Arc-derived registers for the active voices, with the S10
    separation check and S11 proximity compression."""
    register: dict[int, tuple[int, int]] = {
        v: arc_planner.register_target(
            arc=arc, voice=v, bar=bar, scoring=scoring, total_bars=total_bars,
        )
        for v in voices
    }
    ordered: list[int] = sorted(register)  # voice 0 = highest by convention
    for hi_v, lo_v in zip(ordered, ordered[1:]):
        # S10: non-overlap.
        if register[hi_v][0] - register[lo_v][0] < S10_MIN_SEPARATION:
            raise ValueError(
                f"S10: registers overlap at bar {bar}: voice {hi_v} "
                f"{register[hi_v]} vs voice {lo_v} {register[lo_v]}"
            )
        # S11: proximity; compress in 1-semitone steps if too far apart.
        gap: int = register[hi_v][0] - register[lo_v][1]
        while gap > S11_MAX_GAP:
            new_lo: tuple[int, int] = (register[lo_v][0], register[lo_v][1] + 1)
            new_hi: tuple[int, int] = (register[hi_v][0] - 1, register[hi_v][1])
            if (
                new_lo[1] - new_lo[0] < MIN_REGISTER_WIDTH
                or new_hi[1] - new_hi[0] < MIN_REGISTER_WIDTH
                or new_hi[0] - new_lo[0] < S10_MIN_SEPARATION
            ):
                raise ValueError(
                    f"S11: voices {hi_v}/{lo_v} at bar {bar} are {gap} "
                    f"semitones apart at closest approach and compression "
                    f"cannot close the gap: {register[hi_v]} vs {register[lo_v]}"
                )
            register[lo_v] = new_lo
            register[hi_v] = new_hi
            gap = register[hi_v][0] - register[lo_v][1]
    return register


def fit_register(
    degrees: list[int],
    key: str,
    register: tuple[int, int],
    instrument_range: tuple[int, int],
    voice: int,
    bar: int,
) -> tuple[int, int]:
    """Return a register the degree line fits.

    The arc register is a target, not a hard constraint (L003: soft
    hints only). Ladder: progressive symmetric widening (3, 6, 9, ...
    semitones, clamped to the instrument), then an octave shift either
    way, then the full instrument range. Raises only when the line
    cannot be placed anywhere on the instrument — an inconsistent
    plan, not a routine musical situation."""
    if register_fits(degrees=degrees, key=key, register=register):
        return register
    lo, hi = register
    ilo, ihi = instrument_range
    for pad in range(3, (ihi - ilo) + 1, 3):
        widened: tuple[int, int] = (max(ilo, lo - pad), min(ihi, hi + pad))
        if register_fits(degrees=degrees, key=key, register=widened):
            _logger.debug(
                "register widened by %d for voice %d at bar %d: %s -> %s",
                pad, voice, bar, register, widened,
            )
            return widened
        if widened == (ilo, ihi):
            break
    for shift in (12, -12):
        shifted: tuple[int, int] = (
            max(ilo, lo + shift), min(ihi, hi + shift),
        )
        if shifted[1] - shifted[0] >= MIN_REGISTER_WIDTH and register_fits(
            degrees=degrees, key=key, register=shifted,
        ):
            return shifted
    if register_fits(degrees=degrees, key=key, register=instrument_range):
        return instrument_range
    raise ValueError(
        f"Subject cannot be placed: voice {voice}, key {key!r}, bar {bar}, "
        f"register {register}, instrument range {instrument_range}"
    )


# ---------------------------------------------------------------------------
# Octave assignment per treatment
# ---------------------------------------------------------------------------


def _inversion_octaves(
    pair: GeneratedSubjectPair,
    key: str,
    register: tuple[int, int],
    instrument_range: tuple[int, int],
) -> tuple[list[int], list[int]]:
    """(inverted_degrees, octaves) mirroring the forward statement
    around its opening pitch (entry_planner.md inversion rule).

    Mirror targets are clamped: candidate octaves outside the
    instrument are excluded, and candidates inside the register are
    preferred — an unconstrained mirror of a descending subject
    anchored near the apex rides above both."""
    anchor: int = pair.subject_degrees[0]
    inv_degrees: list[int] = [
        ((2 * anchor - d - 1) % 7) + 1 for d in pair.subject_degrees
    ]
    # Forward reference line from the pair's explicit pitch levels
    # (#0011): the register is a soft hint (L003) and the mirror must
    # reflect the pair's true contour, not a greedy re-derivation —
    # assign_octaves also raises when a narrow register contains no
    # octave of the opening degree (e.g. (76, 84) has no D for Dm).
    forward: list[int] = pl_anchored_octaves(
        degrees=pair.subject_degrees,
        pitch_levels=pair.subject_pitch_levels,
        key=key, register=register,
    )
    anchor_midi: int = _degree_octave_midi(degree=anchor, octave=forward[0], key=key)
    ilo, ihi = instrument_range
    lo, hi = register
    octaves: list[int] = []
    for i, inv_d in enumerate(inv_degrees):
        fwd_midi: int = _degree_octave_midi(
            degree=pair.subject_degrees[i], octave=forward[i], key=key,
        )
        mirror: int = 2 * anchor_midi - fwd_midi
        candidates: list[tuple[int, int]] = [
            (o, _degree_octave_midi(degree=inv_d, octave=o, key=key))
            for o in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1)
        ]
        playable: list[tuple[int, int]] = [
            (o, m) for o, m in candidates if ilo <= m <= ihi
        ]
        assert playable, (
            f"Inverted degree {inv_d} has no octave on the instrument "
            f"({ilo}, {ihi}) in {key!r}"
        )
        in_register: list[tuple[int, int]] = [
            (o, m) for o, m in playable if lo <= m <= hi
        ]
        pool: list[tuple[int, int]] = in_register if in_register else playable
        best_o, _m = min(pool, key=lambda t: (abs(t[1] - mirror), t[0]))
        octaves.append(best_o)
    return inv_degrees, octaves


def _line_for_voice(
    treatment: str,
    pair: GeneratedSubjectPair,
    voice_is_lead: bool,
) -> tuple[list[int], list[int]]:
    """The (degrees, pitch_levels) a voice plays under this treatment.

    The pair's explicit pitch levels ARE the validated contour; entry
    octaves derive from them via one anchor octave per voice. Per-note
    greedy octave assignment re-invented the contour and manufactured
    parallels the pair never had."""
    if voice_is_lead or treatment == "stretto":
        return pair.subject_degrees, pair.subject_pitch_levels
    return pair.cs1_degrees, pair.cs1_pitch_levels


def pl_anchored_octaves(
    degrees: list[int],
    pitch_levels: list[int],
    key: str,
    register: tuple[int, int],
    first_target: int | None = None,
    ceiling: int | None = None,
    floor: int | None = None,
) -> list[int]:
    """Octave-per-note from one anchor octave + the line's pitch levels.

    The anchor (first-note octave) is the one placing the opening pitch
    nearest *first_target* (register centre when None) with the whole
    line as close to the register as an octave shift allows; every
    other note's octave follows from pos = anchor_pos + (pl - pl0).
    Contour is exactly the pair's — never re-derived (L025: explicit;
    D010: the validated relative motion is preserved by construction).

    *ceiling* and *floor* are the keyboard-wide tessitura band
    (#0018 OD-4 above; v1_5 OD-C below): a line wider than its
    register window must overflow somewhere, and overflow OUTSIDE
    the band outranks every other criterion — lines may visit the
    extreme keys, never camp on them. With both bounds set the
    breach sum compresses excursions instead of diving.
    """
    assert len(degrees) == len(pitch_levels) and len(degrees) > 0
    lo, hi = register
    if first_target is not None:
        # Bounded coupling (v1_3_plan item 7, OD-4; #0015): the
        # vertical anchor holds WITHIN the voice's territory — it may
        # pull the opening pitch at most a fifth beyond the register
        # edges, never drag the whole voice into the other's range.
        first_target = max(
            lo - PL_ANCHOR_REGISTER_MARGIN_SEMITONES,
            min(first_target, hi + PL_ANCHOR_REGISTER_MARGIN_SEMITONES),
        )
    centre: int = (lo + hi) // 2 if first_target is None else first_target

    def line_pitches(first_octave: int) -> list[int]:
        base: int = first_octave * 7 + (degrees[0] - 1)
        return [
            _midi_at_pos(pos=base + pl - pitch_levels[0], key=key)
            for pl in pitch_levels
        ]

    # Ranking: a register is a soft hint (L003) but the anchor target —
    # when given — encodes a vertical relationship to the other voice,
    # which matters more than per-voice register fidelity. Tessitura
    # breaches outrank both (#0018).
    candidates: list[tuple[int, int, int, int]] = []  # (cap, |first-centre|, excess, octave)
    for o in range(MIDI_OCTAVE_MIN, MIDI_OCTAVE_MAX + 1):
        pitches: list[int] = line_pitches(first_octave=o)
        excess: int = sum(
            max(0, lo - p) + max(0, p - hi) for p in pitches
        )
        cap_excess: int = (
            sum(max(0, p - ceiling) for p in pitches)
            if ceiling is not None else 0
        ) + (
            sum(max(0, floor - p) for p in pitches)
            if floor is not None else 0
        )
        candidates.append((cap_excess, abs(pitches[0] - centre), excess, o))
    if first_target is None:
        _cap, _dist, _excess, best_o = min(
            (c for c in candidates), key=lambda t: (t[0], t[2], t[1], t[3]),
        )
    else:
        _cap, _dist, _excess, best_o = min(candidates)
    return [
        (best_o * 7 + (degrees[0] - 1) + pl - pitch_levels[0]) // 7
        for pl in pitch_levels
    ]


def _midi_at_pos(pos: int, key: str) -> int:
    from subject_generator.harmony import diatonic_pos_to_midi
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    return diatonic_pos_to_midi(pos=pos, root_pc=root_pc, scale=scale)


def _fit_and_assign(
    treatment: str,
    pair: GeneratedSubjectPair,
    key: str,
    register: dict[int, tuple[int, int]],
    lead_voice: int,
    cs_voice: int | None,
    scoring: Scoring,
    bar: int,
    cs_anchor_below: int = 9,
    lead_drop: int = 0,
) -> tuple[dict[int, tuple[int, int]], dict[int, list[int]]]:
    """Fit each active voice's register to its line, then assign explicit
    octaves. Returns the (possibly widened) register dict and octaves."""
    fitted: dict[int, tuple[int, int]] = dict(register)
    octaves: dict[int, list[int]] = {}
    voices: list[tuple[int, bool]] = [(lead_voice, True)]
    if cs_voice is not None:
        voices.append((cs_voice, False))
    lead_first_pitch: int | None = None
    for voice, is_lead in voices:
        degrees, pls = _line_for_voice(
            treatment=treatment, pair=pair, voice_is_lead=is_lead,
        )
        inst = scoring.assignments[voice]
        if is_lead and treatment == "inversion":
            inv_degrees, octs = _inversion_octaves(
                pair=pair, key=key, register=fitted[voice],
                instrument_range=(inst.sounding_low, inst.sounding_high),
            )
            octaves[voice] = octs
            lead_first_pitch = _degree_octave_midi(
                degree=inv_degrees[0], octave=octs[0], key=key,
            )
        else:
            # The counter voice anchors below the lead's actual opening
            # pitch (not its own register centre): the pair's verticals
            # were validated with the subject above the CS. Computed
            # here once, explicitly — not render-time proximity (L025).
            target: int | None = None
            if not is_lead and lead_first_pitch is not None:
                target = lead_first_pitch - cs_anchor_below
            elif is_lead and lead_drop:
                lo_r, hi_r = fitted[voice]
                target = (lo_r + hi_r) // 2 - lead_drop
            # The voice's own body planning band (#0079): a keyboard's two
            # hands share one body, so this is the historic piece-wide union
            # (byte-identical); a consort voice rides its own instrument, so
            # the line is anchored inside THAT recorder's compass instead of
            # the consort-wide union it used to overflow (A006, A007 via the
            # single-source Scoring.voice_planning_band).
            band_floor, band_ceiling = scoring.voice_planning_band()[voice]
            octaves[voice] = pl_anchored_octaves(
                degrees=degrees,
                pitch_levels=pls,
                key=key,
                register=fitted[voice],
                first_target=target,
                ceiling=band_ceiling,
                floor=band_floor,
            )
            if is_lead:
                lead_first_pitch = _degree_octave_midi(
                    degree=degrees[0], octave=octaves[voice][0], key=key,
                )
    return fitted, octaves


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def plan_lead_schedule(
    *,
    voice_count: int,
    entry_voice_order: list[int],
    strategy: str,
    rng: "random.Random | None",
) -> LeadSchedule:
    """The Form-axis lead-rotation schedule (Phase 4) for the rotating
    (development/peroration) entries.

    `round_robin` reproduces the historical fixed alternation exactly — the
    lead cycles through `entry_voice_order` by entry index — so a genre on
    the default is byte-identical. `woven` draws a seed-varied lead order
    (A005: from the planner's rng), a permutation of the voices so every
    voice still leads its fair share but not in a fixed ascending cycle, so
    turn-taking reads as conversation rather than a metronome."""
    if strategy == "round_robin":
        return LeadSchedule(strategy=strategy, order=tuple(entry_voice_order))
    assert strategy == "woven", (
        f"unknown lead_strategy {strategy!r}; brief_resolver validates this"
    )
    assert rng is not None, (
        "the woven lead strategy is seed-varied and needs an rng (A005)"
    )
    woven: list[int] = list(entry_voice_order)
    rng.shuffle(woven)
    return LeadSchedule(strategy=strategy, order=tuple(woven))


def plan_entries(
    key_journey: list[tuple[int, str]],
    cadences: list[CadenceSpec],
    arc: DramaturgicArc,
    pair: GeneratedSubjectPair,
    voice_count: int,
    total_bars: int,
    scoring: Scoring,
    entry_voice_order: list[int] | None = None,
    anacrusis: Fraction = Fraction(0),
    lead_strategy: str = LEAD_STRATEGY_DEFAULT,
    lead_rng: "random.Random | None" = None,
) -> list[EntrySpec]:
    """Entries for exposition, development, and peroration.

    anacrusis: the entrance breath (v1.2 item 6); the realisation gate
    renders candidates with it so the gate judges what will sound."""
    # Two-voice keyboard or three-voice consort (three_voice_texture.md,
    # TV-1/TV-3). The exposition, development and peroration layout below is
    # written over entry_voice_order / range(voice_count), so it carries N
    # voices; brief_resolver already pins voice_count to {2, 3}.
    assert voice_count in (2, 3), (
        f"voice_count must be 2 or 3, got {voice_count}"
    )
    if entry_voice_order is None:
        entry_voice_order = list(range(voice_count))
    if sorted(entry_voice_order) != list(range(voice_count)):
        raise ValueError(
            f"entry_voice_order {entry_voice_order} is not a permutation of "
            f"range({voice_count})"
        )

    # The lead-rotation schedule (Phase 4): which voice leads each rotating
    # (development/peroration) entry. round_robin reproduces the old fixed
    # alternation exactly; woven is seed-varied.
    lead_schedule: LeadSchedule = plan_lead_schedule(
        voice_count=voice_count,
        entry_voice_order=entry_voice_order,
        strategy=lead_strategy,
        rng=lead_rng,
    )

    subject_bars: Fraction = sum(pair.subject_durations, Fraction(0)) / (
        Fraction(pair.metre[0], pair.metre[1])
    )
    entry_bars: int = math.ceil(subject_bars)
    assert entry_bars >= 1, f"entry_bars {entry_bars} < 1"

    cadence_bars: set[int] = set()
    for c in cadences:
        cadence_bars.update(range(c.bar - c.bars + 1, c.bar + 1))

    entries: list[EntrySpec] = []

    # --- Exposition: one entry per voice, back to back from bar 1.
    for i, voice in enumerate(entry_voice_order):
        bar: int = 1 + i * entry_bars
        local_key: str = key_at_bar(key_journey=key_journey, bar=bar)
        active: list[int] = [voice] if i == 0 else sorted(entry_voice_order[:i + 1])
        register: dict[int, tuple[int, int]] = _registers_for_entry(
            voices=active, bar=bar, arc=arc, scoring=scoring, total_bars=total_bars,
        )
        cs_voice: int | None = None
        if i > 0:
            others: list[int] = [v for v in active if v != voice]
            cs_voice = others[0]
        register, octaves = _fit_and_assign(
            treatment="statement",
            pair=pair,
            key=local_key,
            register=register,
            lead_voice=voice,
            cs_voice=cs_voice,
            scoring=scoring,
            bar=bar,
        )
        entries.append(EntrySpec(
            bar=bar,
            local_key=local_key,
            lead_voice=voice,
            treatment="statement",
            register=register,
            delay=None,
            entry_bars=entry_bars,
            octaves=octaves,
        ))

    # --- Development: one entry 1 bar after each intermediate cadence.
    final_cadence: CadenceSpec = max(cadences, key=lambda c: c.bar)
    intermediate: list[CadenceSpec] = sorted(
        (c for c in cadences if c is not final_cadence), key=lambda c: c.bar,
    )
    dev_index: int = 0
    # Bars already occupied by placed entries (exposition first, then each
    # development entry as it is scheduled). The shift below must avoid these
    # as well as cadence bars, or two development entries from densely-spaced
    # intermediate cadences double-book a bar (#0091, D008).
    taken: set[int] = set()
    for e in entries:
        taken.update(range(e.bar, e.bar + e.entry_bars))
    for c in intermediate:
        bar = c.bar + 1
        # Shift earlier if the entry would land inside a cadence OR overlap an
        # already-placed entry, but never below bar 1.
        while bar >= 1 and any(
            b in cadence_bars or b in taken
            for b in range(bar, bar + entry_bars)
        ):
            bar -= 1
        if (
            bar < 1
            or bar + entry_bars - 1 > total_bars
            or any(
                b in cadence_bars or b in taken
                for b in range(bar, bar + entry_bars)
            )
        ):
            _logger.warning(
                "development entry after cadence at bar %d does not fit "
                "(no clear non-overlapping slot); skipped",
                c.bar,
            )
            continue
        lead: int = lead_schedule.lead_for(dev_index)
        local_key = key_at_bar(key_journey=key_journey, bar=bar)
        tension: float = arc_planner.tension_at(arc=arc, bar=bar)
        treatment: str = treatment_for(
            section="development",
            tension=tension,
            voice_count=voice_count,
            pair=pair,
        )
        entries.append(_build_entry(
            bar=bar,
            local_key=local_key,
            lead_voice=lead,
            treatment=treatment,
            entry_bars=entry_bars,
            pair=pair,
            arc=arc,
            scoring=scoring,
            total_bars=total_bars,
            voice_count=voice_count,
            anacrusis=anacrusis,
            context_notes=_adjacent_context_notes(
                bar=bar, entry_bars=entry_bars, cadences=cadences,
                planned_entries=entries, exposition_count=voice_count,
                pair=pair, anacrusis=anacrusis,
            ),
        ))
        taken.update(range(bar, bar + entry_bars))
        dev_index += 1

    # --- Peroration: one entry ending DOMINANT_PREP_BARS_FINAL bars
    # before the final cadence begins, leaving an episode gap the
    # harmonic grid turns into the dominant preparation of the close
    # (v1.2 Phase H item 4).
    #
    # #0035: a terminal PAC's dominant preparation is a reserved
    # obligation, not discretionary fill (D002). The pre-#0035 fallback
    # placed the peroration FLUSH against the cadence
    # (final_start - entry_bars), leaving zero episode bars before the
    # close, so the grid's _apply_dominant_prep found no bar and skipped
    # the preparation entirely. The flush fallback is gone: a peroration
    # is admitted only at a position that reserves at least
    # DOMINANT_PREP_BARS_INTERMEDIATE (one bar of V pedal) before the
    # cadence. When neither the full nor the minimal reservation fits,
    # no peroration is placed -- the freed bars become the episode the
    # grid overrides into the close's preparation, which is the point.
    final_start: int = final_cadence.bar - final_cadence.bars + 1
    taken: set[int] = set()
    for e in entries:
        taken.update(range(e.bar, e.bar + e.entry_bars))
    pero_bar: int = -1
    for candidate in (
        final_start - entry_bars - DOMINANT_PREP_BARS_FINAL,
        final_start - entry_bars - DOMINANT_PREP_BARS_INTERMEDIATE,
    ):
        if candidate < 1:
            continue
        bars_used: range = range(candidate, candidate + entry_bars)
        if any(b in cadence_bars for b in bars_used):
            continue
        if any(b in taken for b in bars_used):
            continue
        pero_bar = candidate
        break
    if pero_bar >= 1:
        lead = lead_schedule.lead_for(dev_index)
        local_key = key_at_bar(key_journey=key_journey, bar=pero_bar)
        tension = arc_planner.tension_at(arc=arc, bar=pero_bar)
        treatment = treatment_for(
            section="peroration",
            tension=tension,
            voice_count=voice_count,
            pair=pair,
        )
        entries.append(_build_entry(
            bar=pero_bar,
            local_key=local_key,
            lead_voice=lead,
            treatment=treatment,
            entry_bars=entry_bars,
            pair=pair,
            arc=arc,
            scoring=scoring,
            total_bars=total_bars,
            voice_count=voice_count,
            anacrusis=anacrusis,
            context_notes=_adjacent_context_notes(
                bar=pero_bar, entry_bars=entry_bars, cadences=cadences,
                planned_entries=entries, exposition_count=voice_count,
                pair=pair, anacrusis=anacrusis,
            ),
        ))

    entries.sort(key=lambda e: e.bar)
    # Post-condition guard (D010 detect / D015 do-not-abort): overlaps are
    # prevented at source above. If one still slips through, log it and drop
    # the later entry rather than abort, so the full piece is still generated
    # for diagnosis. For valid plans this is a no-op (deduped == entries).
    deduped: list[EntrySpec] = []
    for e in entries:
        if deduped and e.bar < deduped[-1].bar + deduped[-1].entry_bars:
            _logger.warning(
                "entry at bar %d overlaps the entry at bar %d (%d bars); "
                "dropped -- this is a planning fault to fix at source",
                e.bar, deduped[-1].bar, deduped[-1].entry_bars,
            )
            continue
        deduped.append(e)
    return deduped


# Candidate CS anchor intervals below the lead's opening pitch, in
# preference order (tenth, octave, sixth below the octave, fifth, ...).
CS_ANCHOR_CANDIDATES: tuple[int, ...] = (9, 12, 16, 7, 14, 19, 21, 24, 5)


def _adjacent_context_notes(
    bar: int,
    entry_bars: int,
    cadences: list[CadenceSpec],
    planned_entries: list[EntrySpec],
    exposition_count: int,
    pair: GeneratedSubjectPair,
    anacrusis: Fraction,
) -> list[Note]:
    """Rendered notes of the deterministic sections adjoining the
    entry window (N6 seam contract, #0008): the cadence ending exactly
    at the entry's start, the already-planned development/peroration
    entry ending there, and the cadence starting exactly at the
    entry's end. Render-ahead is legal — stamps depend only on their
    specs — so the #0009 gate judges candidates against the music
    that will actually surround them (the C_13 18.4 class: a
    cadence-to-entry seam parallel no candidate-local check can see).
    Exposition entries are excluded: the exordium recipe, not
    render_entry, realises them."""
    from cadence.cadence_renderer import render_cadence
    from entry.entry_renderer import render_entry

    bl: Fraction = Fraction(pair.metre[0], pair.metre[1])
    notes: list[Note] = []
    for c in cadences:
        ends_at_start: bool = c.bar == bar - 1
        starts_at_end: bool = c.bar - c.bars + 1 == bar + entry_bars
        if ends_at_start or starts_at_end:
            notes.extend(render_cadence(
                spec=c, metre=pair.metre,
                templates_path=CADENCE_TEMPLATES_PATH,
                harmonic_grid=None,
            ))
    for e in planned_entries[exposition_count:]:
        if e.bar + e.entry_bars == bar:
            notes.extend(render_entry(
                spec=e, pair=pair, bar_length=bl, anacrusis=anacrusis,
            ))
    return notes


def _new_faults(
    faults: list,
    baseline: Counter,
) -> list:
    """The faults not already present in the context-only baseline
    (count-aware): the gate judges candidates by what THEY add, so a
    fault the surrounding stamps carry on their own cannot disqualify
    every candidate equally."""
    seen: Counter = Counter()
    out: list = []
    for f in faults:
        key: tuple = (f.kind, f.onset, f.voices, f.detail)
        seen[key] += 1
        if seen[key] > baseline.get(key, 0):
            out.append(f)
    return out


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
    voice_count: int,
    anacrusis: Fraction = Fraction(0),
    context_notes: list[Note] | None = None,
) -> EntrySpec:
    """Build a development/peroration entry.

    Realisation-aware treatment gate (v1.1 item 2, #0009; fallback
    chain extended #0023 Layer 2): the proposed treatment is rendered
    across the anchor-candidate grid and admitted only if some candidate
    passes the piece checker. Otherwise the entry falls back through the
    other single-line treatments — statement, then inversion — and ships
    the first that is fault-free, else the least-faulty across all of
    them. A stretto whose realised overlap parallels irreducibly is the
    motivating case: the overlap is the subject imitating itself, so the
    octave-anchor grid cannot move the (octave-invariant) parallel, and
    when the plain statement also parallels in this voice arrangement
    the inversion is the clean rejection (#0023 stretto class). D010: the
    choice is made here, deterministically, never adjusted after
    rendering.

    context_notes (#0008 seam contract): the adjoining deterministic
    sections' rendered notes; candidates are judged WITH them, counting
    only the faults the candidate adds — the cross-seam D013 walk then
    rejects seam parallels at selection time.
    """
    proposals: list[str] = [treatment]
    for fallback in ("statement", "inversion"):
        if fallback not in proposals:
            proposals.append(fallback)

    best_spec: EntrySpec | None = None
    best_faults: list | None = None
    for proposed in proposals:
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
            anacrusis=anacrusis,
            context_notes=context_notes,
        )
        if not faults:
            if proposed != treatment:
                _logger.info(
                    "entry at bar %d: treatment %r failed the realisation "
                    "gate; fell back to %r (#0009/#0023)",
                    bar, treatment, proposed,
                )
            return spec
        if best_faults is None or len(faults) < len(best_faults):
            best_spec = spec
            best_faults = faults

    assert best_spec is not None and best_faults is not None
    _logger.warning(
        "entry at bar %d (%s, %s): no treatment/anchor candidate is "
        "fault-free; keeping the least-faulty (%d fault(s): %s)",
        bar, best_spec.treatment, local_key, len(best_faults),
        sorted({f.kind for f in best_faults}),
    )
    return best_spec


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
    anacrusis: Fraction = Fraction(0),
    context_notes: list[Note] | None = None,
) -> tuple[EntrySpec, list]:
    """Best (spec, faults) over the anchor-candidate grid for one
    treatment; faults == [] means the realisation gate passed. With
    context_notes the check runs over context + candidate and counts
    only the faults the candidate ADDS (#0008 seam contract)."""
    from checker.piece_checker import check_piece
    from entry.entry_renderer import render_entry

    # The CS rides the opposite OUTER voice; when the lead is itself an
    # interior voice (a development entry can lead from the middle) the CS
    # falls to the top voice instead so it never collides with the lead.
    # For two voices this is 1 - lead_voice (provisional for three voices:
    # full interior counterpoint is the layered-middle work, T1b step 3).
    _present: list[int] = sorted(scoring.assignments)
    _opposite: int = _present[0] + _present[-1] - lead_voice
    cs_voice: int = _opposite if _opposite != lead_voice else _present[0]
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
    delay_candidates: list[Fraction | None] = [None]
    if treatment == "stretto":
        assert pair.stretto_offset is not None, (
            "stretto treatment selected without a viable stretto offset"
        )
        delay_candidates = _stretto_delay_candidates(
            canonical=pair.stretto_offset,
            subject_durations=pair.subject_durations,
            metre=pair.metre,
        )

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
    baseline: Counter = Counter(
        (f.kind, f.onset, f.voices, f.detail)
        for f in (
            check_piece(
                notes=context, metre=pair.metre, voice_ranges=voice_ranges,
            )
            if context else []
        )
    )

    best_spec: EntrySpec | None = None
    best_errors: list | None = None
    best_key: tuple[int, int] | None = None
    # Canonical delay first across the whole register grid, so a stretto
    # whose canonical delay is already best is byte-identical (#0050).
    for delay in delay_candidates:
        for lead_drop in (0, 12, 5, 17):
            for delta in CS_ANCHOR_CANDIDATES:
                register, octaves = _fit_and_assign(
                    treatment=treatment,
                    pair=pair,
                    key=local_key,
                    register=dict(base_register),
                    lead_voice=lead_voice,
                    cs_voice=cs_voice,
                    scoring=scoring,
                    bar=bar,
                    cs_anchor_below=delta,
                    lead_drop=lead_drop,
                )
                candidate: EntrySpec = EntrySpec(
                    bar=bar,
                    local_key=local_key,
                    lead_voice=lead_voice,
                    treatment=treatment,
                    register=register,
                    delay=delay,
                    entry_bars=entry_bars,
                    octaves=octaves,
                )
                notes = render_entry(
                    spec=candidate, pair=pair, bar_length=bl,
                    anacrusis=anacrusis,
                )
                # The gate rejects on ERRORS (D012 tiers, item 10); among
                # error-free candidates it prefers the fewest WARNINGS
                # (item 7: crossing/huddling candidates lose to clean
                # ones without hard-vetoing the treatment). Deterministic:
                # first candidate with the best (errors, warnings) wins.
                # With seam context the candidate answers only for the
                # faults it ADDS (#0008): the cross-seam D013 pair walk
                # now sees the adjacent stamps.
                all_faults = _new_faults(
                    faults=check_piece(
                        notes=context + notes,
                        metre=pair.metre,
                        voice_ranges=voice_ranges,
                    ),
                    baseline=baseline,
                )
                errors = [f for f in all_faults if f.severity == "error"]
                warning_count: int = len(all_faults) - len(errors)
                if not errors and warning_count == 0:
                    return candidate, []
                key: tuple[int, int] = (len(errors), warning_count)
                if best_key is None or key < best_key:
                    best_key = key
                    best_spec = candidate
                    best_errors = errors

    assert best_spec is not None and best_errors is not None
    return best_spec, best_errors
