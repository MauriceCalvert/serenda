"""HarmonicGrid planner -- per-bar/half-bar functional harmony.

v1_2_plan Phase H item 1: the planner produces a grid of harmonic
functions (T/PD/D plus secondary dominants) covering every bar. It is
constructed AFTER entries/episodes/cadences (it reads their bar
ownership) and consumed at render time: the episode solver takes
chord-tone context from it, the renderers take chromatic spelling
(OD-1/B2 leading tones) from it, and the piece checker takes the
chromatic warrant from it.

Slot assignment by bar owner:
- cadence bars: approach bar splits PD | D (harmonic-rhythm
  acceleration, item 5); resolution bar is T (PAC/IAC), the
  submediant (DC) or the dominant (HC).
- entry bars: tonic for the first half of the entry, dominant-rooted
  for the second (the convention the subject generator's own
  harmonic_annotation heuristic states).
- episode bars: the sounding repetition root (transposition_interval
  * repetition + pl_offset), the same root the voices are transposed
  by; free-tail bars are pre-dominant (PD).
- dominant preparation (item 4): episode bars immediately before a
  full cadence are overridden to a V prolongation; the final close
  gets V/V then V (secondary dominant), intermediate PACs one bar
  of V.

A D-function slot carries the true dominant chord (major third =
leading tone) only where the dominant FUNCTIONS: cadences, preps,
secondary dominants, and slots resolving down a fifth into a T slot.
Sequence-interior minor v keeps its natural third -- B2 licenses the
leading tone where dominant function holds, and a passing sequence
step is not a functioning dominant.

Spec: docs/Tier4_Specs/harmonic_grid.md.
"""

import logging
from dataclasses import dataclass, replace
from fractions import Fraction
from pathlib import Path

import yaml

from common.constants import (
    _ROOT,
    CADENCE_TEMPLATES_SELF_PREPARED,
    DOMINANT_PREP_BARS_FINAL,
    DOMINANT_PREP_BARS_INTERMEDIATE,
    HARMONIC_FUNCTIONS,
)
from common.domain import (
    CadenceSpec,
    EntrySpec,
    EpisodeSpec,
    FigurationSpec,
    GeneratedSubjectPair,
    HarmonicGrid,
    HarmonicSlot,
)
from episode.episode_planner import _statement_span
from planner.key_planner import dominant, key_at_bar
from subject_generator.harmony import (
    MAJOR_SCALE_ST,
    MINOR_SCALE_ST,
    parse_key,
    wrap_degree,
)
from subject_generator.metre import bar_length
from tracer import get_tracer

_logger: logging.Logger = logging.getLogger(__name__)

_FUNCTIONS_PATH: Path = _ROOT / "data" / "harmony" / "functions.yaml"
_FUNCTION_TABLE_CACHE: dict[str, dict[int, tuple[str, str]]] | None = None


# ---------------------------------------------------------------------------
# Pitch-class helpers
# ---------------------------------------------------------------------------


def natural_scale_pcs(key: str) -> tuple[int, ...]:
    """The seven natural-scale pitch classes of *key*, by degree."""
    root_pc, mode = parse_key(key=key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    return tuple((root_pc + s) % 12 for s in scale)


def triad_pcs(key: str, root_degree: int) -> frozenset[int]:
    """Natural-scale triad pitch classes on *root_degree* of *key*."""
    assert 1 <= root_degree <= 7, f"root_degree {root_degree} outside [1, 7]"
    pcs: tuple[int, ...] = natural_scale_pcs(key=key)
    return frozenset(pcs[(root_degree - 1 + i) % 7] for i in (0, 2, 4))


def dominant_triad_pcs(key: str) -> frozenset[int]:
    """The TRUE dominant triad of *key*: major third (leading tone)
    regardless of mode."""
    tonic_pc: int = parse_key(key=key)[0]
    return frozenset({
        (tonic_pc + 7) % 12,
        (tonic_pc + 11) % 12,
        (tonic_pc + 2) % 12,
    })


def raised_from_chord(
    chord_pcs: frozenset[int],
    local_key: str,
) -> frozenset[int]:
    """Natural pcs of *local_key* that the chord requires raised.

    Every chord pc must be diatonic to local_key or one semitone above
    a diatonic pc (the B2 warrant); anything else is a construction
    error."""
    scale: frozenset[int] = frozenset(natural_scale_pcs(key=local_key))
    raised: set[int] = set()
    for pc in chord_pcs:
        if pc in scale:
            continue
        natural: int = (pc - 1) % 12
        assert natural in scale, (
            f"chord pc {pc} is neither diatonic nor a raised diatonic "
            f"in {local_key!r} (chord {sorted(chord_pcs)})"
        )
        raised.add(natural)
    return frozenset(raised)


def slot_at(grid: HarmonicGrid, onset: Fraction) -> HarmonicSlot:
    """The slot sounding at *onset*. Asserts coverage."""
    for s in grid.slots:
        if s.start <= onset < s.end:
            return s
    assert False, (
        f"onset {onset} not covered by the harmonic grid "
        f"[{grid.slots[0].start}, {grid.slots[-1].end})"
    )


def chord_degrees_in_frame(
    slot: HarmonicSlot,
    frame_key: str,
) -> frozenset[int]:
    """The slot chord as 1-based degrees of *frame_key*'s natural scale.

    A chord pc one semitone above a natural pc maps to that natural
    degree: the solver then favours the leading tone's DEGREE, and the
    renderer raises the pitch at emission (spell_line)."""
    pcs: tuple[int, ...] = natural_scale_pcs(key=frame_key)
    out: set[int] = set()
    for d in range(1, 8):
        nat: int = pcs[d - 1]
        if nat in slot.chord_pcs or (nat + 1) % 12 in slot.chord_pcs:
            out.add(d)
    return frozenset(out)


def chord_context_at_onsets(
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    onsets: list[Fraction],
) -> list[frozenset[int]]:
    """Chord-tone degrees (in *frame_key*) at each onset, read from the
    HarmonicGrid slot sounding there. The onset-addressable form of the
    per-grid chord context (`episode.render_knots._grid_chord_context`, which
    delegates here). The F4b function realisers query it to build a COMPUTED
    attack grid's chord context at onsets that need not lie on any voice's own
    rhythm grid (FD-10) -- re-sampling the voice's own `chord_tones_per_beat`
    (itself this query sampled at the voice's onsets) would inherit a stale
    chord across an in-gap harmonic change, so the realiser goes to the source."""
    return [
        chord_degrees_in_frame(
            slot=slot_at(grid=harmonic_grid, onset=o), frame_key=frame_key,
        )
        for o in onsets
    ]


def leading_tone_context_at_onsets(
    harmonic_grid: HarmonicGrid,
    frame_key: str,
    onsets: list[Fraction],
) -> list[int | None]:
    """Leading-tone degree (in *frame_key*) at each onset, or None where no
    functioning dominant warrants a raise (#0046/#0047). The onset-addressable
    form of `episode.render_knots._grid_leading_tone_context` (which delegates
    here). A functioning-dominant slot (function 'D' with a raised natural pc
    diatonic to the frame) contributes its leading-tone degree; otherwise None
    (the bonus stays inert, or the raised pc is cross-frame -- skip rather than
    misassign)."""
    frame_pcs: tuple[int, ...] = natural_scale_pcs(key=frame_key)
    out: list[int | None] = []
    for o in onsets:
        slot: HarmonicSlot = slot_at(grid=harmonic_grid, onset=o)
        lt: int | None = None
        if slot.function == "D":
            for pc in sorted(slot.raised_natural_pcs):
                if pc in frame_pcs:
                    lt = frame_pcs.index(pc) + 1
                    break
        out.append(lt)
    return out


def spell_line(
    midis: list[int],
    onsets: list[Fraction],
    grid: HarmonicGrid,
) -> list[int]:
    """Chromatic spelling for ONE voice line in onset order (OD-1/B2).

    This is the raise component of L025 pitch computation, applied at
    line scope because the melodic-minor convention needs neighbours:

    - Pass 1, chord raises: a natural pc listed in the slot's
      raised_natural_pcs is raised one semitone, EXCEPT when the line
      falls away from it by step (descending lines keep the natural
      form; a falling leading tone is no leading tone).
    - Pass 2, ascending submediant: a natural 6th stepping up into a
      raised leading tone is raised too, removing the augmented
      second pass 1 would otherwise create.
    """
    assert len(midis) == len(onsets), (
        f"spell_line: {len(midis)} midis vs {len(onsets)} onsets"
    )
    slots: list[HarmonicSlot] = [
        slot_at(grid=grid, onset=o) for o in onsets
    ]
    out: list[int] = list(midis)
    for i, (midi, slot) in enumerate(zip(midis, slots)):
        pc: int = midi % 12
        if pc not in slot.raised_natural_pcs:
            continue
        if i + 1 < len(midis):
            nxt: int = midis[i + 1]
            if nxt < midi and midi - nxt <= 2:
                continue  # stepwise descent: natural form
        out[i] = midi + 1
    for i in range(len(out) - 1):
        if out[i] != midis[i]:
            continue  # already raised
        if out[i + 1] == midis[i + 1]:
            # The next note was NOT raised by pass 1 -- without that
            # there is no augmented second to remove. (In major keys
            # the raised-7th pc equals the tonic pc, so an innocent
            # 6 -> 1 minor third would otherwise be mangled.)
            continue
        if out[i + 1] - out[i] != 3:
            continue  # not an augmented second
        scale: tuple[int, ...] = natural_scale_pcs(key=slots[i].local_key)
        if (
            midis[i] % 12 == scale[5]
            and out[i + 1] % 12 == (scale[6] + 1) % 12
        ):
            out[i] = midis[i] + 1
    return out


def spell_lines(
    lines: list[tuple[list[int], list[Fraction]]],
    grid: HarmonicGrid,
) -> list[list[int]]:
    """Coordinated chromatic spelling for ALL voices of a section
    (v1_3_plan item 4, OD-3 ruled "suppress").

    Each line is spelled provisionally by spell_line, then raises are
    SUPPRESSED wherever another voice emits the natural form of the
    same pc inside the same slot window -- one mode per slot, the
    natural line stands (no simultaneous or near false relations).
    Suppressing a raised 7th cascades: a melodic 6th raised only to
    meet it reverts too (no augmented second left behind)."""
    provisional: list[list[int]] = [
        spell_line(midis=midis, onsets=onsets, grid=grid)
        for midis, onsets in lines
    ]
    slot_keys: list[list[Fraction]] = [
        [slot_at(grid=grid, onset=o).start for o in onsets]
        for _midis, onsets in lines
    ]

    # Natural pcs each voice emits per slot (post-provisional: a note
    # the voice did NOT raise).
    naturals_by_slot: dict[Fraction, set[int]] = {}
    for li, (midis, _onsets) in enumerate(lines):
        for i, nat in enumerate(midis):
            if provisional[li][i] == nat:
                naturals_by_slot.setdefault(slot_keys[li][i], set()).add(
                    nat % 12
                )

    out: list[list[int]] = [list(p) for p in provisional]
    for li, (midis, _onsets) in enumerate(lines):
        for i, nat in enumerate(midis):
            if out[li][i] == nat:
                continue  # not raised
            conflict: bool = False
            for lj, (mj, _oj) in enumerate(lines):
                if lj == li:
                    continue
                for j, nj in enumerate(mj):
                    if (
                        slot_keys[lj][j] == slot_keys[li][i]
                        and provisional[lj][j] == nj
                        and nj % 12 == nat % 12
                    ):
                        conflict = True
                        break
                if conflict:
                    break
            if conflict:
                out[li][i] = nat
        # Cascade: suppression must not leave augmented seconds
        # behind -- wherever an adjacent pair now spans 3 semitones and
        # exactly one side is raised, that raise reverts too (the
        # ascent falls back to the natural form as a whole). Reverts
        # only, so the loop terminates.
        changed: bool = True
        while changed:
            changed = False
            for i in range(len(out[li]) - 1):
                gap: int = abs(out[li][i + 1] - out[li][i])
                if gap != 3:
                    continue
                if out[li][i] != midis[i] and out[li][i + 1] == midis[i + 1]:
                    out[li][i] = midis[i]
                    changed = True
                elif out[li][i + 1] != midis[i + 1] and out[li][i] == midis[i]:
                    out[li][i + 1] = midis[i + 1]
                    changed = True
    return out


# ---------------------------------------------------------------------------
# Function table (data/harmony/functions.yaml)
# ---------------------------------------------------------------------------


def _load_function_table() -> dict[str, dict[int, tuple[str, str]]]:
    """mode -> root degree -> (numeral, function), validated."""
    global _FUNCTION_TABLE_CACHE
    if _FUNCTION_TABLE_CACHE is not None:
        return _FUNCTION_TABLE_CACHE
    assert _FUNCTIONS_PATH.exists(), (
        f"Harmonic function table not found: {_FUNCTIONS_PATH}"
    )
    with _FUNCTIONS_PATH.open(encoding="ascii") as fh:
        raw: dict = yaml.safe_load(fh)
    table: dict[str, dict[int, tuple[str, str]]] = {}
    for mode in ("major", "minor"):
        assert mode in raw, f"functions.yaml missing mode {mode!r}"
        table[mode] = {}
        for degree in range(1, 8):
            assert degree in raw[mode], (
                f"functions.yaml {mode}: missing degree {degree}"
            )
            entry: dict = raw[mode][degree]
            numeral: str = str(entry["numeral"])
            function: str = str(entry["function"])
            assert function in HARMONIC_FUNCTIONS, (
                f"functions.yaml {mode} degree {degree}: function "
                f"{function!r} not in {sorted(HARMONIC_FUNCTIONS)}"
            )
            table[mode][degree] = (numeral, function)
    _FUNCTION_TABLE_CACHE = table
    return table


# ---------------------------------------------------------------------------
# Proto slots (construction intermediate)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class _Proto:
    start:            Fraction
    end:              Fraction
    local_key:        str
    root_degree:      int          # diatonic root in local_key
    force_dominant:   bool         # chord = true dominant triad of local_key
    secondary_target: str | None   # key whose dominant this slot is (V/x)
    numeral_override: str | None   # e.g. "V/V"
    is_dominant_prep: bool


def _bar_window(bar: int, bl: Fraction) -> tuple[Fraction, Fraction]:
    return ((bar - 1) * bl, bar * bl)


def _cadence_bar_protos(
    bar: int,
    cadence: CadenceSpec,
    bl: Fraction,
) -> list[_Proto]:
    """Slots for one bar owned by *cadence*."""
    start, end = _bar_window(bar=bar, bl=bl)
    key: str = cadence.local_key
    is_resolution: bool = bar == cadence.bar

    if cadence.cadence_type == "PHRYGIAN":
        # Minor iv6 -> V in one bar (#0071): subdominant (PD, bass on (b)6)
        # then the dominant. is_resolution is always true (one bar); the
        # cadence ends open on V. The iv|V split is the half-bar, matching
        # the phrygian_cadence template so the leading-tone-free dominant
        # spells cleanly.
        half_p: Fraction = start + bl / 2
        return [
            _Proto(start=start, end=half_p, local_key=key, root_degree=4,
                   force_dominant=False, secondary_target=None,
                   numeral_override=None, is_dominant_prep=False),
            _Proto(start=half_p, end=end, local_key=key, root_degree=5,
                   force_dominant=True, secondary_target=None,
                   numeral_override=None, is_dominant_prep=False),
        ]

    if cadence.cadence_type == "HC":
        if is_resolution:
            return [_Proto(
                start=start, end=end, local_key=key, root_degree=5,
                force_dominant=True, secondary_target=None,
                numeral_override=None, is_dominant_prep=False,
            )]
        half: Fraction = start + bl / 2
        return [
            _Proto(start=start, end=half, local_key=key, root_degree=1,
                   force_dominant=False, secondary_target=None,
                   numeral_override=None, is_dominant_prep=False),
            _Proto(start=half, end=end, local_key=key, root_degree=4,
                   force_dominant=False, secondary_target=None,
                   numeral_override=None, is_dominant_prep=False),
        ]

    # The 3-bar grand final (cadenza_grande, cadence_notes.md P3) has its own
    # harmonic rhythm, longer than the half-bar grid of the 2-bar cadences: the
    # bass shadows the soprano descent in parallel thirds, so bar 1 is the
    # pre-dominant build (IV -> ii), bar 2 the dominant (held), and bar 3 the
    # tonic, the dominant resolving AT the barline -- it does NOT hold into the
    # resolution bar (unlike the 2-bar shapes). The grande is diatonic-major only
    # (requires_major), so these coarse half-bar roots only supply spelling
    # context; no accidental rides on them. cadence.bars == 3 is the grande today
    # (the only 3-bar template); a future 3-bar shape would generalise this.
    if cadence.bars == 3:
        h3: Fraction = start + bl / 2
        offset: int = cadence.bar - bar
        if offset == 2:        # bar 1: pre-dominant build (IV | ii)
            return [
                _Proto(start=start, end=h3, local_key=key, root_degree=4,
                       force_dominant=False, secondary_target=None,
                       numeral_override=None, is_dominant_prep=False),
                _Proto(start=h3, end=end, local_key=key, root_degree=2,
                       force_dominant=False, secondary_target=None,
                       numeral_override=None, is_dominant_prep=False),
            ]
        if offset == 1:        # bar 2: the dominant, held
            return [
                _Proto(start=start, end=h3, local_key=key, root_degree=5,
                       force_dominant=True, secondary_target=None,
                       numeral_override=None, is_dominant_prep=False),
                _Proto(start=h3, end=end, local_key=key, root_degree=5,
                       force_dominant=True, secondary_target=None,
                       numeral_override=None, is_dominant_prep=False),
            ]
        # offset 0: bar 3, the tonic (the dominant resolved at the barline), full bar
        return [
            _Proto(start=start, end=h3, local_key=key, root_degree=1,
                   force_dominant=False, secondary_target=None,
                   numeral_override=None, is_dominant_prep=False),
            _Proto(start=h3, end=end, local_key=key, root_degree=1,
                   force_dominant=False, secondary_target=None,
                   numeral_override=None, is_dominant_prep=False),
        ]

    # Full cadences (PAC/IAC/DC): approach bar PD | D, resolution D | T/vi.
    # The 2-bar full-cadence templates hold the dominant across the
    # barline (cadenza_composta bass deg 5 spans rel 0.5-1.5), resolving
    # on beat 3 of the resolution bar. The resolution bar's first half is
    # therefore still the (true) dominant: this is where the cantizans
    # leading tone sounds, so it must carry the dominant-function warrant
    # or spell_lines leaves it natural and the checker rejects the raise
    # (#0045). The two D half-slots across the barline are contiguous, so
    # the dominant reads as one held chord.
    half = start + bl / 2
    if not is_resolution:
        return [
            _Proto(start=start, end=half, local_key=key, root_degree=4,
                   force_dominant=False, secondary_target=None,
                   numeral_override=None, is_dominant_prep=False),
            _Proto(start=half, end=end, local_key=key, root_degree=5,
                   force_dominant=True, secondary_target=None,
                   numeral_override=None, is_dominant_prep=False),
        ]
    resolution_root: int = 6 if cadence.cadence_type == "DC" else 1
    return [
        _Proto(start=start, end=half, local_key=key, root_degree=5,
               force_dominant=True, secondary_target=None,
               numeral_override=None, is_dominant_prep=False),
        _Proto(start=half, end=end, local_key=key, root_degree=resolution_root,
               force_dominant=False, secondary_target=None,
               numeral_override=None, is_dominant_prep=False),
    ]


# Tie-break preference for best-fit roots: tonic first, then the
# functional anchors (D, PD), then the substitutes.
_ROOT_PREFERENCE: tuple[int, ...] = (1, 5, 4, 6, 2, 3, 7)


def _entry_lead_degrees(
    pair: GeneratedSubjectPair,
    treatment: str,
) -> tuple[list[int], list[Fraction]]:
    """The degrees the entry's lead voice actually sounds (v1_3_plan
    item 5): inversion mirrors the subject the same way the renderer
    does; everything else states it."""
    degrees: list[int] = list(pair.subject_degrees)
    if treatment == "inversion":
        anchor: int = degrees[0]
        degrees = [((2 * anchor - d - 1) % 7) + 1 for d in degrees]
    return degrees, list(pair.subject_durations)


def _best_fit_root(degrees: list[int]) -> int | None:
    """Diatonic root whose triad covers most of *degrees*; ties break
    by _ROOT_PREFERENCE. None for an empty sample."""
    if not degrees:
        return None
    best: int | None = None
    best_count: int = -1
    for root in _ROOT_PREFERENCE:
        members: set[int] = {
            ((root - 1 + i) % 7) + 1 for i in (0, 2, 4)
        }
        count: int = sum(1 for d in degrees if d in members)
        if count > best_count:
            best = root
            best_count = count
    assert best is not None
    return best


def _entry_bar_proto(
    bar: int,
    entry: EntrySpec,
    key: str,
    bl: Fraction,
    pair: GeneratedSubjectPair,
) -> _Proto:
    """Best-fit chord of the lead line's strong-beat degrees in this
    bar (v1_3_plan item 5 -- replaces the tonic-half/dominant-half
    guess that declared dominants over content outlining nothing of
    the kind, #0014). Falls back to the old convention (tonic
    opening, dominant close) when the line has ended before the bar."""
    start, end = _bar_window(bar=bar, bl=bl)
    line_degrees, line_durations = _entry_lead_degrees(
        pair=pair, treatment=entry.treatment,
    )
    window_start: Fraction = (bar - entry.bar) * bl
    sounding: list[int] = []
    for strong in (window_start, window_start + bl / 2):
        t: Fraction = Fraction(0)
        for d, dur in zip(line_degrees, line_durations):
            if t <= strong < t + dur:
                sounding.append(d)
                break
            t += dur
    root: int | None = _best_fit_root(degrees=sounding)
    if root is None:
        i: int = bar - entry.bar
        root = 1 if i < entry.entry_bars - entry.entry_bars // 2 else 5
    return _Proto(
        start=start, end=end, local_key=key, root_degree=root,
        force_dominant=False, secondary_target=None,
        numeral_override=None, is_dominant_prep=False,
    )


def _episode_repetition_starts(
    episode: EpisodeSpec,
    metre: tuple[int, int],
) -> list[Fraction]:
    """Onset of each repetition relative to the episode start.

    Mirrors episode_planner._compute_total_planned: a repetition
    advances one statement span, augmented transforms two."""
    span: Fraction = _statement_span(skeleton=episode.skeleton, metre=metre)
    starts: list[Fraction] = []
    t: Fraction = Fraction(0)
    for r in range(episode.repetition_count):
        starts.append(t)
        if episode.transform_schedule[r].startswith("augment"):
            t += span * 2
        else:
            t += span
    return starts


def _episode_bar_proto(
    bar: int,
    episode: EpisodeSpec,
    key: str,
    bl: Fraction,
    metre: tuple[int, int],
) -> _Proto:
    """Root of the repetition sounding at the bar start; PD in the tail."""
    start, end = _bar_window(bar=bar, bl=bl)
    offset: Fraction = start - (episode.start_bar - 1) * bl
    starts: list[Fraction] = _episode_repetition_starts(
        episode=episode, metre=metre,
    )
    span: Fraction = _statement_span(skeleton=episode.skeleton, metre=metre)
    last_end: Fraction = starts[-1] + (
        span * 2 if episode.transform_schedule[-1].startswith("augment")
        else span
    )
    if offset >= last_end:
        # Free tail: directed motion toward the next section (PD zone).
        root: int = 4
    else:
        rep: int = 0
        for r, s in enumerate(starts):
            if s <= offset:
                rep = r
        root = wrap_degree(
            d=1 + episode.transposition_interval * rep + episode.pl_offset
        )
    return _Proto(
        start=start, end=end, local_key=key, root_degree=root,
        force_dominant=False, secondary_target=None,
        numeral_override=None, is_dominant_prep=False,
    )


def _figuration_bar_proto(
    bar: int,
    figuration: FigurationSpec,
    key: str,
    bl: Fraction,
) -> _Proto:
    """Chord for one bar of a figuration span (prelude_probe.md S4.4).

    The root is the bar's degree of the span's through-composed
    progression (the model-supplied descending circle of fifths,
    progression_planner) -- goal-directed functional harmony that moves
    every bar, NOT the old four-chord bar-loop nor the subject-fragment
    transposition sequence _episode_bar_proto replays (#0061). The
    dominant-prep override (below) still supplies the cadential V at span
    ends; the progression is tonic-resolved so the handoff does not
    retrogress (#0053)."""
    start, end = _bar_window(bar=bar, bl=bl)
    idx: int = bar - figuration.start_bar
    assert 0 <= idx < figuration.bars, (
        f"bar {bar} outside figuration span "
        f"[{figuration.start_bar}, {figuration.start_bar + figuration.bars})"
    )
    assert len(figuration.progression) == figuration.bars, (
        f"figuration span at bar {figuration.start_bar} has "
        f"{len(figuration.progression)} progression degrees for "
        f"{figuration.bars} bars (progression_planner must emit one per bar)"
    )
    root: int = figuration.progression[idx]
    return _Proto(
        start=start, end=end, local_key=key, root_degree=root,
        force_dominant=False, secondary_target=None,
        numeral_override=None, is_dominant_prep=False,
    )


def _apply_dominant_prep(
    protos: list[_Proto],
    cadences: list[CadenceSpec],
    owner: dict[int, tuple[str, object]],
    total_bars: int,
    bl: Fraction,
) -> list[_Proto]:
    """Override episode bars before full cadences with a V prolongation.

    Final close: V/V then V (2 bars). Intermediate full cadences: one
    bar of V. Bars owned by entries are never overridden (the subject
    statement takes precedence); a cadence with no episode bar before
    it gets no prep, and the skip is traced."""
    by_window: dict[tuple[Fraction, Fraction], int] = {
        (p.start, p.end): i for i, p in enumerate(protos)
    }
    out: list[_Proto] = list(protos)
    for c in sorted(cadences, key=lambda c: c.bar):
        if c.bars != 2:
            continue  # HC arrives on V already
        if c.template in CADENCE_TEMPLATES_SELF_PREPARED:
            # #0053: this cadence's own first bar opens on its pre-dominant
            # (composta, doppia), so a stamped dominant prep would feed
            # V -> IV (V/V -> IV for the final), the very retrogression
            # #0048 documents. The cadence supplies its own approach; leave
            # the lead-in episode bar(s) as planned. cadenza_trillata is not
            # self-prepared and still takes the prep below.
            get_tracer().trace_decision(
                f"L2h Harmony: {c.cadence_type} at bar {c.bar} is "
                f"self-prepared ({c.template}) -- dominant prep skipped "
                f"(would deflate V -> IV, #0053)"
            )
            continue
        is_final: bool = c.bar == total_bars
        prep_n: int = (
            DOMINANT_PREP_BARS_FINAL if is_final
            else DOMINANT_PREP_BARS_INTERMEDIATE
        )
        zone: list[int] = []
        b: int = c.bar - c.bars
        while len(zone) < prep_n and b >= 1 and owner[b][0] in ("episode", "figuration"):
            zone.append(b)
            b -= 1
        if not zone:
            get_tracer().trace_decision(
                f"L2h Harmony: no episode bar before {c.cadence_type} at "
                f"bar {c.bar} -- dominant prep skipped"
            )
            continue
        if is_final and len(zone) < prep_n:
            # #0049: the final prep wants two bars (V/V then V) but an
            # entry owns the earlier bar, so the zone collapses to one.
            # The V/V is the FIRST prep bar by construction, so a naive
            # "two-bar only" rule drops exactly the secondary dominant --
            # the piece's only chromatic colour. Keep the V/V on the
            # single bar (it resolves into the cadence's own V); trace the
            # truncation so the decision is visible (D003).
            get_tracer().trace_decision(
                f"L2h Harmony: final dominant prep at bar {c.bar} collapsed "
                f"to {len(zone)} bar ({prep_n} wanted, entry owns the "
                f"earlier prep zone) -- single prep bar carries V/V"
            )
        zone.reverse()
        for j, bar in enumerate(zone):
            window: tuple[Fraction, Fraction] = _bar_window(bar=bar, bl=bl)
            assert window in by_window, (
                f"dominant prep bar {bar} has no whole-bar proto "
                f"(episode bars are whole-bar slots)"
            )
            idx: int = by_window[window]
            # The final cadence's EARLIEST prep bar carries the V/V
            # (#0049); it resolves into the following V (the second prep
            # bar, or the cadence approach's dominant when the zone is one
            # bar). Intermediate cadences stay diatonic -- plain V only.
            is_vv: bool = is_final and j == 0
            if is_vv:
                out[idx] = replace(
                    protos[idx],
                    local_key=c.local_key,
                    root_degree=5,
                    force_dominant=False,
                    secondary_target=dominant(key=c.local_key),
                    numeral_override="V/V",
                    is_dominant_prep=True,
                )
            else:
                out[idx] = replace(
                    protos[idx],
                    local_key=c.local_key,
                    root_degree=5,
                    force_dominant=True,
                    secondary_target=None,
                    numeral_override=None,
                    is_dominant_prep=True,
                )
    return out


def _resolve(protos: list[_Proto]) -> list[HarmonicSlot]:
    """Proto slots -> HarmonicSlots with chord pcs, raised pcs, numerals.

    A diatonic degree-5 D slot is upgraded to the true dominant when it
    resolves down a fifth into a T slot (B2: the leading tone exists
    where the dominant functions)."""
    table: dict[str, dict[int, tuple[str, str]]] = _load_function_table()
    slots: list[HarmonicSlot] = []
    for i, p in enumerate(protos):
        mode: str = parse_key(key=p.local_key)[1]
        numeral, function = table[mode][p.root_degree]

        force: bool = p.force_dominant
        if (
            not force
            and p.secondary_target is None
            and function == "D"
            and p.root_degree == 5
            and i + 1 < len(protos)
        ):
            nxt: _Proto = protos[i + 1]
            nxt_mode: str = parse_key(key=nxt.local_key)[1]
            nxt_function: str = table[nxt_mode][nxt.root_degree][1]
            root_pc: int = natural_scale_pcs(key=p.local_key)[p.root_degree - 1]
            nxt_root_pc: int = natural_scale_pcs(
                key=nxt.local_key,
            )[nxt.root_degree - 1]
            if nxt_function == "T" and nxt_root_pc == (root_pc + 5) % 12:
                force = True

        if p.secondary_target is not None:
            chord: frozenset[int] = dominant_triad_pcs(key=p.secondary_target)
            assert p.numeral_override is not None, (
                "secondary dominant slot needs a numeral override"
            )
            numeral = p.numeral_override
            function = "D"
            root_pc: int = (parse_key(key=p.secondary_target)[0] + 7) % 12
        elif force:
            chord = dominant_triad_pcs(key=p.local_key)
            numeral = "V"
            function = "D"
            root_pc = (parse_key(key=p.local_key)[0] + 7) % 12
        else:
            chord = triad_pcs(key=p.local_key, root_degree=p.root_degree)
            if p.numeral_override is not None:
                numeral = p.numeral_override
            root_pc = natural_scale_pcs(key=p.local_key)[p.root_degree - 1]

        slots.append(HarmonicSlot(
            start=p.start,
            end=p.end,
            local_key=p.local_key,
            function=function,
            numeral=numeral,
            root_pc=root_pc,
            chord_pcs=chord,
            raised_natural_pcs=raised_from_chord(
                chord_pcs=chord, local_key=p.local_key,
            ),
            is_dominant_prep=p.is_dominant_prep,
        ))
    return slots


def _validate(
    slots: list[HarmonicSlot],
    total_bars: int,
    bl: Fraction,
) -> None:
    assert slots, "harmonic grid is empty"
    assert slots[0].start == Fraction(0), (
        f"grid starts at {slots[0].start}, not 0"
    )
    assert slots[-1].end == total_bars * bl, (
        f"grid ends at {slots[-1].end}, expected {total_bars * bl}"
    )
    for a, b in zip(slots, slots[1:]):
        assert a.end == b.start, (
            f"grid gap/overlap: slot ending {a.end} followed by slot "
            f"starting {b.start}"
        )
    for s in slots:
        assert s.start < s.end, f"empty slot at {s.start}"
        assert s.function in HARMONIC_FUNCTIONS, (
            f"slot at {s.start}: function {s.function!r}"
        )
        assert len(s.chord_pcs) >= 3, (
            f"slot at {s.start}: chord has {len(s.chord_pcs)} pcs"
        )


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def plan_harmonic_grid(
    key_journey: list[tuple[int, str]],
    cadences: list[CadenceSpec],
    entries: list[EntrySpec],
    episodes: list[EpisodeSpec],
    total_bars: int,
    metre: tuple[int, int],
    pair: GeneratedSubjectPair | None = None,
    figurations: list[FigurationSpec] | None = None,
) -> HarmonicGrid:
    """Build the per-bar/half-bar functional grid for the whole piece.

    Requires the coverage the formal-planner invariants guarantee:
    every bar owned by exactly one entry, episode, figuration or cadence.
    The imitative model fills entries/episodes (and passes `pair`); the
    figuration model fills `figurations` (and needs no pair -- no subject
    is consulted)."""
    bl: Fraction = bar_length(metre=metre)
    figurations = figurations or []

    owner: dict[int, tuple[str, object]] = {}
    for e in entries:
        for b in range(e.bar, e.bar + e.entry_bars):
            owner[b] = ("entry", e)
    for ep in episodes:
        for b in range(ep.start_bar, ep.start_bar + ep.bars):
            owner[b] = ("episode", ep)
    for fg in figurations:
        for b in range(fg.start_bar, fg.start_bar + fg.bars):
            owner[b] = ("figuration", fg)
    for c in cadences:
        for b in range(c.bar - c.bars + 1, c.bar + 1):
            owner[b] = ("cadence", c)
    for bar in range(1, total_bars + 1):
        assert bar in owner, (
            f"bar {bar} has no owner; run validate_plan_invariants first"
        )

    protos: list[_Proto] = []
    for bar in range(1, total_bars + 1):
        key: str = key_at_bar(key_journey=key_journey, bar=bar)
        kind, spec = owner[bar]
        if kind == "cadence":
            assert isinstance(spec, CadenceSpec)
            protos.extend(_cadence_bar_protos(bar=bar, cadence=spec, bl=bl))
        elif kind == "entry":
            assert isinstance(spec, EntrySpec)
            assert pair is not None, "entry harmony needs the subject pair"
            protos.append(_entry_bar_proto(
                bar=bar, entry=spec, key=key, bl=bl, pair=pair,
            ))
        elif kind == "figuration":
            assert isinstance(spec, FigurationSpec)
            protos.append(_figuration_bar_proto(
                bar=bar, figuration=spec, key=key, bl=bl,
            ))
        else:
            assert isinstance(spec, EpisodeSpec)
            protos.append(_episode_bar_proto(
                bar=bar, episode=spec, key=key, bl=bl, metre=metre,
            ))

    protos = _apply_dominant_prep(
        protos=protos, cadences=cadences, owner=owner,
        total_bars=total_bars, bl=bl,
    )

    slots: list[HarmonicSlot] = _resolve(protos=protos)
    _validate(slots=slots, total_bars=total_bars, bl=bl)
    _logger.debug("harmonic grid: %d slots over %d bars", len(slots), total_bars)
    return HarmonicGrid(slots=tuple(slots))
