"""The render-mix resolver: turn an ensemble + the composition into the per-voice
realisation the writer applies (render_mix spec sections 4-5).

A ``MixPlan`` is what the writer reads: per voice, its instrument articulation
mix and the spans where it LEADS (everywhere else it is DUCKed), plus the shared
duck treatment. The writer asks ``is_lead(voice, onset)`` per note and reads the
fill / velocity from the instrument (LEAD) or the duck override (DUCK), exactly
disentangled by the ownership rule (section 4.4).

Two builders:

- ``static_mix_plan`` (M1/M2) pins one lead voice for the whole piece -- today's
  ``voice 0``. It proves the instrument-mix + duck machinery while reproducing the
  hand-tuned BFO render byte-for-byte.
- ``resolve_mix_plan`` (M3) builds the lead spans from the most-recent subject
  entry per phrase (the lead timeline), with the subject-statement exemption.
  That is the structural, time-varying duck the operator asked for.

Pure: a ``MixPlan`` is a deterministic function of the ensemble + the plan (no
RNG -- the mix sits past the A005 engraving boundary, spec section 6).
"""
from dataclasses import dataclass, field
from fractions import Fraction

from common.constants import HUMANISATION_TICKS_PER_WHOLE
from common.domain import EntrySpec
from mix.ensemble import Balance, DuckTreatment, EnsembleMix
from mix.instrument_mix import InstrumentMix

# A degenerate (ramp_ms = 0) level step still needs two distinct breakpoint
# onsets to stay strictly increasing; one humanisation tick is the floor -- a
# near-instant step (the click the operator explicitly asked for with ramp 0),
# never an onset collision. Module-private: a single-module realisation concern.
_MIN_RAMP_WHOLE: Fraction = Fraction(1, HUMANISATION_TICKS_PER_WHOLE)


@dataclass(frozen=True)
class VoicePhrasing:
    """One voice's articulation realisation: its instrument mix and the whole-note
    spans where it LEADS. Everywhere outside those spans the voice is DUCKed."""

    instrument: InstrumentMix
    lead_spans: tuple[tuple[Fraction, Fraction], ...]

    def is_lead_at(self, onset: Fraction) -> bool:
        return any(lo <= onset < hi for lo, hi in self.lead_spans)


@dataclass(frozen=True)
class LevelRide:
    """A per-voice mix-level ride in the dB domain (spec section 4.3): breakpoints
    ``(onset_whole, level_db)``, piecewise-linear, held flat before the first and
    after the last. The duck's whole loudness relief (the ownership rule, section
    4.4); realised as CC7 (``value = 127 * 10**(level_db/20)``) for a MIDI target
    or a REAPER ``<VOLENV>`` (M4). Onsets strictly increase."""

    points: tuple[tuple[Fraction, float], ...]

    def __post_init__(self) -> None:
        assert self.points, "LevelRide needs at least one breakpoint"
        prev: Fraction | None = None
        for onset, _db in self.points:
            assert prev is None or onset > prev, (
                f"LevelRide onsets must strictly increase; {onset} <= {prev}"
            )
            prev = onset

    def sample_db(self, t: Fraction) -> float:
        pts: tuple[tuple[Fraction, float], ...] = self.points
        if t <= pts[0][0]:
            return pts[0][1]
        if t >= pts[-1][0]:
            return pts[-1][1]
        for (o0, d0), (o1, d1) in zip(pts, pts[1:]):
            if t <= o1:
                span: Fraction = o1 - o0   # > 0 by invariant
                return d0 + float((t - o0) / span) * (d1 - d0)
        return pts[-1][1]   # unreachable (the t >= last guard covers it)


@dataclass(frozen=True)
class MixPlan:
    """The writer-facing render-mix realisation (spec section 5.1): the per-voice
    phrasing, the shared duck treatment, and (M3) the per-voice mix-level ride. A
    voice with no entry is treated as un-ducked (it plays its notes straight) --
    the corpus/keyboard path never builds a MixPlan at all, so this only guards a
    partial ensemble. ``level_rides`` is empty at M1/M2 (no ride), so the writer
    emits no CC7 and those renders stay byte-identical."""

    voices: dict[int, VoicePhrasing]
    duck: DuckTreatment
    level_rides: dict[int, LevelRide] = field(default_factory=dict)

    def instrument_for(self, voice: int) -> InstrumentMix | None:
        vp: VoicePhrasing | None = self.voices.get(voice)
        return vp.instrument if vp is not None else None

    def is_lead(self, voice: int, onset: Fraction) -> bool:
        vp: VoicePhrasing | None = self.voices.get(voice)
        return vp.is_lead_at(onset) if vp is not None else True


def static_mix_plan(
    ensemble_mix: EnsembleMix,
    *,
    lead_voice: int,
    total: Fraction,
) -> MixPlan:
    """A MixPlan with one fixed lead voice over ``[0, total)`` -- the M1/M2
    transitional role (today's static ``voice 0`` lead). Every other voice ducks
    for the whole piece. ``ensemble_mix.mixes`` is voice-index-ordered, so voice
    ``i`` rides ``mixes[i]``."""
    assert total > 0, f"static_mix_plan: total must be > 0, got {total}"
    assert 0 <= lead_voice < len(ensemble_mix.mixes), (
        f"static_mix_plan: lead_voice {lead_voice} is not a voice in "
        f"[0, {len(ensemble_mix.mixes)})"
    )
    whole: tuple[tuple[Fraction, Fraction], ...] = ((Fraction(0), total),)
    voices: dict[int, VoicePhrasing] = {
        i: VoicePhrasing(
            instrument=instrument,
            lead_spans=whole if i == lead_voice else (),
        )
        for i, instrument in enumerate(ensemble_mix.mixes)
    }
    return MixPlan(voices=voices, duck=ensemble_mix.balance.duck)


# ---------------------------------------------------------------------------
# M3 -- the lead timeline (spec section 4)
# ---------------------------------------------------------------------------


def _merge_intervals(
    intervals: list[tuple[Fraction, Fraction]],
) -> tuple[tuple[Fraction, Fraction], ...]:
    """The union of half-open ``[lo, hi)`` intervals, sorted and merged (touching
    or overlapping intervals coalesce)."""
    if not intervals:
        return ()
    ordered: list[tuple[Fraction, Fraction]] = sorted(intervals)
    out: list[tuple[Fraction, Fraction]] = [ordered[0]]
    for lo, hi in ordered[1:]:
        prev_lo, prev_hi = out[-1]
        if lo <= prev_hi:
            out[-1] = (prev_lo, max(prev_hi, hi))
        else:
            out.append((lo, hi))
    return tuple(out)


def lead_timeline(
    entries: list[EntrySpec],
    phrase_grid: list[tuple[Fraction, Fraction, bool]],
    bar_length: Fraction,
) -> list[tuple[Fraction, Fraction, int]]:
    """The lead timeline (spec section 4.1): ``(span_lo, span_hi, leader)`` per
    phrase. The leader of a phrase is the lead voice of the most recent subject
    ENTRY -- the foreground follows whoever last took the subject (#0108: track
    the active material, not a fixed function-lead). A subject-free genre names
    no entries, so voice 0 (the figural top) leads -- the historical static
    default. The outright subject-statement exemption is added on top in
    ``resolve_mix_plan`` (``entry_lead_intervals``)."""
    if not entries:
        return [(lo, hi, 0) for lo, hi, _cad in phrase_grid]
    starts: list[tuple[Fraction, int]] = sorted(
        ((e.bar - 1) * bar_length, e.lead_voice) for e in entries
    )
    out: list[tuple[Fraction, Fraction, int]] = []
    for lo, hi, _cad in phrase_grid:
        leader: int = starts[0][1]
        for start, lv in starts:
            if start > lo:
                break
            leader = lv
        out.append((lo, hi, leader))
    return out


def entry_lead_intervals(
    entries: list[EntrySpec],
    bar_length: Fraction,
) -> dict[int, tuple[tuple[Fraction, Fraction], ...]]:
    """The subject-statement exemption spans per voice (spec section 4.2): a voice
    STATING the subject is never ducked, even where the function schedule marks it
    non-lead (the stretto ruling -- the stretto is the point, so both subject
    voices stay un-ducked). Per entry, the span ``[(bar-1)*bl, (bar-1+entry_bars)*
    bl)`` is exempt for that entry's ``lead_voice``."""
    by_voice: dict[int, list[tuple[Fraction, Fraction]]] = {}
    for e in entries:
        start: Fraction = (e.bar - 1) * bar_length
        end: Fraction = (e.bar - 1 + e.entry_bars) * bar_length
        by_voice.setdefault(e.lead_voice, []).append((start, end))
    return {v: _merge_intervals(spans) for v, spans in by_voice.items()}


def _subtract_intervals(
    a: tuple[tuple[Fraction, Fraction], ...],
    b: tuple[tuple[Fraction, Fraction], ...],
) -> tuple[tuple[Fraction, Fraction], ...]:
    """``a`` minus ``b`` -- the parts of the (merged, sorted) intervals ``a`` not
    covered by the (merged, sorted) intervals ``b``."""
    if not b:
        return tuple(a)
    out: list[tuple[Fraction, Fraction]] = []
    for lo, hi in a:
        cursor: Fraction = lo
        for blo, bhi in b:
            if bhi <= cursor or blo >= hi:
                continue
            if blo > cursor:
                out.append((cursor, blo))
            cursor = max(cursor, bhi)
            if cursor >= hi:
                break
        if cursor < hi:
            out.append((cursor, hi))
    return tuple(out)


def _voice_lead_spans(
    voice: int,
    timeline: list[tuple[Fraction, Fraction, int]],
    exempt: tuple[tuple[Fraction, Fraction], ...],
    all_exempt: tuple[tuple[Fraction, Fraction], ...],
    total: Fraction,
) -> tuple[tuple[Fraction, Fraction], ...]:
    """A voice's merged LEAD spans. It leads where it STATES the subject (the
    stretto exemption -- always), UNION where the function schedule names it leader
    AND no voice is stating the subject. A subject statement wins the foreground
    OUTRIGHT (#0105, from Bob's audition): a non-subject function-lead is suppressed
    while another voice speaks the subject, so the subject is heard over -- not
    merely beside -- the lead. When TWO voices state the subject (a real stretto)
    both are exempt and both lead (the operator's stretto ruling is preserved,
    because each voice's own exempt span is added back after the subtraction)."""
    func: tuple[tuple[Fraction, Fraction], ...] = _merge_intervals([
        (max(lo, Fraction(0)), min(hi, total))
        for lo, hi, leader in timeline if leader == voice
    ])
    func_clear: tuple[tuple[Fraction, Fraction], ...] = _subtract_intervals(
        func, all_exempt)
    own_exempt: list[tuple[Fraction, Fraction]] = [
        (max(lo, Fraction(0)), min(hi, total)) for lo, hi in exempt
    ]
    return _merge_intervals(
        [s for s in func_clear if s[0] < s[1]]
        + [s for s in own_exempt if s[0] < s[1]])


def _role_runs(
    lead_spans: tuple[tuple[Fraction, Fraction], ...],
    total: Fraction,
) -> list[tuple[Fraction, Fraction, bool]]:
    """Tile ``[0, total)`` into ``(lo, hi, is_lead)`` runs from the merged lead
    spans -- the gaps between (and around) them are DUCK."""
    runs: list[tuple[Fraction, Fraction, bool]] = []
    cursor: Fraction = Fraction(0)
    for lo, hi in lead_spans:
        if lo > cursor:
            runs.append((cursor, lo, False))
        runs.append((lo, hi, True))
        cursor = hi
    if cursor < total:
        runs.append((cursor, total, False))
    if not runs:
        runs.append((Fraction(0), total, False))
    return runs


def _build_ride(
    runs: list[tuple[Fraction, Fraction, bool]],
    *,
    lead_db: float,
    duck_db: float,
    ramp_whole: Fraction,
) -> LevelRide:
    """The dB level ride for one voice (spec section 4.3): step between the lead
    and duck levels along the role runs, each role change a linear ramp centred on
    the boundary with half-width ``h_eff = min(ramp_whole/2, dA/2, dB/2)``. The
    clamp to half of EACH adjacent run guarantees two ramps never overlap and every
    run keeps a flat plateau at its level (a fast handoff just gets a steeper ramp,
    never a click or an overshoot)."""
    levels: list[tuple[Fraction, Fraction, float]] = [
        (lo, hi, lead_db if is_lead else duck_db) for lo, hi, is_lead in runs
    ]
    merged: list[tuple[Fraction, Fraction, float]] = []
    for lo, hi, lv in levels:
        if merged and merged[-1][2] == lv and merged[-1][1] == lo:
            plo, _phi, plv = merged[-1]
            merged[-1] = (plo, hi, plv)
        else:
            merged.append((lo, hi, lv))
    points: list[tuple[Fraction, float]] = [(merged[0][0], merged[0][2])]
    for (lo_i, hi_i, lv_i), (lo_j, hi_j, lv_j) in zip(merged, merged[1:]):
        boundary: Fraction = hi_i   # == lo_j
        d_i: Fraction = hi_i - lo_i
        d_j: Fraction = hi_j - lo_j
        half: Fraction = min(d_i, d_j) / 2
        h: Fraction = min(ramp_whole / 2, half) if ramp_whole > 0 else Fraction(0)
        if h <= 0:
            h = min(_MIN_RAMP_WHOLE, half)   # ramp 0 -> a near-instant step
        points.append((boundary - h, lv_i))
        points.append((boundary + h, lv_j))
    points.append((merged[-1][1], merged[-1][2]))
    return LevelRide(points=_dedupe_increasing(points))


def _dedupe_increasing(
    points: list[tuple[Fraction, float]],
) -> tuple[tuple[Fraction, float], ...]:
    """Collapse points sharing an onset (a run consumed exactly by its two
    half-ramps lands its left/right ramp at the same midpoint, same level) so the
    breakpoints stay strictly increasing."""
    out: list[tuple[Fraction, float]] = []
    for onset, db in points:
        if out and out[-1][0] == onset:
            out[-1] = (onset, db)   # same onset: keep the later (post-boundary) level
        else:
            out.append((onset, db))
    return tuple(out)


def resolve_mix_plan(
    ensemble_mix: EnsembleMix,
    *,
    phrase_grid: list[tuple[Fraction, Fraction, bool]],
    entries: list[EntrySpec],
    bar_length: Fraction,
    tempo_bpm: int,
    total: Fraction,
) -> MixPlan:
    """The M3 resolver (spec section 4): build each voice's LEAD spans from the
    lead timeline (the most-recent subject entry per phrase) plus the
    subject-statement exemption, and its dB level ride. The duck follows whoever
    holds the material -- the structural, time-varying balance the operator asked
    for. Pure (deterministic past the A005 boundary, section 6)."""
    assert total > 0, f"resolve_mix_plan: total must be > 0, got {total}"
    timeline: list[tuple[Fraction, Fraction, int]] = lead_timeline(
        entries, phrase_grid, bar_length)
    exempt_by_voice: dict[int, tuple[tuple[Fraction, Fraction], ...]] = (
        entry_lead_intervals(entries, bar_length))
    # The union of every voice's subject statements: where ANY voice speaks the
    # subject, only the subject voice(s) lead -- a non-subject function-lead is
    # suppressed there so the subject wins the foreground (#0105, Bob's audition).
    all_exempt: tuple[tuple[Fraction, Fraction], ...] = _merge_intervals(
        [span for spans in exempt_by_voice.values() for span in spans])
    balance: Balance = ensemble_mix.balance
    ramp_whole: Fraction = _ramp_whole(balance.ramp_ms, tempo_bpm)
    voices: dict[int, VoicePhrasing] = {}
    rides: dict[int, LevelRide] = {}
    for i, instrument in enumerate(ensemble_mix.mixes):
        lead_spans: tuple[tuple[Fraction, Fraction], ...] = _voice_lead_spans(
            voice=i, timeline=timeline, exempt=exempt_by_voice.get(i, ()),
            all_exempt=all_exempt, total=total)
        voices[i] = VoicePhrasing(instrument=instrument, lead_spans=lead_spans)
        rides[i] = _build_ride(
            _role_runs(lead_spans, total),
            lead_db=balance.lead.level_db, duck_db=balance.duck.level_db,
            ramp_whole=ramp_whole)
    return MixPlan(voices=voices, duck=balance.duck, level_rides=rides)


def _ramp_whole(ramp_ms: float, tempo_bpm: int) -> Fraction:
    """Convert a tempo-independent ramp width in milliseconds to whole-notes at the
    piece tempo (spec section 4.3): ``ramp_ms/1000 * (tempo_bpm/60) / 4`` -- ms ->
    seconds -> quarter-notes (beats) -> whole-notes (4 quarters). Returns an exact
    Fraction so the ride breakpoints stay rational (determinism)."""
    assert tempo_bpm > 0, f"_ramp_whole: tempo_bpm must be > 0, got {tempo_bpm}"
    # ramp_ms is authored as a round number; carry it exactly as a Fraction.
    ms: Fraction = Fraction(str(ramp_ms)) if isinstance(ramp_ms, float) else Fraction(ramp_ms)
    return ms / 1000 * Fraction(tempo_bpm, 60) / 4
