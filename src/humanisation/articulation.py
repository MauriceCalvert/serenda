"""Articulation model: shorten (or, for sustained notes, lengthen) each
note's sounding duration for expressive detachment.

Every note starts from the profile's default gate, then context nudges
it: phrase endings breathe, fast notes crisp up, leaps detach slightly,
and peaks / resolutions are allowed to sing a little longer. The result
multiplies the time the note has AVAILABLE -- the gap to the next attack in its
own voice, in realised (post-timing) time. Durations are quantised to the tick
grid.

The consort render re-phrases a note's length from its label's instrument fill
(render_mix.md section 5.1), which would throw this gate away. So the part of the gate
no label encodes -- the metric lift, the phrase-end breath and the leap's detachment --
travels to the render as the note's SHAPING (`gate_shaping`, carried on
`humanisation.target.NoteArticulation`): the gate over the same gate at the note's
reference context, which holds what the label already says (melody, fast, peak,
resolution) and sets the rest to neutral (the mean weight over the note's own grid, no
phrase end, no leap). One gate, one source (`note_gate`, L017).
"""
import math
from collections.abc import Callable
from dataclasses import dataclass, replace

from common.constants import (
    ARTICULATION_LABELS,
    HUMANISATION_FAST_NOTE_WHOLE,
    HUMANISATION_LEAP_GATE,
    HUMANISATION_MIN_DURATION_WHOLE,
    HUMANISATION_PEAK_MIN_GATE,
    HUMANISATION_RESOLUTION_MIN_GATE,
    HUMANISATION_STEP_SEMITONES,
    HUMANISATION_TICKS_PER_WHOLE,
)
from humanisation.analysis import NoteContext, PerfNote
from humanisation.profile import ArticulationProfile, HumanisationProfile


def _duration_factor(note: PerfNote, ctx: NoteContext,
                     profile: ArticulationProfile) -> float:
    factor: float = profile.default_gate
    # Metric lift: a note's gate shortens as its metric weight falls, so weak
    # beats lift and the strong beats land full-length. Without this every note
    # detaches by the same fraction and the performance plods (no dance bounce);
    # this is the articulation grammar that differentiates the beats of the bar.
    factor *= 1.0 - profile.metric_articulation * (1.0 - ctx.metric.metric_weight)
    # The melody connects and sings (warmth); the accompaniment stays light.
    if ctx.voice.is_melody:
        factor *= profile.melody_legato
    if ctx.phrase.is_phrase_boundary:
        factor *= profile.phrase_end_gate
    if note.duration < HUMANISATION_FAST_NOTE_WHOLE:
        factor = min(factor, profile.fast_passage_gate)
    if ctx.melodic.is_leap:
        factor *= HUMANISATION_LEAP_GATE
    if ctx.melodic.is_peak:
        factor = max(factor, HUMANISATION_PEAK_MIN_GATE)
    if ctx.harmonic.is_resolution:
        factor = max(factor, HUMANISATION_RESOLUTION_MIN_GATE)
    return factor


# ---------------------------------------------------------------------------
# Abstract articulation labels (perf-render P3, design 4).
#
# Each note carries an abstract label chosen from the already-computed
# slur/phrase/metric/harmonic context. The keyboard realisation is unchanged
# (the duration gate above); a keyswitch target realises the label as the
# target's keyswitch. The label and the duration gate read the SAME signals, so
# overlap and keyswitch agree (design 4). The rules are a priority-ordered list
# (first match wins) -- declarative, not an if-chain (A001).
# ---------------------------------------------------------------------------

# The legal set is `common.constants.ARTICULATION_LABELS` (three layers read it); every rule
# below and the default name one of them (asserted at import).
_DEFAULT_LABEL: str = "non_legato"
# The melody slurs only once it is INSIDE the phrase: a note at or before this
# phrase position re-attacks (a fresh phrase start), so the line breathes
# instead of smearing into one unbroken slur (perf-render P3 refinement, BFO
# ear feedback 2026-06-26).
_LEGATO_MIN_PHRASE_POSITION: float = 0.05


@dataclass(frozen=True)
class _LabelRule:
    """One priority-ordered articulation classification: when `applies` holds
    for a note's (note, context), `label` is chosen and later rules are
    skipped."""

    applies: Callable[[PerfNote, NoteContext], bool]
    label: str


_LABEL_RULES: tuple[_LabelRule, ...] = (
    # A cadential resolution or a melodic peak sings -> held to length.
    _LabelRule(applies=lambda note, ctx: ctx.harmonic.is_resolution, label="tenuto"),
    _LabelRule(applies=lambda note, ctx: ctx.melodic.is_peak, label="tenuto"),
    # A fast note detaches (passage-work) regardless of voice.
    _LabelRule(
        applies=lambda note, ctx: note.duration < HUMANISATION_FAST_NOTE_WHOLE,
        label="staccato"),
    # A leap detaches a touch (the gate shortens it too, so they agree).
    _LabelRule(applies=lambda note, ctx: ctx.melodic.is_leap, label="non_legato"),
    # The melody voice slurs ONLY within a phrase and ONLY stepwise: a leap
    # (rule above) and a fresh phrase start re-attack, and a repeated pitch
    # (interval 0) re-attacks too. Without this the whole top line is one
    # unbroken slur with no attack -- a Mono keyswitch library glides every
    # connected note (BFO ear feedback 2026-06-26).
    _LabelRule(
        applies=lambda note, ctx: (
            ctx.voice.is_melody
            and 0 < abs(ctx.melodic.interval_from_previous) <= HUMANISATION_STEP_SEMITONES
            and ctx.phrase.position_in_phrase > _LEGATO_MIN_PHRASE_POSITION
        ),
        label="legato"),
)


assert {rule.label for rule in _LABEL_RULES} | {_DEFAULT_LABEL} <= ARTICULATION_LABELS, (
    "an articulation rule names a label outside common.constants.ARTICULATION_LABELS; add it there, "
    "or every instrument mix and keyswitch map would miss it")


def articulation_label(note: PerfNote, ctx: NoteContext) -> str:
    """The abstract articulation label for one note (perf-render P3): the first
    rule whose predicate holds, else the lightly-detached default. Pure function
    of the analysis context, so it is deterministic and replayable (A005 does
    not reach this performance layer, but it stays pinnable anyway)."""
    for rule in _LABEL_RULES:
        if rule.applies(note, ctx):
            return rule.label
    return _DEFAULT_LABEL


def _available_time(notes: list[PerfNote]) -> list[float]:
    """Per note, the time until the next attack in its OWN voice, in realised
    (post-timing) time -- the room the note actually has to sound. Infinite for
    the voice's last note and for a note sharing its onset with a successor, so
    the caller's `min` leaves the written duration alone there (a rest after the
    note is room the note must NOT fill).

    The gate must multiply THIS, not the written duration. `apply_timing` has
    already displaced every onset independently (rubato, agogic lean, melodic
    lead, motor, notes inegales), so the written duration is no longer the gap to
    the successor: a gate of 0.98 on a note whose successor moved 10 ms earlier
    still overruns the next attack, by up to 16 ticks at the shipped intensity.
    On a repeated pitch that overrun is destructive -- the writer emits note_on
    before note_off on one key and the sampler's release silences the new note.
    `performable.assert_performable` refuses the result if this ever fails."""
    room: list[float] = [math.inf] * len(notes)
    by_voice: dict[int, list[int]] = {}
    for i, note in enumerate(notes):
        by_voice.setdefault(note.voice, []).append(i)
    for indices in by_voice.values():
        indices.sort(key=lambda i: notes[i].onset)
        successor: float = math.inf
        later: float = math.inf
        for i in reversed(indices):
            onset: float = notes[i].onset
            successor = later if later > onset else successor
            room[i] = successor - onset
            later = onset
    return room


def note_gate(note: PerfNote, ctx: NoteContext, profile: ArticulationProfile,
              intensity: float) -> float:
    """The note's gate eased by *intensity*: the fraction of its available time it
    sounds. `intensity` in [0, 1] lerps the gate toward 1.0 (no change)."""
    return 1.0 + intensity * (_duration_factor(note, ctx, profile) - 1.0)


def gate_shaping(note: PerfNote, ctx: NoteContext, profile: ArticulationProfile,
                 intensity: float) -> float:
    """How much longer or shorter than its label's fill the consort render plays
    this note (render_mix.md section 5.1): the gate over the gate at the note's
    REFERENCE context. The reference keeps what the label already encodes (melody,
    fast, peak, resolution -- each cancels) and neutralises what no label does: the
    metric weight goes to the mean over the note's own written grid in its bar
    (`MetricContext.grid_mean_weight`, so a bar of such notes keeps the fill's mean,
    the length the ear tuned), the phrase end and the leap to none. So a strong beat
    plays above the fill, a weak one lifts below it, a phrase end breathes and a leap
    detaches -- the player's own gate, which the fill alone replaced (the ported
    #0488). 1 exactly at intensity 0. Positive, because every gate factor is
    (`HumanisationProfile` and the metric table bound them at source)."""
    reference: NoteContext = replace(
        ctx,
        metric=replace(ctx.metric, metric_weight=ctx.metric.grid_mean_weight),
        phrase=replace(ctx.phrase, is_phrase_boundary=False),
        melodic=replace(ctx.melodic, is_leap=False),
    )
    return note_gate(note, ctx, profile, intensity) / note_gate(note, reference, profile, intensity)


def apply_articulation(notes: list[PerfNote], contexts: list[NoteContext],
                       profile: HumanisationProfile,
                       intensity: float) -> list[PerfNote]:
    """Reshape durations. `intensity` in [0, 1] lerps each gate toward 1.0
    (no change), so at low intensity the detachment is gentle and at 0 the
    durations are untouched."""
    articulation: ArticulationProfile = profile.articulation
    room: list[float] = _available_time(notes)
    result: list[PerfNote] = []
    for i, (note, ctx) in enumerate(zip(notes, contexts)):
        eased: float = note_gate(note, ctx, articulation, intensity)
        scaled: float = min(note.duration, room[i]) * eased
        ticks: int = max(1, round(scaled * HUMANISATION_TICKS_PER_WHOLE))
        duration: float = max(
            HUMANISATION_MIN_DURATION_WHOLE, ticks / HUMANISATION_TICKS_PER_WHOLE)
        result.append(replace(note, duration=duration))
    return result
