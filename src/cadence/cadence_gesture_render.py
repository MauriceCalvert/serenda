"""Render a retrieved Bach final (RetrievedFinal) into absolute-time Notes.

The stamped-clausula renderer (cadence_render_pipeline) is degree-driven: it
spells scale degrees onto a grid. A retrieved gesture is the opposite -- it
already IS Bach's pitches, so nothing is spelled or raised; it is transposed to
the piece's key by a pitch-class delta and octave-seated by its ROW (the close's
line-source row, prelude_voices.md S4.9; S1.0 C16, C22), read as the draw reads it.
The gesture carries one line per voice (`RetrievedFinal.lines`, top -> bottom),
mapped onto the scoring's seated voices top -> bottom. A SHARED row (the landing
frame, two lines) moves ALL its lines by one whole-octave shift, so Bach's own
spacing and internal (chromatic) intervals survive intact; that shift grounds the
TOP line in the top voice's compass (the soprano gesture in the soprano register),
with the bass floor as the safety, so the running upper voice hands off into the
final by a leap bounded by its own range rather than plummeting into the bass
(finding 0316). A PER-LINE row (the actuator voices, three or more) seats each line
in its own compass, inside the floored window where the row walks the body floor, and the FINAL SONORITY keeps the
FOUNDATION as its bass and its upper lines in order where they can be (`final_seat.seats_in_order`): an upper
line whose own seat would sound its last note under the foundation's, or over a line above it, takes another of its
own legal seats -- so two narrowly overlapping compasses can never stand the closing chord over a wrong bass (a 6/4;
lane d, fugue4 on harpsichord4_woven) nor end with an inner part over the top line (lane b, recorder_quartet Dm 2).

Deterministic (A005): the same spec + scoring yields the same notes.
"""

from fractions import Fraction

from cadence.final_seat import (floored_compasses, line_seat_shifts, nearest_seat, seats_in_order,
                                shared_seat_shifts)
from common.constants import CLOSE_ROW_LANDING_FRAME, CLOSE_SEAT_SHARED
from cadence.cadence_line_sources import LineSource, row_source
from common.domain import CadenceSpec, Note, RetrievedFinal, Scoring
from common.domain_part_homes import NO_HOMES, PartHomes
from cadence.close_homes import close_home_centres
from common.close_order import close_compasses, close_parts
from theory.harmony import MAJOR_SCALE_ST, MINOR_SCALE_ST, parse_key
from theory.metre import bar_length
from playability.playability_hand_reach import lines_unheld



def _degree(pitch: int, root_pc: int, scale: tuple[int, ...]) -> int:
    """The 1-based scale degree a pitch carries; a chromatic pitch takes the
    degree of the scale tone at or just below it (a raised 4 reads as degree 4).
    Used for the annotation surface only -- spelling reads the pitch + key."""
    rel: int = (pitch - root_pc) % 12
    at_or_below: list[int] = [i for i, st in enumerate(scale) if st <= rel]
    assert at_or_below, f"no scale degree at or below pc {rel}"
    return at_or_below[-1] + 1


def _octave_shift(
    retrieved: RetrievedFinal, delta_pc: int, bass_floor: int, top_floor: int,
    targets: tuple[int, ...] | None = None,
    top_ceiling: int | None = None, compasses: tuple[tuple[int, int], ...] | None = None,
) -> int:
    """The whole-gesture octave shift (a multiple of 12) that seats the retrieved final.

    With a register HANDOVER (register_authority.md S4.5, S5) -- `targets` the frame's gather target
    for each line's part, in close order (the corpus close register, bass ~6 st below home) -- the
    gesture is seated toward them: its internal spacing is fixed, so one whole-octave shift serves
    every voice, chosen to centre the RESOLVING sonority on the targets -- the MEAN, over the lines in
    line order, of each target less its line's last pitch (prelude_voices.md S4.9, S1.0 C17; at two
    lines HEAD's two-term average, term for term). This replaces the compass-floor seat with an
    idiomatic drop from the body (the ending "flows" into the close rather than plummeting to the
    register floor -- the owed-ears defect).

    Without a handover (`targets` None -- no gather stamped: S1/legacy/non-prelude; a gather that misses a
    present voice is refused by the caller since S1.0 C22) the former rule stands: seat the gesture's TOP line at or above the TOP voice's floor (the soprano gesture in
    the soprano compass), never below it (finding 0316 -- no plummet into the bass).

    Both modes then apply two RAISE-only safeties: the bass never below its own floor, and (0316)
    the soprano never below the top voice's floor -- spacing preserved, both voices born in
    compass. The safeties are no-ops for a real prelude, whose gather target sits above both.

    A third safety LOWERS, and it is the one the raise-only pair was missing: the gather centring
    aims the RESOLVING sonority at the target and never looks at the gesture's PEAK, so a final whose
    soprano climbs well above where it resolves can be seated over the top voice's ceiling with
    nothing to bring it back -- `prelude Bb/22` closed on G6 against an F6 ceiling, 9 semitones above
    the body's own peak. It drops by whole octaves only while that does not push the bass back under
    its floor; a gesture too wide for the compass to hold at all is left where it is for the checker
    to report (D015), never silently squeezed."""
    hi_low: int = min(m for _, _, m in retrieved.hi) + delta_pc
    lo_low: int = min(m for _, _, m in retrieved.lo) + delta_pc
    if targets is None:
        shift: int = -(-(top_floor - hi_low) // 12) * 12  # ceil((top_floor-hi_low)/12) * 12
    else:
        assert len(targets) == len(retrieved.lines), (
            f"{len(targets)} gather targets for a {len(retrieved.lines)}-line final: one target per line, top to "
            f"bottom, or none")
        # the resolving sonority -- each line's last pitch -- is what the gather target measures (final bar)
        ideal: float = sum(t - (line[-1][2] + delta_pc) for t, line in zip(targets, retrieved.lines)) / len(targets)
        shift = round(ideal / 12) * 12                    # a .5 tie rounds half to even, as HEAD's did
    while lo_low + shift < bass_floor:                # bass safety: never below its own floor
        shift += 12
    while hi_low + shift < top_floor:                 # 0316 safety: soprano not into the bass
        shift += 12
    hi_high: int = max(m for _o, _d, m in retrieved.hi) + delta_pc
    while (top_ceiling is not None and hi_high + shift > top_ceiling
           and lo_low + shift - 12 >= bass_floor):    # ceiling safety: soprano inside its compass
        shift -= 12
    if compasses is None:
        return shift
    # #0481: the three safeties above are SINGLE-ENDED -- each raises or lowers until its own bound
    # is met, and stops. Where they disagree (dropping the soprano under its ceiling would push the
    # bass under its floor) the loop simply exits with the gesture still out of compass, and the
    # piece carries `range` errors it cannot recover from. The legal seats are a SET, not a
    # direction, so the musically-chosen shift is clamped into it. When it is already legal this
    # returns it unchanged, which is why a final that seats cleanly today does not move.
    return nearest_seat(
        ideal=shift,
        shifts=shared_seat_shifts(
            lines=retrieved.lines, delta_pc=delta_pc, compasses=compasses))


def _seat_to_compass(pitches: list[int], lo: int, hi: int, seat: tuple[int, ...], home: int | None) -> int:
    """The octave shift (a multiple of 12) that places a voice's key-transposed line best within its
    own compass ``[lo, hi]``: centre the line in the band, then nudge by whole octaves into range
    while the far end still fits. This is what makes a retrieved close usable in ANY key and register
    -- each voice sits in its own instrument's band rather than inheriting the source movement's
    absolute register.

    ``seat`` is the line's legal whole-octave placements in the compass the CHECKER gates on (the
    voice's BODY, which for a keyboard unions both hands). The nudges above work on the narrower
    per-hand band and are single-ended, so they can exit with the line still outside the body's
    range; clamping into ``seat`` makes the result in-compass by construction (#0481). Already-legal
    shifts are returned unchanged, so a close that seats cleanly today does not move.

    ``home`` is the part's DRAWN home where its formation draws one (O.1c): the line centres THERE, not on its
    band's middle -- two parts on one instrument share one band (the organ's manuals, Bach's MIDI 36..84 each), so the
    band's middle would seat both close lines on middle C, the manuals huddled. None (a part whose home is not
    drawn: every shipped formation) is the band's middle, as before."""
    line_lo: int = min(pitches)
    line_hi: int = max(pitches)
    centre: float = (lo + hi) / 2 if home is None else home
    shift: int = round((centre - (line_lo + line_hi) / 2) / 12) * 12
    while line_lo + shift < lo and line_hi + shift + 12 <= hi:
        shift += 12
    while line_hi + shift > hi and line_lo + shift - 12 >= lo:
        shift -= 12
    assert seat, (
        f"no whole-octave shift places this retrieved line inside its voice's compass "
        f"[{lo}, {hi}] -- the N-voice draw filters every line for one (`seatable_in` by its row's per-line "
        f"seat, #0481), so reaching here with none means the draw and the render disagree about the "
        f"compass or the key delta; fix that, never seat the line out of range"
    )
    return nearest_seat(ideal=shift, shifts=seat)


def _line_transpose(
    *, line: tuple, voice: int, delta_pc: int, scoring: Scoring, seat_compass: tuple[int, int], home: int | None,
) -> int:
    """A PER-LINE row's transpose for one line: the key delta plus the octave that seats the line into its OWN
    instrument's compass (`_seat_to_compass`) within *seat_compass* -- the row's floored window where the row walks
    the body floor, the body compass otherwise."""
    inst = scoring.assignments[voice]
    return delta_pc + _seat_to_compass(
        pitches=[m + delta_pc for _o, _d, m in line], lo=inst.sounding_low, hi=inst.sounding_high,
        seat=line_seat_shifts(line=line, delta_pc=delta_pc, compass=seat_compass), home=home)


def _per_line_transposes(
    *, retrieved: RetrievedFinal, order: tuple[int, ...], windows: tuple[tuple[int, int], ...], delta_pc: int,
    scoring: Scoring, drawn: dict[int, int],
) -> tuple[int, ...]:
    """A PER-LINE row's transposes, top line first: each line's own seat (`_line_transpose`), every upper line's last
    note at or above the foundation's and the upper lines in order where they can be (`final_seat.seats_in_order`)."""
    return seats_in_order(
        lines=retrieved.lines, delta_pc=delta_pc, windows=windows,
        ideal=tuple(_line_transpose(line=line, voice=voice, delta_pc=delta_pc, scoring=scoring, seat_compass=window,
                                    home=drawn.get(voice))
                    for line, voice, window in zip(retrieved.lines, order, windows, strict=True)),
        unheld=lines_unheld(lines=retrieved.lines, order=order, scoring=scoring))



def _render_voice_line(
    *, line: tuple, voice: int, transpose: int, holds_last: bool,
    start_offset: Fraction, end_offset: Fraction, root_pc: int,
    scale: tuple[int, ...], local_key: str,
) -> list[Note]:
    """Render one retrieved voice line into its seated ``voice`` at *transpose*, by its row's flags (S1.0 C16, C22):
    a SHARED row's one whole-gesture shift (Bach's exact spacing), or a PER-LINE row's own seat
    (`_per_line_transposes`). The landing-frame WALK yields one pitch per attack, legato, so its last note is held to
    the barline (*holds_last*); the actuator voices keep Bach's own durations and rests (a voice that
    resolved early stays silent, clamped to the bar)."""
    out: list[Note] = []
    for i, (onset, dur, midi) in enumerate(line):
        pitch: int = midi + transpose
        onset_abs: Fraction = start_offset + onset
        last: bool = i == len(line) - 1
        duration: Fraction = (
            end_offset - onset_abs if (holds_last and last)
            else min(dur, end_offset - onset_abs))
        assert start_offset <= onset_abs < end_offset, (
            f"R016: retrieved-cadence onset {onset_abs} outside [{start_offset}, {end_offset})")
        out.append(Note(
            pitch=pitch, onset=onset_abs, duration=duration, voice=voice,
            degree=_degree(pitch, root_pc, scale), local_key=local_key))
    return out


def render_retrieved(
    *,
    spec: CadenceSpec,
    metre: tuple[int, int],
    scoring: Scoring,
    homes: PartHomes = NO_HOMES,
) -> list[Note]:
    """Transpose and seat spec.retrieved into Notes over the cadence's bars; a per-line row centres each line on its
    part's drawn home in *homes* where the part has one (`_seat_to_compass`)."""
    drawn: dict[int, int] = close_home_centres(scoring=scoring, homes=homes)
    retrieved: RetrievedFinal = spec.retrieved
    assert retrieved is not None, "render_retrieved needs a retrieved final"
    root_pc, mode = parse_key(key=spec.local_key)
    scale: tuple[int, ...] = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    delta_pc: int = (root_pc - retrieved.source_tonic_pc) % 12

    order: tuple[int, ...] = close_parts(scoring=scoring)
    bass_floor: int = scoring.assignments[order[-1]].sounding_low
    top_floor: int = scoring.assignments[order[0]].sounding_low
    gather: dict[int, int] | None = spec.gather_target
    # one gather target per line, in close order. The register plan's handover stamps a gather only where it
    # covers every seated voice (S1.0 C17), so a partial one is a planner fault, never a quiet fallback (C22).
    assert gather is None or all(v in gather for v in order), (
        f"the close's gather target {gather} misses seated voice(s) {[v for v in order if v not in gather]}: "
        f"the register plan's close handover stamps one only when it covers every present voice (S1.0 C17)")
    targets: tuple[int, ...] | None = tuple(gather[v] for v in order) if gather is not None else None
    top_ceiling: int = scoring.assignments[order[0]].sounding_high

    assert len(retrieved.lines) == len(order), (
        f"retrieved final has {len(retrieved.lines)} lines but the scoring seats "
        f"{len(order)} voices; the draw takes voice_count lines (cadence_retrieval)")
    # The final's ROW decides how it renders (S1.0 C16, C22), read as the draw reads it: its seat convention
    # (one shared shift, or each line in its own compass) and its floor walk, the row's flags; and whether the
    # last note fills the bar, its WALK's shape -- the landing frame (#0394) is one pitch per attack, legato,
    # its last note held to the barline (the bare-octave invention close), while the actuator voices carry
    # Bach's own durations and RESTS, stamped verbatim (clamped to the bar), so a voice that resolved early
    # stays silent rather than being sustained through the close.
    source: LineSource = row_source(row=retrieved.line_source)
    shared: bool = source.seat == CLOSE_SEAT_SHARED
    holds_last: bool = retrieved.line_source == CLOSE_ROW_LANDING_FRAME
    # The SHARED seat clamp belongs to a row whose seat is shared -- the landing frame alone, because only
    # the frame moves as one body; its floored window to a row with the floor walk (the row's own flags, as
    # the draw's `seatable_in` and `refloor_final` read them, S1.0 C16) -- a per-line row seats each voice
    # independently (`_line_transpose`, kept over its foundation and in order by `final_seat.seats_in_order`), inside the
    # same window, and never reads this shift. Computing a
    # shared placement anyway asked for one legal for every line AT
    # ONCE, which an N-voice gesture need not have and the draw never required of it; sinfonia C/1003
    # and C/1008 aborted on exactly that.
    #
    # The window starts as the CHECKER's compass (`voice_compass`, a keyboard's two hands unioned
    # into their one body) -- the bound a `range` fault is measured against (#0481) -- and is then
    # FLOORED at the register the body held, where the plan states it (#0417). The instrument floor
    # is not a musical bound at all, and against it the close was seated under everything the piece
    # had sounded. The per-hand `sounding_*` values above stay the MUSICAL seat.
    seat_window: tuple[tuple[int, int], ...] = floored_compasses(
        compasses=close_compasses(scoring=scoring),
        body_floor=spec.body_floor if source.floor_walk else None)
    assert not shared or shared_seat_shifts(
        lines=retrieved.lines, delta_pc=delta_pc, compasses=seat_window), (
        f"no whole-octave seat puts this retrieved final ({retrieved.bwv}) inside the register "
        f"the body held: floored window {seat_window} from a planned body floor of "
        f"{spec.body_floor}. The final is drawn BEFORE the register plan exists (#0346, the span "
        f"sizes the body), and the register plan's close handover re-walks a final the floor rules "
        f"out (planner.cadence_final_draw.refloor_final, #0417) -- reaching here means the plan was "
        f"never handed over, never a gesture to squeeze in under the body (L030)")
    shift: int = _octave_shift(
        retrieved=retrieved, delta_pc=delta_pc, bass_floor=bass_floor, top_floor=top_floor,
        targets=targets, top_ceiling=top_ceiling,
        compasses=seat_window if shared else None)

    bl: Fraction = bar_length(metre=metre)
    start_offset: Fraction = bl * (spec.bar - spec.bars)
    end_offset: Fraction = bl * spec.bar
    notes: list[Note] = []
    # lines run top -> bottom and the seated parts run in close order (common.close_order, S02/S48: the foundation
    # last), so line k sounds in part order[k] and seats in window k; the two-line case is (hi, upper), (lo, foundation).
    transposes: tuple[int, ...] = (
        tuple(delta_pc + shift for _line in retrieved.lines) if shared else _per_line_transposes(
            retrieved=retrieved, order=order, windows=seat_window, delta_pc=delta_pc, scoring=scoring, drawn=drawn))
    for line, voice, line_transpose in zip(retrieved.lines, order, transposes, strict=True):
        notes.extend(_render_voice_line(
            line=line, voice=voice, transpose=line_transpose, holds_last=holds_last,
            start_offset=start_offset, end_offset=end_offset, root_pc=root_pc, scale=scale,
            local_key=spec.local_key))
    notes.sort(key=lambda n: (n.onset, n.voice))
    return notes
