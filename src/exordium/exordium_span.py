"""Exordium span renderer -- the imitative model's exposition.

Renders the resolved exordium recipe into Notes, R016-bounded to the
exposition window. Lifted out of the driver (it was driver-local only by
history) so the imitative composition_model strategy can import it without
a driver import cycle. The exposition is imitative-specific: the subject /
answer / counter-subject are stated through the recipe here, then the
development entries and episodes are rendered downstream.

render_exordium orchestrates four cohesive steps split into siblings for
M008: per-voice register bands (exordium_span_register), per-event octave
choice (exordium_span_octave), per-event note materialisation
(exordium_span_events) and the final joint-spell/tie assembly
(exordium_span_assembly). The split is a pure size refactor -- the
control flow, evaluation order and every moved expression are unchanged, so
the rendered music stays byte-identical.
"""

from dataclasses import replace
from fractions import Fraction

from checker.piece_checker_struck_second import unresolved_struck_second
from common.domain import (
    ExordiumEvent,
    GeneratedSubjectPair,
    HarmonicGrid,
    Note,
    ResolvedBrief,
    Scoring,
)
from exordium.exordium_octave import _exposition_octaves
from exordium.exordium_recipe import load_recipe, resolve_recipe
from exordium.exordium_safe_octave import NO_SEAT_FIX
from exordium.exordium_span_assembly import assemble_notes
from exordium.exordium_span_events import event_notes
from exordium.exordium_span_octave import choose_octave, dodge_octave
from exordium.exordium_span_register import band, shares_body

# How many octaves below the key-octave stack a lower voice's first entry may seat. Bach's
# lower-voice answer at the fifth, over the imitative P1 windows (canonical.db, #0464): a fourth
# under the subject's first note 9 of 15, a fifth under 4, an octave and a fourth under 2 -- the
# stack, and one octave below it; never further.
_STACK_DROPS: tuple[int, ...] = (0, 1)


def exordium_raw(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
    exposition_end: Fraction,
    scoring: Scoring,
) -> dict[int, list[tuple[Fraction, Fraction, int, int]]]:
    """What the exposition SOUNDS before the grid spells it: the per-voice raw (onset, duration,
    degree, midi) notes of the resolved recipe, each event seated at its chosen octave and carrying
    its material's own accidentals, R016-bounded to [0, exposition_end). The one statement of it --
    `render_exordium` spells these, and the harmonic planner reads them to give each chromatic its
    chord (#0462). Octave choice reads no harmony, so this needs no grid.

    The exposition's register is ONE decision (`seat_exposition`, #0464). When no register seats
    the whole exposition, this refuses naming each register's first unseated event (L021)."""
    recipe = load_recipe(name=brief.exordium)
    return seat_exposition(
        sounding=[
            rev for rev in resolve_recipe(recipe=recipe, pair=pair, brief=brief)
            if rev.material != "silent"
        ],
        key=pair.home_key,
        default_octave=brief.opening_octave,
        exposition_end=exposition_end,
        scoring=scoring,
    )


def seat_exposition(
    *,
    sounding: list[ExordiumEvent],
    key: str,
    default_octave: int,
    exposition_end: Fraction,
    scoring: Scoring,
) -> dict[int, list[tuple[Fraction, Fraction, int, int]]]:
    """The raw notes of the *sounding* exposition events, seated as ONE register decision (#0464):
    the first (opening octave, stack drop) at which EVERY event finds a seat.

    The first voice keeps its band's nearest octave as long as any answer seat works: the lower
    voices stack a key-octave under it, then one octave further down (`_STACK_DROPS`), before
    the first voice itself moves (`_exposition_octaves` order). A counter-subject that must clear
    the answer by more than the key-octave stack allows (it falls onto the answer's held top, or
    a high key leaves no room under the compass) is then seated over a lower answer, not in a
    tenor subject -- blind Bob, Em/1105 with the whole exposition lowered: "a tenor statement",
    then a tenth leap into the counter-subject. A piece whose first register already seats is
    unchanged."""
    shares: dict[int, bool] = shares_body(scoring=scoring)
    first: ExordiumEvent = sounding[0]
    first_floor, first_ceiling = band(scoring=scoring, shares=shares, voice=first.voice)
    refusals: list[str] = []
    for first_octave in _exposition_octaves(
        degrees=first.degrees, pitch_levels=first.pitch_levels, home_key=key,
        default_octave=default_octave, floor=first_floor, ceiling=first_ceiling,
        compass=scoring.voice_compass()[first.voice], alteration=first.alteration,
    ):
        for stack_drop in _STACK_DROPS:
            seated: dict[int, list[tuple[Fraction, Fraction, int, int]]] | str = _seat_at_octave(
                sounding=sounding, first_octave=first_octave, stack_drop=stack_drop, key=key,
                shares=shares, exposition_end=exposition_end, scoring=scoring,
            )
            if not isinstance(seated, str):
                return seated
            refusals.append(f"opening octave {first_octave}, stack drop {stack_drop}: {seated}")
    assert False, (
        f"seat_exposition: no register seats the exposition, key {key}. "
        f"{' | '.join(refusals)}. {NO_SEAT_FIX}"
    )


def _seat_at_octave(
    *,
    sounding: list[ExordiumEvent],
    first_octave: int,
    stack_drop: int,
    key: str,
    shares: dict[int, bool],
    exposition_end: Fraction,
    scoring: Scoring,
) -> dict[int, list[tuple[Fraction, Fraction, int, int]]] | str:
    """The exposition's raw notes with its first voice opened at *first_octave* and the lower voices
    stacked *stack_drop* octaves further down, every event seated in order; or the first unseated
    event's refusal."""
    raw_by_voice: dict[int, list[tuple[Fraction, Fraction, int, int]]] = {}
    voice_octaves: dict[int, int] = {}
    voice_events: dict[int, list] = {}
    for rev in sounding:
        voice_floor, voice_ceiling = band(
            scoring=scoring, shares=shares, voice=rev.voice,
        )
        is_own_body: bool = not shares[rev.voice]
        octave: int = choose_octave(
            rev=rev,
            key=key,
            first_octave=first_octave,
            stack_drop=stack_drop,
            voice_octaves=voice_octaves,
            floor=voice_floor,
            ceiling=voice_ceiling,
            is_own_body=is_own_body,
        )
        seat: int | str = dodge_octave(
            rev=rev,
            key=key,
            octave=octave,
            voice_events=voice_events,
            floor=voice_floor,
            ceiling=voice_ceiling,
            is_own_body=is_own_body,
            scoring=scoring,
        )
        if isinstance(seat, str):
            return f"voice {rev.voice} {rev.material}: {seat}"
        voice_octaves[rev.voice] = seat

        raw, events = event_notes(
            rev=rev,
            octave=seat,
            key=key,
            exposition_end=exposition_end,
        )
        raw_by_voice.setdefault(rev.voice, []).extend(raw)
        voice_events.setdefault(rev.voice, []).extend(events)
    notes = [Note(pitch=pitch, onset=onset, duration=duration, voice=voice, degree=degree)
             for voice, line in raw_by_voice.items() for onset, duration, degree, pitch in line]
    if unresolved_struck_second(notes=notes, open_at=(exposition_end,)):
        return "leaves an unresolved struck second inside the exposition"
    return raw_by_voice


def render_exordium(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
    exposition_end: Fraction,
    harmonic_grid: HarmonicGrid,
    scoring: Scoring,
    entry_starts: frozenset[Fraction],
) -> list[Note]:
    """Render the exordium recipe into Notes, R016-bounded to the
    exposition window [0, exposition_end) and, inside it, to each of the
    plan's exposition ENTRY spans: *entry_starts* are their onsets, and no
    note is tied across one (`assemble_notes`).

    Octave choice reuses the exordium machinery's deterministic
    pickers: an event that overlaps another voice is re-seated at the
    cheapest collision-avoiding octave that keeps it on its instrument and
    in its register order against the voices sharing its body -- the
    counter-subject over the answer, never on or under it (#0408). Degrees
    are preserved from the resolved recipe events so the .note carries
    them. Chromatic
    spelling runs over ALL voices together at the end (spell_lines,
    v1_3_plan item 4): the exposition's voices agree on one mode per
    slot -- the bar-4 false relation of the v1.2 Am pieces (#0014)
    cannot recur.

    Each voice's octave is seated inside the compass of the instrument
    actually scored to it (#0079, A006): the first voice opens at the
    exposition's one register decision (nearest its own band, #0464), the others anchor the keyboard's octave-per-voice stack into
    THEIR band, and the collision dodge prices floor/ceiling against THAT
    instrument. On the single-body keyboard the per-voice bands reproduce
    the historic placement (byte-identical); on a consort each recorder
    line is lifted to its own instrument's floor instead of stacking below
    it (D010 prevent at the point the octave is chosen, never a downstream
    transpose; D011 voice-agnostic -- the band is the only register input)."""
    raw_by_voice: dict[int, list[tuple[Fraction, Fraction, int, int]]] = exordium_raw(
        pair=pair, brief=brief, exposition_end=exposition_end, scoring=scoring,
    )
    key: str = pair.home_key
    notes: list[Note] = assemble_notes(
        raw_by_voice=raw_by_voice,
        harmonic_grid=harmonic_grid,
        metre=brief.metre,
        entry_starts=entry_starts,
    )
    # The exposition is spelled in the home key (subject in the tonic, tonal answer heard
    # as its dominant) -- stamp it so the speller reads the frame off the note, never
    # re-deriving it from the grid (finding 0179).
    return [replace(n, local_key=key) for n in notes]
