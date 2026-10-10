"""The gait span renderer: a singable melody over a light, consonant bass, in
triple time. The public ``render_gait`` and its private per-bar sub-steps.

The melody is the formation's first part and the bass its foundation, each
handed in as a ``GaitPart`` (``gait.gait_parts``: the part, its instrument and
its seat target, resolved once per piece; nvoice_parts.md S10.6 item 135) -- the
render reads no rank and no scoring.

Extracted from ``gait_renderer`` (M008 size split): the orchestration is broken
into the harmonic-frame pass, the melodic-anchor pass, and the emit pass (the
melody walked bar by bar, each bar's strong-beat bass slots collected, then the
span's bass laid as ONE line, finding 0362). Each sub-step takes the values it
needs and returns explicit results -- no closure or cross-boundary mutation.
``gait_renderer`` re-exports ``render_gait``.
"""

import logging
from dataclasses import replace
from fractions import Fraction

from common.constants import GAIT_PEAK_STEPS_CHOICES
from common.domain import (
    FigurationSpec,
    GaitVariant,
    HarmonicGrid,
    HarmonicSlot,
    Note,
)
from emission.emit import spell_and_emit
from register.skeleton import PosMidi, key_pos_midi, voice_base_pos
from gait.gait_bass import GaitBassBeat, _gait_bass_line
from gait.gait_melody_walk import (
    _arch_offset,
    _mel_pitch_at,
    _mel_pitch_just_before,
    _nearest_chord_tone,
    _walk_melody_pitches,
)
from gait.gait_parts import GaitPart
from gait.gait_rhythm import _phrase_rhythm, _strong_beat_offsets
from theory.grid_harmony import slot_at
from theory.metre import is_pulse_onset
from tracer import NULL_TRACER, Tracer

logger: logging.Logger = logging.getLogger(__name__)

# The melody's reachable span above its register base (the highest arch peak any
# variant can climb to, plus the highest arch step), so _voice_octave keeps the
# whole tune on the keyboard whichever peak height the seed draws.
_MELODY_MAX_OFFSET: int = max(GAIT_PEAK_STEPS_CHOICES) + 4

# The scale degree stamped on every drone-pedal bass note: the drone IS the home
# key's tonic (degree 1), the pedal's identity. Metadata only -- spell_and_emit
# spells from the natural MIDI + grid, not this degree -- but named, not inlined.
_DRONE_SCALE_DEGREE: int = 1


def _bar_harmonic_frame(
    bars: list[int], bar_length: Fraction, harmonic_grid: HarmonicGrid,
    melody: GaitPart, bass: GaitPart,
) -> tuple[list[PosMidi], list[int], list[int]]:
    """Per-bar harmonic frame: each bar is diatonic to ITS grid slot's local key,
    NOT the span's nominal from_key. A cadence's dominant prep re-keys the span's
    final bar(s) (the grid tonicises the dominant a bar before the stamp); the
    melody and bass must follow the grid there, or they sound the span key's
    degree where the grid wants the tonicised key's (e.g. F-natural under a
    tonicised G dominant, flagged unwarranted_chromatic). D013/D008: the grid is
    the harmonic authority and the generator honours it at source. Each part's
    register base is seated nearest its part's seat target inside its
    instrument's compass (``GaitPart``, item 135). Returns (pos->midi per bar,
    melody register base per bar, bass register base per bar)."""
    bar_pm: list[PosMidi] = []
    mel_base: list[int] = []
    bass_base: list[int] = []
    for bar in bars:
        bar_start: Fraction = (bar - 1) * bar_length
        slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=bar_start)
        local_key: str = slot.local_key
        bar_pm.append(key_pos_midi(key=local_key))
        mel_base.append(voice_base_pos(
            slot=slot, frame_key=local_key,
            target_midi=melody.seat_midi, max_offset=_MELODY_MAX_OFFSET,
            inst_low=melody.instrument.sounding_low, inst_high=melody.instrument.sounding_high,
        ))
        bass_base.append(voice_base_pos(
            slot=slot, frame_key=local_key,
            target_midi=bass.seat_midi, max_offset=0,
            inst_low=bass.instrument.sounding_low, inst_high=bass.instrument.sounding_high,
        ))
    return bar_pm, mel_base, bass_base


def _melodic_anchors(
    n: int, mel_base: list[int], bar_pm: list[PosMidi], variant: GaitVariant,
) -> tuple[list[int], list[int]]:
    """Per-bar melodic anchor (chord tone on the phrase arch), as both a position
    (in its bar's key) and a resolved MIDI pitch, so the next bar's walk can aim
    at it across a key seam. Returns (anchor positions, anchor midi)."""
    anchor_pos: list[int] = []
    anchor_midi: list[int] = []
    for i in range(n):
        ap: int = _nearest_chord_tone(
            base_pos=mel_base[i],
            target_pos=mel_base[i] + _arch_offset(
                i=i, n=n,
                peak_fraction=variant.peak_fraction,
                peak_steps=variant.peak_steps,
            ),
            pos_midi=bar_pm[i],
        )
        anchor_pos.append(ap)
        anchor_midi.append(bar_pm[i](ap))
    return anchor_pos, anchor_midi


def _bass_beats(
    *, i: int, n: int, bar_start: Fraction, bar_end: Fraction,
    strong_offsets: list[Fraction],
    mel_bar: list[tuple[Fraction, Fraction, int, int]],
    mel_events: list[tuple[Fraction, Fraction, int, int]],
    bass_base_pos: int, target_midi: int, inst_low: int, inst_high: int, pos_midi: PosMidi,
    prefer_motion: bool = False,
) -> list[GaitBassBeat]:
    """One bar's strong-beat bass slots: a chord tone on each strong beat, held to
    the next strong beat, consonant below the melody there and parallel-clean. The
    slots of the whole span are laid as ONE line by ``_bass_entries`` (finding
    0362). Force the bass imperfect at BOTH span seams so neither can complete a
    parallel perfect into the abutting cadence stamp: the span's first vertical
    (the cadence->span seam, against the first melody note) and its last (the
    span->cadence seam, against the LAST melody note -- which sounds over this held
    last bass and may be a weak note past this beat's onset, the case a
    strong-beat-only guard misses). Mirrors the cross-rep PairBoundary; #0058's
    seam-veto idea at source.

    The one exception is the piece's FIRST sonority (absolute onset 0, first strong
    beat): it is a structural arrival (the checker's `grid.slots[0].start`) and must
    plant the chord ROOT, not an imperfect inversion (finding 0315). The seam-
    imperfect force is a dodge against a parallel into a PRECEDING stamp, and the
    piece opening has none -- so there it yields to `require_root`.

    Every slot carries the bass part's compass (*inst_low*/*inst_high*) and its
    seat target (*target_midi*, the line's search target where no previous bass
    sounds; item 135). *prefer_motion* marks a MOVING bass (``GaitBassBeat``): the
    surface's ``beat_bass`` sets it, the gait never does."""
    bass_onsets: list[Fraction] = [bar_start + o for o in strong_offsets]
    beats: list[GaitBassBeat] = []
    for j, onset in enumerate(bass_onsets):
        end: Fraction = (
            bass_onsets[j + 1] if j + 1 < len(bass_onsets) else bar_end
        )
        mel_now: int = _mel_pitch_at(mel_bar=mel_bar, when=onset)
        seam_mel: int | None = None
        # The span-open seam-imperfect force skips the piece's FIRST sonority
        # (bar_start == 0, j == 0): there the bass plants the ROOT instead
        # (require_root below), a structural arrival (finding 0315). The force is a
        # dodge against a parallel into a PRECEDING stamp, and the opening has none.
        if i == 0 and j == 0 and bar_start != 0:
            seam_mel = mel_now
        elif i == n - 1 and j == len(bass_onsets) - 1 and not (bar_start == 0 and j == 0):
            # The span-close force yields to the piece's first sonority too: a one-bar first span with one bass
            # onset makes that beat both the opening and the close seam (the phrase plan's first close on bar 2, P1),
            # and the structural arrival plants its root; a parallel into the stamp is a cost, never a veto.
            seam_mel = mel_bar[-1][2]
        beats.append(GaitBassBeat(
            onset=onset, duration=end - onset,
            prev_mel_midi=_mel_pitch_just_before(mel_events=mel_events, when=onset),
            mel_midi=mel_now, bass_base_pos=bass_base_pos, target_midi=target_midi,
            inst_low=inst_low, inst_high=inst_high,
            seam_mel_midi=seam_mel, pos_midi=pos_midi,
            require_root=bar_start == 0 and j == 0,
            prefer_motion=prefer_motion, downbeat=j == 0,
        ))
    return beats


def _bass_entries(
    *, beats: list[GaitBassBeat], drone_pitch: int | None,
) -> list[tuple[Fraction, Fraction, int, int]]:
    """The span's bass rows (onset, duration, midi, degree): the ONE
    preference-first legal line over every strong-beat slot (``_gait_bass_line``,
    finding 0362), so no bar's bass leaves a later strong beat with none.

    When *drone_pitch* is given (the Rameau musette bass_drone idiom) the bass is
    instead a FIXED PEDAL: that one concert-MIDI pitch (the home key's tonic,
    planner-computed once) re-struck on every strong beat, held to the next, on the
    SAME onset/duration grid -- the SAME pitch in every drone bar of every span, a
    bagpipe drone under the moving harmony, not the per-bar chord root. One pitch
    then sounds continuously across the whole span, so _is_pedal_at auto-exempts
    the melody's dissonances over it (R015 as amended); no consonance/seam search
    runs (the pedal IS the idiom)."""
    if drone_pitch is not None:
        return [(b.onset, b.duration, drone_pitch, _DRONE_SCALE_DEGREE) for b in beats]
    line: list[int] = _gait_bass_line(beats=beats)
    return [(b.onset, b.duration, b.pos_midi(p), (p % 7) + 1) for b, p in zip(beats, line)]  # lawcheck: L028 diatonic-degree wrap (position -> scale degree), an identity not a clock


def _emit_gait_bars(
    *, bars: list[int], n: int, bar_length: Fraction, metre: tuple[int, int],
    phrase: list[list[Fraction]], bar_pm: list[PosMidi],
    mel_base: list[int], bass_base: list[int],
    anchor_pos: list[int], anchor_midi: list[int],
    melody: GaitPart, bass: GaitPart,
    strong_offsets: list[Fraction], drone_pitch: int | None = None,
) -> dict[int, list[tuple[Fraction, Fraction, int, int]]]:
    """Emit every bar's melody and bass into the raw (onset, dur, midi, degree)
    stream: each bar's cell from the phrase rhythm plan walked toward the anchor,
    and its strong-beat bass slots collected under it; then the span's bass is laid
    as ONE preference-first legal line over every slot (``_bass_entries``, finding
    0362), so no bar's bass strands the next. When *drone_pitch* is given the bass
    is a fixed re-struck home-tonic pedal instead (see _bass_entries). Returns the
    raw per-voice dict, keyed by the *melody* and *bass* parts (item 135)."""
    raw: dict[int, list[tuple[Fraction, Fraction, int, int]]] = {
        melody.part: [], bass.part: [],
    }
    beats: list[GaitBassBeat] = []
    for i, bar in enumerate(bars):
        bar_start: Fraction = (bar - 1) * bar_length
        bar_end: Fraction = bar * bar_length
        pos_midi: PosMidi = bar_pm[i]
        durs: list[Fraction] = phrase[i]
        onsets: list[Fraction] = []
        t: Fraction = bar_start
        for d in durs:
            onsets.append(t)
            t += d
        is_strong: list[bool] = [
            is_pulse_onset(onset=o, metre=metre) for o in onsets
        ]
        next_anchor_m: int = anchor_midi[i + 1] if i + 1 < n else anchor_midi[i]
        mel_positions: list[int] = _walk_melody_pitches(
            onsets=onsets, is_strong=is_strong, anchor_pos=anchor_pos[i],
            next_anchor_midi=next_anchor_m, chord_base_pos=mel_base[i],
            inst_low=melody.instrument.sounding_low, inst_high=melody.instrument.sounding_high,
            pos_midi=pos_midi,
        )
        for onset, dur, mp in zip(onsets, durs, mel_positions):
            raw[melody.part].append((onset, dur, pos_midi(mp), (mp % 7) + 1))
        mel_bar: list[tuple[Fraction, Fraction, int, int]] = raw[melody.part][-len(durs):]
        beats.extend(_bass_beats(
            i=i, n=n, bar_start=bar_start, bar_end=bar_end,
            strong_offsets=strong_offsets, mel_bar=mel_bar,
            mel_events=raw[melody.part], bass_base_pos=bass_base[i],
            target_midi=bass.seat_midi, inst_low=bass.instrument.sounding_low,
            inst_high=bass.instrument.sounding_high, pos_midi=pos_midi,
        ))
    raw[bass.part].extend(_bass_entries(beats=beats, drone_pitch=drone_pitch))
    return raw


def render_gait(
    spec: FigurationSpec,
    melody: GaitPart,
    bass: GaitPart,
    bar_length: Fraction,
    metre: tuple[int, int],
    harmonic_grid: HarmonicGrid,
    tracer: Tracer = NULL_TRACER,
) -> list[Note]:
    """Render one gait span (a phrase run of non-cadence bars) to Notes: a
    singable melody over a light, consonant bass. *melody* is the formation's
    first part and *bass* its foundation, resolved once per piece by
    ``gait.gait_parts.gait_parts`` and handed in (nvoice_parts.md S10.6 item 135):
    their part indices key the voices, their instruments give the compasses and
    their seat targets the register bases. See the ``gait_renderer`` module
    docstring."""
    variant: GaitVariant | None = spec.gait_variant
    assert variant is not None, (
        "render_gait needs a GaitVariant on the spec; the periodic model draws "
        "it in build_spans (A005). A None variant means a non-periodic span "
        "reached the gait renderer."
    )
    strong_offsets: list[Fraction] = _strong_beat_offsets(
        bar_length=bar_length, metre=metre,
    )
    bars: list[int] = list(range(spec.start_bar, spec.start_bar + spec.bars))
    n: int = len(bars)
    # The phrase's per-bar rhythm: primary/secondary cells arranged by the
    # variant's rhythm plan, last bar the cadence cell (rhythmic-architecture
    # variety). One cell per bar; every cell attacks every strong beat.
    phrase: list[list[Fraction]] = _phrase_rhythm(
        bar_length=bar_length, metre=metre, variant=variant, n_bars=n,
    )
    bar_pm, mel_base, bass_base = _bar_harmonic_frame(
        bars=bars, bar_length=bar_length, harmonic_grid=harmonic_grid,
        melody=melody, bass=bass,
    )
    anchor_pos, anchor_midi = _melodic_anchors(
        n=n, mel_base=mel_base, bar_pm=bar_pm, variant=variant,
    )
    raw: dict[int, list[tuple[Fraction, Fraction, int, int]]] = _emit_gait_bars(
        bars=bars, n=n, bar_length=bar_length, metre=metre, phrase=phrase,
        bar_pm=bar_pm, mel_base=mel_base, bass_base=bass_base,
        anchor_pos=anchor_pos, anchor_midi=anchor_midi,
        melody=melody, bass=bass, strong_offsets=strong_offsets,
        drone_pitch=spec.drone_pitch,
    )
    tracer.trace_decision(
        f"L2g Gait bars {spec.start_bar}-{spec.start_bar + spec.bars - 1} in "
        f"{spec.from_key}: melody (v{melody.part}) over light bass (v{bass.part}) "
        f"[variant motif={variant.motif_rank} cad={variant.cadence_rank} "
        f"peak={variant.peak_fraction}@{variant.peak_steps}]"
    )
    # Coordinated chromatic spelling over both lines, then canonically-sorted
    # Notes (the shared figuration-family tail). Stamp the span's own key so the
    # speller reads the frame off the note, never re-deriving it from the grid (0179).
    return [
        replace(n, local_key=spec.from_key)
        for n in spell_and_emit(raw=raw, harmonic_grid=harmonic_grid)
    ]
