"""The fortspinnung composition_model -- a circle-of-fifths spun-cell Form.

Fortspinnung is a planner-scheduled Form (design v2,
docs/Tier3_Design/fortspinnung_circle_of_fifths.md), a sibling of ``prelude_arch``:
one invariant cell deployed through a Vordersatz head and a descending-fifths WHEEL
body, closed by the single shared terminal cadence. It replaces the retired
self-sizing fortspinnung "tower" (a piece generator) with a normal N-bar Form.

    HEAD -> WHEEL (key-aligned carrier-swap sections) -> [terminal cadence]

- **HEAD** -- the Vordersatz: states the invariant cell over a short tonic
  prolongation (I-IV-V-I), founding the home key and the figure the piece spins.
- **WHEEL** -- the fortspinnung body: the invariant figure over the diatonic
  descending-fifths wheel (I IV vii iii vi ii V), phase-aligned to DELIVER the dominant
  to the cadence -- the tonic is WITHHELD as the terminal body bar so the body never
  resolves home (no premature tonic / double cadence, design 4.1). The wheel is split
  into key-aligned SECTIONS following the modulating key journey, carrier-swapped
  hand-to-hand; one interior section is a sustained-pedal RELIEF when the pedal_leap
  idiom is on (fortspinnung_rework.md).
- **cadence** -- the one load-bearing terminal close (D017), owned by the shared
  cadence stamp; its dominant-prep resolves the wheel's V home.

Unlike ``prelude_arch`` (an inert, subject-free figuration Form drawing its cell from
the mined head pool), fortspinnung draws its cell from the imitative SUBJECT generator:
a piece's subject/cell MUST come from ``subject_source.generate`` (operator LAW
2026-07-13), reduced to the spun ``GestureCell`` by ``cell_from_subject_pair`` (the
kopfmotiv's pitch-level shape). So ``generate_pair`` yields a real pair and
``resolve_knobs`` is SUBJECT-SHAPED (a real subject length), not prelude_arch's inert
``subject_length_bars=1``.

Modulating binary key arch (fortspinnung_rework.md fix 1, reversing the former one-key
wheel of design decision 3): the journey travels tonic -> DOMINANT -> home (the corpus
moto-perpetuo binary); the WHEEL sections are key-aligned to it so each sounds in its own
local key while the invariant figure rides the modulating grid. Determinism (A005): the
cell is drawn once in the planner (``generate_pair``, deterministic on ``brief.seed``) and
carried on the spans; the sectioning is a pure function of the key journey; the executor
draws no RNG.
"""

from dataclasses import replace
from fractions import Fraction
from pathlib import Path

from common.constants import BASS_IDIOM_DEFAULT, BASS_IDIOM_PEDAL_LEAP
from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    FigurationSpec,
    FormalPlan,
    GeneratedSubjectPair,
    GestureCell,
    HarmonicGrid,
    Note,
    ResolvedBrief,
    Scoring,
)
from composition_model.base import CompositionModel, ModelKnobs, PlanSections
from composition_model.fortspinnung_subject_draw import draw_seatable_subject
from figuration.figuration_renderer import render_figuration
from figuration.melody_core.head_from_subject import (
    cell_from_subject_pair,
    kopfmotiv_seats,
    spin_model_from_subject_pair,
    spin_model_seats,
)
from planner.entry_planner_octaves import MAX_SEAM_SHIFT_OCTAVES, seam_octave_shift
from planner.harmonic_planner import plan_harmonic_grid
from planner.key_planner import key_at_bar
from planner.plan_invariants import validate_figuration_invariants
from rng import RngSource
from subject_source import DEFAULT_SUBJECT_SOURCE, SubjectSource
from theory.metre import bar_length
from tracer import NULL_TRACER, Tracer

# Phase bar budgets. A SHORT Vordersatz head frames a long spinning wheel body; the
# wheel takes the remainder up to the terminal cadence (which owns [body_end+1, total]).
_HEAD_BARS: int = 4
_MIN_WHEEL_BARS: int = 4          # the wheel must have room to travel AND to carrier-swap
# The HEAD states the Vordersatz as a tiled statement cell (spun_gesture, unchanged); the
# WHEEL spins the developmental fort zone as a THREADED circle-of-fifths rosalia over an
# active bass (spun_thread, design 4) -- the surface the poor per-bar-re-anchored
# spun_gesture could not produce (design 3).
_HEAD_FAMILY: str = "spun_gesture"
_THREAD_FAMILY: str = "spun_thread"
# The Vordersatz head cell (I-IV-V-I) and the descending-fifths wheel (I IV vii iii vi
# ii V), tiled to each phase's length. The head founds the key; the wheel is the body's
# developmental engine.
_HEAD_CELL: tuple[int, ...] = (1, 4, 5, 1)              # I-IV-V-I (design 3)
_WHEEL_STATIONS: tuple[int, ...] = (1, 4, 7, 3, 6, 2, 5)  # I IV vii iii vi ii V
_DOMINANT_DEGREE: int = 5         # the wheel DELIVERS the dominant to the cadence
# The WHEEL is split into carrier-swap SECTIONS (fortspinnung_rework.md fix 2): a section
# opens at every key-journey boundary (so its from_key matches the modulating grid) AND
# whenever it reaches _MAX_SWAP_BARS, so the running figure TRADES hands (the A1 echange-
# de-mains) instead of spinning one long "same idiom" block (operator audition 2026-07-19).
# A section shorter than _MIN_TRADE_SPAN_BARS holds the prior lead -- a trade needs room (D005).
_MAX_SWAP_BARS: int = 6
_MIN_TRADE_SPAN_BARS: int = 2

# A subject-SHAPED default: a real multi-note subject (contrast prelude_arch's inert
# subject_length_bars=1), so the generated kopfmotiv carries a spinnable cell. A genre
# YAML may override it; validated positive.
_DEFAULT_SUBJECT_LENGTH_BARS: int = 2
_DEFAULT_ARCHETYPE_BIAS: tuple[str, ...] = ("scalar", "triadic")
_INVERSION_DISTANCE: int = 7      # inert here (the cell is the subject's kopfmotiv only)


def _tiled(cell: tuple[int, ...], bars: int) -> tuple[int, ...]:
    return tuple(cell[i % len(cell)] for i in range(bars))


def _wheel_progression(bars: int) -> tuple[int, ...]:
    """The descending-fifths wheel over *bars*, phase-aligned so the LAST bar stands on
    the dominant (degree 5): the wheel delivers V to the cadence stamp and never presents
    the tonic as the terminal body bar (no premature resolution / double cadence, design
    4.1). Earlier bars walk the wheel's stations (an interior tonic is the wheel's own
    circle-of-fifths pass, not a cadence)."""
    assert bars >= 1, f"wheel needs >= 1 bar, got {bars}"
    n: int = len(_WHEEL_STATIONS)
    last: int = n - 1  # index of the dominant (degree 5) in _WHEEL_STATIONS
    return tuple(_WHEEL_STATIONS[(i - (bars - 1) + last) % n] for i in range(bars))


def _span(
    *, start_bar: int, bars: int, key: str, progression: tuple[int, ...],
    lead_role: str, family: str, bass_idiom: str = BASS_IDIOM_DEFAULT,
) -> FigurationSpec:
    """A HEAD (spun_gesture) or WHEEL (spun_thread) span. The subject-derived material
    (``spun_cell`` for the HEAD, ``spin_model`` for the WHEEL) is left None here -- the
    planner draws it in build_sections (A005) and fills it before rendering. ``bass_idiom``
    (the Rameau pedal_leap port) rides only the WHEEL spans; the HEAD keeps the default."""
    return FigurationSpec(
        start_bar=start_bar, bars=bars, from_key=key, lead_voice=0,
        progression=progression, figure_family=family, lead_role=lead_role,
        bass_idiom=bass_idiom,
    )


def _fill_material(
    fg: FigurationSpec, *, cell: GestureCell, spin_model: GestureCell,
) -> FigurationSpec:
    """Fill a phase span with its subject-derived material: the WHEEL (spun_thread) carries
    the fort ``spin_model``; the HEAD (spun_gesture) carries the kopfmotiv ``spun_cell``.
    Early-return dispatch (A001) -- _phase_spans emits only these two families."""
    if fg.figure_family == _THREAD_FAMILY:
        return replace(fg, spin_model=spin_model)
    return replace(fg, spun_cell=cell)


def _wheel_placements(
    *, wheel_start: int, body_end: int, key_journey: list[tuple[int, str]],
) -> list[tuple[int, int, str]]:
    """The WHEEL split into ``(start_bar, bars, key)`` sections over [wheel_start, body_end].
    A new section opens at every key-journey boundary -- so each section sounds in ONE local
    key (its ``from_key`` = ``key_at_bar`` matches the modulating grid, resolving the annotation
    seam, fortspinnung_rework.md fix 1) -- AND whenever a section reaches ``_MAX_SWAP_BARS``, so
    the figure trades hands within a long key region (the A1 echange-de-mains, fix 2). Mirrors
    figuration._figuration_spans' key-run split, generalised with the length cap. Deterministic
    (A005): a pure function of the key_journey and the bar budgets."""
    placements: list[tuple[int, int, str]] = []
    seg_start: int = wheel_start
    seg_key: str = key_at_bar(key_journey=key_journey, bar=wheel_start)
    for bar in range(wheel_start + 1, body_end + 1):
        key: str = key_at_bar(key_journey=key_journey, bar=bar)
        if key != seg_key or bar - seg_start >= _MAX_SWAP_BARS:
            placements.append((seg_start, bar - seg_start, seg_key))
            seg_start, seg_key = bar, key
    placements.append((seg_start, body_end + 1 - seg_start, seg_key))
    return placements


def _swap_roles(placements: list[tuple[int, int, str]]) -> list[str]:
    """The carrier-swap lead role per WHEEL section: open bright (soprano) and flip the hand
    at each section long enough to host a running passage (>= ``_MIN_TRADE_SPAN_BARS``); a
    too-short section holds the prior lead (a trade needs room, D005). The hand-to-hand trade
    is the A1 signature -- shared concept with figuration._assign_lead_roles."""
    roles: list[str] = []
    current: str = "soprano"
    for i, (_s, bars, _k) in enumerate(placements):
        if i > 0 and bars >= _MIN_TRADE_SPAN_BARS:
            current = "bass" if current == "soprano" else "soprano"
        roles.append(current)
    return roles


def _relief_index(placements: list[tuple[int, int, str]], roles: list[str]) -> int:
    """The WHEEL section that carries the pedal_leap RELIEF -- the calm 'eye of the storm'
    (a sustained pedal under the spinning figure), the corpus's contrast device
    (rameau_clavecin form_dossier S2). The INTERIOR, SOPRANO-led section nearest the piece's
    middle: soprano-led so pedal_leap renders a calm sustained pedal (a bass-led section would
    leap wide instead), and choosing an already-soprano section keeps the carrier-swap intact
    (forcing a bass section to soprano would strand a 3-section soprano run). Returns -1 (no
    relief) when the wheel is a single section, or has no interior soprano. Deterministic (A005)."""
    if len(placements) < 2:
        return -1
    lo: int = placements[0][0]
    hi: int = placements[-1][0] + placements[-1][1]
    mid: int = lo + (hi - lo) // 2
    # interior = every section but the terminal-V close; soprano-led so the relief is a pedal.
    cands: list[int] = [
        i for i in range(len(placements) - 1) if roles[i] == "soprano"
    ]
    if not cands:
        return -1
    return min(cands, key=lambda i: abs(placements[i][0] - mid))


def _wheel_sections(
    *, wheel_start: int, body_end: int, key_journey: list[tuple[int, str]], bass_idiom: str,
) -> list[FigurationSpec]:
    """The WHEEL as key-aligned, carrier-swapped spun_thread sections. The full descending-
    fifths progression is computed ONCE over the whole wheel (phase-aligned so its last degree
    is the dominant at body_end) and SLICED per section, so the terminal body bar still stands
    on V (no premature tonic / double cadence). Most sections ride the DEFAULT active bass (the
    interesting follower, fix 3); when ``bass_idiom`` is pedal_leap ONE interior section carries
    it as a soprano-led sustained-pedal relief (the demotion, fix 3)."""
    wheel: tuple[int, ...] = _wheel_progression(body_end - wheel_start + 1)
    placements: list[tuple[int, int, str]] = _wheel_placements(
        wheel_start=wheel_start, body_end=body_end, key_journey=key_journey)
    roles: list[str] = _swap_roles(placements)
    relief: int = (
        _relief_index(placements, roles) if bass_idiom == BASS_IDIOM_PEDAL_LEAP else -1)
    spans: list[FigurationSpec] = []
    cursor: int = 0
    for i, (start, bars, key) in enumerate(placements):
        progression: tuple[int, ...] = wheel[cursor:cursor + bars]
        cursor += bars
        is_relief: bool = i == relief
        # The relief is a (soprano-led) sustained pedal -- the calm eye of the storm; every other
        # section keeps its carrier-swap role and the default active descending-fifths bass. The
        # relief section is already soprano (chosen by _relief_index), so the swap is unbroken.
        spans.append(_span(
            start_bar=start, bars=bars, key=key, progression=progression,
            lead_role=roles[i], family=_THREAD_FAMILY,
            bass_idiom=BASS_IDIOM_PEDAL_LEAP if is_relief else BASS_IDIOM_DEFAULT))
    return spans


def _phase_spans(
    *, home_key: str, body_end: int, key_journey: list[tuple[int, str]],
    bass_idiom: str = BASS_IDIOM_DEFAULT,
) -> list[FigurationSpec]:
    """The phase-bank over body bars [1, body_end]: the HEAD (Vordersatz, home key) then the
    WHEEL as key-aligned carrier-swap sections following the modulating ``key_journey``. The
    terminal cadence owns [body_end + 1, total]. The HEAD founds the home key (the journey
    opens home, so it never straddles the first key boundary -- asserted)."""
    wheel_start: int = _HEAD_BARS + 1
    wheel_total: int = body_end - _HEAD_BARS
    assert wheel_total >= _MIN_WHEEL_BARS, (
        f"fortspinnung: {body_end} body bars leave {wheel_total} for the wheel (need "
        f">= {_MIN_WHEEL_BARS}); ask for more total bars (the wheel needs room to spin "
        f"the descending fifths and to carrier-swap before the cadence)"
    )
    assert key_at_bar(key_journey=key_journey, bar=_HEAD_BARS) == home_key, (
        f"fortspinnung: the HEAD (bars 1-{_HEAD_BARS}) straddles the first key boundary -- "
        f"key_at_bar({_HEAD_BARS})={key_at_bar(key_journey=key_journey, bar=_HEAD_BARS)!r} "
        f"!= home {home_key!r}; the piece is too short for the journey's first region."
    )
    spans: list[FigurationSpec] = [_span(
        start_bar=1, bars=_HEAD_BARS, key=home_key,
        progression=_tiled(_HEAD_CELL, _HEAD_BARS), lead_role="soprano",
        family=_HEAD_FAMILY)]
    spans += _wheel_sections(
        wheel_start=wheel_start, body_end=body_end, key_journey=key_journey,
        bass_idiom=bass_idiom)
    # Contiguity + exact tiling of [1, body_end]: every section abuts the last from bar 1.
    bar: int = 1
    for sp in spans:
        assert sp.start_bar == bar, (
            f"fortspinnung: section at bar {sp.start_bar} is not contiguous (expected {bar})"
        )
        bar += sp.bars
    assert bar == body_end + 1, (
        f"fortspinnung: phases covered to bar {bar - 1}, expected {body_end}"
    )
    return spans


def _opening_verticals(notes: list[Note]) -> dict[int, int]:
    """The first (lowest-onset) pitch per voice -- a section's opening vertical, which the seam
    reseat brings within reach of the predecessor's close."""
    first: dict[int, tuple[Fraction, int]] = {}
    for n in notes:
        if n.voice not in first or n.onset < first[n.voice][0]:
            first[n.voice] = (n.onset, n.pitch)
    return {v: p for v, (_o, p) in first.items()}


def _closing_verticals(notes: list[Note]) -> dict[int, int]:
    """The last (highest-onset) pitch per voice -- a section's closing vertical, the predecessor
    a following section's seam must reach."""
    last: dict[int, tuple[Fraction, int]] = {}
    for n in notes:
        if n.voice not in last or n.onset > last[n.voice][0]:
            last[n.voice] = (n.onset, n.pitch)
    return {v: p for v, (_o, p) in last.items()}


def _reseat_section_seam(
    *, phase_notes: list[Note], prev_close: dict[int, int],
    voice_max_leap: dict[int, int | None], compass: dict[int, tuple[int, int]],
    tracer: Tracer, start_bar: int,
) -> list[Note]:
    """Octave-reseat a section so every voice's OPENING note reaches the realised predecessor
    (``prev_close``) within its physical leap ceiling. The carrier-swap trades the two hands'
    registers at a section seam, so an un-reseated swap can jump a hand past the ceiling (a
    physically unplayable leap, checker ``physical_leap``). Two stages, both octave-only so the
    harmony and every interval CLASS are preserved (L025 -- no new parallel/dissonance), the
    #0150 seam-reseat pattern (``seam_octave_shift``):

    1. WHOLE-section shift (preferred -- preserves the section's vertical spread): the smallest
       octave that reaches the predecessor on every seam voice and keeps every note in compass.
    2. PER-VOICE fallback when no single octave fits (opposing register needs, e.g. the upper
       walk must lift while the lower figure cannot leave the LH compass): shift each voice
       independently, but ONLY ever WIDENING the inter-voice gap -- the upper voice may lift, the
       lower may drop -- so a reseat can never cross the voices (L004).

    A no-op (byte-identical) at the piece open, when already reachable, or when neither stage
    can close the seam (a genuine conflict the checker still reports)."""
    if not prev_close or not phase_notes:
        return phase_notes
    opens: dict[int, int] = _opening_verticals(phase_notes)
    by_voice: dict[int, list[int]] = {}
    for n in sorted(phase_notes, key=lambda x: (x.onset, x.voice)):
        by_voice.setdefault(n.voice, []).append(n.pitch)
    seam: list[int] = [
        v for v in opens if v in prev_close and voice_max_leap.get(v) is not None
    ]
    if not seam or all(abs(opens[v] - prev_close[v]) <= voice_max_leap[v] for v in seam):
        return phase_notes   # no predecessor to reach, or already reachable

    # 1) Whole-section octave shift -- keeps the spread.
    for k in sorted(range(-MAX_SEAM_SHIFT_OCTAVES, MAX_SEAM_SHIFT_OCTAVES + 1), key=abs):
        if k != 0 and all(
            abs(opens[v] + 12 * k - prev_close[v]) <= voice_max_leap[v] for v in seam
        ) and all(
            compass[v][0] <= p + 12 * k <= compass[v][1]
            for v, ps in by_voice.items() for p in ps
        ):
            tracer.trace_decision(
                f"L2t fortspinnung section at bar {start_bar}: octave reseated {k:+d} so the "
                f"carrier-swap seam stays within the physical leap ceiling (D002, #0150 pattern)"
            )
            return [replace(n, pitch=n.pitch + 12 * k) for n in phase_notes]

    # 2) Per-voice fallback -- widen the gap only (upper lifts, lower drops), never cross.
    order: list[int] = sorted(by_voice)   # index 0 = upper (voice 0), last = lower
    shifts: dict[int, int] = {}
    for idx, v in enumerate(order):
        if v not in seam:
            continue
        k = seam_octave_shift(
            pitches=by_voice[v], prev_pitch=prev_close[v],
            max_leap=voice_max_leap[v], compass=compass[v],
        )
        widens: bool = (k > 0) if idx == 0 else (k < 0)   # upper up, lower down
        if k != 0 and widens:
            shifts[v] = k
    if not shifts:
        return phase_notes
    tracer.trace_decision(
        f"L2t fortspinnung section at bar {start_bar}: per-voice reseated {shifts} so the "
        f"carrier-swap seam stays within the physical leap ceiling (D002, #0150 pattern)"
    )
    return [replace(n, pitch=n.pitch + 12 * shifts.get(n.voice, 0)) for n in phase_notes]


class FortspinnungModel(CompositionModel):
    name = "fortspinnung"

    def resolve_knobs(self, *, merged: dict, voice_count: int) -> ModelKnobs:
        # SUBJECT-SHAPED knobs (design 5.1): a real subject length so generate() yields
        # a kopfmotiv with a spinnable cell -- NOT prelude_arch's inert length 1. The
        # imitative subject knobs beyond the length are inert here (only the subject's
        # kopfmotiv is used, never its answer/countersubject/stretto).
        length: object = merged.get("subject_length_bars", _DEFAULT_SUBJECT_LENGTH_BARS)
        assert isinstance(length, int) and not isinstance(length, bool) and length >= 1, (
            f"subject_length_bars must be a positive integer, got {length!r}"
        )
        bias: object = merged.get("archetype_bias", list(_DEFAULT_ARCHETYPE_BIAS))
        assert isinstance(bias, list) and bias, (
            f"archetype_bias must be a non-empty list, got {bias!r}"
        )
        return ModelKnobs(
            subject_length_bars=length,
            inversion_distances=[_INVERSION_DISTANCE] * (voice_count - 1),
            stretto="none", opening_degree=1, codetta="none",
            archetype_bias=list(bias),
        )

    def prepare_exordium(self, *, exordium_name: str, exordia_dir: Path) -> None:
        return None

    def journey_labels(
        self, *, merged: dict, mode_key: str, tonic: str, dominant_label: str,
        answer_interval: int, seed: int, scope: str,
    ) -> list[str]:
        # The timid binary KEY arch (fortspinnung_rework.md fix 1, reversing the former
        # one-key wheel of design decision 3): tonic -> DOMINANT -> home, the moto-perpetuo
        # binary the corpus travels (rameau_clavecin form_dossier S4, "modulate, don't
        # transform"). The base plan_spine anchors it per bar (allocate_key_bars, last
        # arrival late); brief.continuous_flow keeps ONE final cadence (no medial stamp).
        # The invariant spun figure rides the modulating grid (the grid keys each bar from
        # key_at_bar, and the spun_thread figure reads slot.local_key), so the surface is
        # unchanged while the key travels -- the anti-stall the one-key wheel lacked.
        return [tonic, dominant_label, tonic]

    def emit_warnings(self, *, merged: dict, stretto: str, archetype: str) -> None:
        return None

    def generate_pair(
        self, *, brief: ResolvedBrief, tracer: Tracer,
        subject_source: SubjectSource = DEFAULT_SUBJECT_SOURCE,
    ) -> GeneratedSubjectPair | None:
        # The piece's cell MUST come from the subject generator (operator LAW
        # 2026-07-13), deterministic on brief.seed. Only the subject's kopfmotiv is used
        # (via cell_from_subject_pair); the answer/countersubject are generated but unused.
        # The HEAD seats the kopfmotiv as a spun_gesture whose seat reserves the cell's
        # reach; a subject whose kopfmotiv over-reaches would abort the Form, so draw the
        # subject whose kopfmotiv SEATS -- deterministic re-draw on the ~10% that don't (#0164).
        return draw_seatable_subject(
            brief=brief, subject_source=subject_source, tracer=tracer,
            seats=lambda pair: kopfmotiv_seats(pair=pair) and spin_model_seats(pair=pair),
            what="fortspinnung: kopfmotiv + fort-zone spin model",
        )

    def build_sections(
        self, *, brief: ResolvedBrief, pair: GeneratedSubjectPair | None,
        scoring: Scoring, arc: DramaturgicArc, cadences: list[CadenceSpec],
        key_journey: list[tuple[int, str]], total_bars: int,
        content_rng: "RngSource", tracer: Tracer = NULL_TRACER,
    ) -> PlanSections:
        assert pair is not None, "the fortspinnung model needs a subject pair for its cell"
        final: CadenceSpec = cadences[-1]
        spans: list[FigurationSpec] = _phase_spans(
            home_key=brief.home_key, body_end=total_bars - final.bars,
            key_journey=key_journey, bass_idiom=brief.bass_idiom,
        )
        # Two subject-derived materials, drawn from the RIGHT zones (design 4.1): the HEAD's
        # statement cell is the KOPFMOTIV (cell_from_subject_pair); the WHEEL's spin model is
        # the FORTSPINNUNG zone (spin_model_from_subject_pair) -- spun-forth material, so the
        # wheel is no longer reduced to a near-fixed tiny incipit. Determinism (A005): both
        # drawn off the seed (generate_pair), reduced here, carried on the spans; the executor
        # draws no RNG.
        cell: GestureCell = cell_from_subject_pair(pair)
        spin_model: GestureCell = spin_model_from_subject_pair(pair)
        spans = [_fill_material(fg, cell=cell, spin_model=spin_model) for fg in spans]
        validate_figuration_invariants(
            figurations=spans, cadences=cadences, total_bars=total_bars,
        )
        harmonic_grid: HarmonicGrid = plan_harmonic_grid(
            key_journey=key_journey, cadences=cadences, entries=[], episodes=[],
            total_bars=total_bars, metre=brief.metre, figurations=spans, tracer=tracer,
        )
        return PlanSections(
            entries=[], episodes=[], figurations=spans, harmonic_grid=harmonic_grid,
        )

    def render_body(
        self, *, brief: ResolvedBrief, plan: FormalPlan,
        pair: GeneratedSubjectPair | None, scoring: Scoring,
        bar_length: Fraction, tracer: Tracer,
    ) -> list[Note]:
        # Each phase renders in its own figure family over the shared grid -- the phase
        # CONTRAST is the variety (sectional render pattern, A007). A carrier-swap seam trades
        # the two hands' registers, so each section is octave-reseated to reach its predecessor
        # within the physical leap ceiling (below).
        voice_max_leap: dict[int, int | None] = {
            v: cap.max_leap for v, cap in scoring.voice_capabilities().items()
        }
        compass: dict[int, tuple[int, int]] = scoring.voice_compass()
        notes: list[Note] = []
        prev_close: dict[int, int] = {}
        for fg in sorted(plan.figurations, key=lambda f: f.start_bar):
            family: str = fg.figure_family if fg.figure_family is not None else brief.figure_family
            phase_notes: list[Note] = render_figuration(
                spec=fg, scoring=scoring, bar_length=bar_length,
                metre=brief.metre, harmonic_grid=plan.harmonic_grid,
                figure_family=family, tracer=tracer,
            )
            phase_notes = _reseat_section_seam(
                phase_notes=phase_notes, prev_close=prev_close,
                voice_max_leap=voice_max_leap, compass=compass, tracer=tracer,
                start_bar=fg.start_bar,
            )
            notes.extend(phase_notes)
            for voice, pitch in _closing_verticals(phase_notes).items():
                prev_close[voice] = pitch
            tracer.trace_render_section(spec=fg, notes=phase_notes, plan=plan)
        return notes
