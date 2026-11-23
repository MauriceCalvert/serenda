"""Per-note octave seating for the two cadence-template voices (L025).

Extracted from cadence_planner.py to keep every function within the M008
statement cap. `_octaves_for` assigns the soprano first (the arc-driven
outlier that must be free to climb) then seats the bass through
`_bass_octave_seating`, which owns the FINAL-grounding vs interior-lift
decision. The FINAL grounds on its ROOT -- the close's last note is the
lowest it sounds (#0417) -- rather than on its first.
Spec: docs/Tier4_Specs/cadence_planner.md.
"""

from pathlib import Path

from cadence.cadence_renderer import CadenceTemplate, load_cadence_template
from common.constants import PIECE_MAX_SPACING_SEMITONES
from common.domain import DramaturgicArc, Instrument, Scoring
from counterpoint.stretto_tail import join_steps
from planner import arc_planner, entry_planner

# An INTERIOR cadence's soprano FORMULA keeps its own shape (`seat_formula`). WHERE it departs is
# the register plan's existing call -- the first note of the per-note walk (`_walk`), nearest the
# fitted arc band, or for a long descent anchored at the band's apex (`_DESCENT_TEMPLATES`) --
# because every stamp and episode that aims at the cadence aims at that departure. HOW it continues
# is the formula's own contour, never an octave per note. The walk carried on in-band first and
# nearest second, and broke the line wherever the band edge cut through it -- a step became a
# seventh. Measured over invention C, duetto G, sinfonia C and prelude C (seeds 1 and 1000-1019,
# master ba4d788e6): 9 of 13 interior comma_cantizans and 6 of 13 comma_puntata folded
# (`A4 F#5 G5` for 2-7-1), and invention C/1018 bar 24 sounded `A#4 A5 G5 E5 F5` for 4-3-2-7-1 --
# an unprepared dissonance left by a leap. An interior arrival is mid-flow and its upper voice
# RUNS INTO it, so a fold there is a broken line, never a flourish (#0490).
#
# Seating the whole line by the band instead (the least-spill octave) was built and refused: it
# moved the departure an octave in the cadences it fixed, the approaching episode re-aimed at the
# new pitch, and the approach windows into interior cadences went from 9 leaps of a ninth or more
# to 16 (worse in 6, better in none; blind Bob on invention C/1011 bar 15: 'both voices leap at
# once ... onto a struck minor 9th'). The cadence is planned before the entries and episodes, so it
# cannot read its approach; it keeps the departure they were planned against
# (register_authority.md item 4 owns a seat that reads its script).
#
# A FINAL keeps the walk whole: its upward fold into a high tonic is the approved flourish (P2,
# cadenza_piana) and its long descent the P3 anchor, and keeping its departure instead sinks a
# 4-2-7-1 below the raised final band (C/F4 D4 B3 C4 against the walk's F4 D4 B4 C5). Every final
# in the invention, duetto, sinfonia and prelude is a retrieved Bach final in any case.
#
# Every soprano formula in data/cadences/templates.yaml moves by step or third, so its contour is
# FIXED by its degrees: each move is the one representative in -3..+3
# (`counterpoint.stretto_tail.join_steps`), a contour decision and never an octave inferred from
# a pitch (L025). A fourth or fifth would be ambiguous -- which way the line leaps is a choice the
# data would have to state -- so a formula asking for one is refused at seat time.
_FORMULA_MAX_STEPS: int = 2

# Formulas whose DEPARTURE is anchored at the band's apex rather than its centre: a long stepwise
# descent to the tonic (P3; #0490 for the interior comma_corrente), which from the centre would sink
# below the band before it lands. cadenza_piana (4-3-2-1) is not here: it departs from the centre.
_DESCENT_TEMPLATES: frozenset[str] = frozenset({"cadenza_grande", "comma_corrente"})

# How far below the soprano's ARRIVAL note the FINAL cadence grounds its bass root
# (P1.3): two octaves, vs the interior tenth+ (16). The final thus resolves on a low,
# resonant root, clearly outweighing every interior joint -- without dropping to the
# very bottom of the compass (which can read hollow in a two-voice texture).
#
# It has always measured the ROOT, and until #0417 the code aimed it at the close's
# FIRST note -- which in every final template is the pre-dominant (degree 4 or 2),
# never the root. The root then landed wherever the greedy forward walk left it, above
# its own approach, so the bass PLUNGED into the close and climbed out of it: the
# opposite of grounding, and -22 semitones into the first note of sarabande Am/1000,
# against a corpus whose two-voice close steps into its own by a median -1 and whose
# deepest is -19 (`tools/probe_close_floor.py`, n=76). It now aims the LAST note, and
# the close's register is floored at the root it seats -- nothing in the close speaks
# below the note the piece ends on.
#
# It is an interval, so it is a PREFERENCE inside the planned band, never a licence to
# leave it -- and a BOUND below (2026-10-09): the root is the lowest octave at or above the
# drop, never one under it. Taken as the NEAREST octave instead, a soprano that closes low
# (a third-close on E4) aimed its root at 40 and found C2 nearer than C3: the close then
# grounds 19 semitones under its own approach (G3 -> C2), which the checker reads as a masked
# resolution -- the arc band kept C2 out only where the band was high enough (#0417), and the
# essercizio genre's lower band let it in (final_ninth, Dm/4 and Em/3: A3 -> D2, B3 -> E2).
# Where the band holds no root that high, its highest root is taken.
_FINAL_BASS_DROP: int = 24

# How far above the TOP of the bass's band a FINAL soprano is floored: one semitone more than the
# widest leap a final's bass takes into its root (5-1 by a fifth, 7), so no soprano note can lie
# nearer a bass note than that leap -- the masked_resolution predicate's own condition
# (checker/piece_checker_proximity). Each hand's final-bar band is placed from its OWN compass
# (arc_planner.register_target), blind to the other hand: on the harpsichord they sit two octaves
# apart, on the clavichord (compass C2-C6, hands overlapping C3-E4) about fifteen semitones, and
# prelude_arch C/1002's final_ninth soprano sank to A3 G3 onto its bass's F3 G3, masking the bass's
# G3 -> C3. Floored, it seats A4 G4 E4 -- the harpsichord's own close. A compass the floor leaves
# too small for the formula keeps the instrument's (`_final_soprano_range`).
_FINAL_SOPRANO_CLEARANCE: int = 8

# The interior close aims its bass a tenth+ (16 semitones) below the soprano's
# lowest note, well clear of the no-crossing cap; the final grounds far lower.
_INTERIOR_BASS_DROP: int = 16
# The MIDI octave numbers a degree can be seated in (C-1 = 0 .. G9 = 127).
_MIDI_OCTAVES: int = 11


def _formula_contour(*, degrees: tuple[int, ...] | list[int], name: str) -> list[int]:
    """The soprano formula's pitch levels from its first note: each move the one diatonic
    representative in -3..+3 (`join_steps`), refused beyond a third (module note above)."""
    levels: list[int] = [0]
    for a, b in zip(degrees, degrees[1:]):
        step: int = join_steps(from_degree=a, to_degree=b)
        assert abs(step) <= _FORMULA_MAX_STEPS, (
            f"cadence template {name!r} moves its soprano {a} -> {b}, a leap of {abs(step) + 1} "
            f"degrees: a formula is seated as one line whose direction its degrees fix, and a "
            f"fourth or fifth does not say which way it goes. Add an explicit contour to the "
            f"template (and the loader) before a leaping soprano formula is used")
        levels.append(levels[-1] + step)
    return levels


def seat_formula(
    *, degrees: tuple[int, ...] | list[int], name: str, key: str, departure_octave: int,
) -> list[int]:
    """Per-note octaves for a cadence soprano FORMULA: its first note in *departure_octave*,
    every other note where the formula's own contour puts it (module note above). The seat is
    `entry_planner.pl_anchored_octaves` -- the one statement of the contour-to-octave arithmetic --
    pinned to the departure pitch itself, so the anchor is the caller's octave, not a guess."""
    departure: int = entry_planner._degree_octave_midi(
        degree=degrees[0], octave=departure_octave, key=key)
    octaves: list[int] = entry_planner.pl_anchored_octaves(
        degrees=list(degrees), pitch_levels=_formula_contour(degrees=degrees, name=name),
        key=key, register=(departure, departure), first_target=departure,  # lawcheck: L029 a degenerate band AT the caller's departure pitch, pinning the anchor -- no register is chosen here
    )
    assert octaves[0] == departure_octave, (
        f"cadence template {name!r}: the formula was seated from octave {octaves[0]}, not its "
        f"departure {departure_octave}")
    return octaves


def _walk(
    *, template_name: str, degrees: list[int], key: str, register: tuple[int, int],
    instrument_low: int,
) -> list[int]:
    """The register plan's per-note seat (`assign_octaves` on the fitted arc band; a long descent
    anchored at the band's apex with every lower octave open beneath it, #0490 / P3): a FINAL's
    whole soprano, and an interior formula's DEPARTURE (its first octave)."""
    if template_name in _DESCENT_TEMPLATES:
        return entry_planner.assign_octaves(
            degrees=degrees, key=key, register=(instrument_low, register[1]),
            first_target=register[1],
        )
    return entry_planner.assign_octaves(degrees=degrees, key=key, register=register)


def _root_seat(*, degrees: tuple[int, ...], local_key: str, register: tuple[int, int], target: int) -> int:
    """The MIDI pitch of the close's grounding ROOT inside *register*: the lowest octave of
    *degree* at or above *target* (the drop is a bound, module note above), else the
    highest the register holds. Its octaves are `entry_planner`'s, never re-derived here."""
    seats: list[int] = sorted(
        midi for octave in range(_MIDI_OCTAVES)
        if register[0] <= (midi := entry_planner._degree_octave_midi(
            degree=degrees[-1], octave=octave, key=local_key)) <= register[1]
        and entry_planner.register_fits(degrees=list(degrees), key=local_key, register=(midi, register[1])))
    assert seats, (
        f"no seat for the complete bass formula {degrees} in {local_key} lies inside the close's band "
        f"{register}: the arc gave the bass less than an octave, a register-plan fault")
    above: list[int] = [m for m in seats if m >= target]
    return above[0] if above else seats[-1]


def _bass_octave_seating(
    *,
    is_final: bool,
    bass_inst: Instrument,
    bass_voice: int,
    start_bar: int,
    bass_register: tuple[int, int],
    sop_min: int,
    sop_max: int,
    sop_last: int,
    template: CadenceTemplate,
    local_key: str,
) -> tuple[tuple[int, int], int | None, int | None]:
    """Return the (bass_register, first-note target, ROOT target) for the close's bass.

    The FINAL branch grounds the bass ON ITS ROOT (P1.3, #0417) while the interior
    branch couples it UP only when the arc register would breach the spacing ceiling
    below the soprano apex (#0038). No crossing (L004): the register caps below the
    soprano's lowest note. Exactly one of the two targets is ever set -- the final
    aims its last note, an interior its first.

    `sop_last` and `sop_min` are different soprano facts and both are needed: the drop
    measures the FINAL SONORITY, so it hangs off where the soprano ARRIVES, while the
    no-crossing cap must clear the soprano's LOWEST note wherever in the gesture it
    falls. Measured from `sop_min`, a descent clausula whose soprano dips to a 62 before
    leaping to its 72 grounded the bass an octave under its own tonic (C2 against C3) and
    put a checker error in 20 of 80 swept dances."""
    if is_final:
        # Ground the close on a low root (P1.3) INSIDE the register the plan gave this
        # voice: from the fitted arc band's own bottom up to the no-crossing cap. The
        # window used to open down to `bass_inst.sounding_low`, which is not a musical
        # bound at all -- against it the root was seated below everything the piece had
        # sounded, and the close's approach with it (#0417). No #0038 up-coupling here:
        # a grounded final under a resolving soprano is the goal, and the spacing
        # ceiling is only a warning.
        grounded_hi: int = min(bass_inst.sounding_high, sop_min - 1)
        assert bass_register[0] < grounded_hi, (
            f"the close's bass band {bass_register} starts at or above the no-crossing cap "
            f"{grounded_hi} (soprano low {sop_min}): the arc has seated the bass over the "
            f"soprano, which is a register-plan fault and not something the close may "
            f"paper over (L004)")
        # The ROOT two octaves below where the soprano ARRIVES, and then the close's own
        # floor: the piece's last bass note is the lowest the close sounds, so the bass
        # ARRIVES low instead of plunging to its bottom on the pre-dominant and climbing
        # back out (#0417).
        root: int = _root_seat(
            degrees=template.bass.degrees, local_key=local_key,
            register=(bass_register[0], grounded_hi), target=sop_last - _FINAL_BASS_DROP,
        )
        return (root, grounded_hi), None, root
    # The whole bass formula must fit below the seated soprano even when no spacing lift is needed.
    below_soprano = (bass_inst.sounding_low, min(bass_inst.sounding_high, sop_min - 1))
    bass_register = entry_planner.fit_register(
        degrees=list(template.bass.degrees), key=local_key,
        register=(min(bass_register[0], below_soprano[1]), min(bass_register[1], below_soprano[1])),
        instrument_range=below_soprano, voice=bass_voice, bar=start_bar,
    )
    # Couple the bass UP only when the arc register would let it descend
    # more than the spacing ceiling below the soprano apex (the #0038
    # breach), then re-seat it floored at that ceiling and capped below the
    # soprano's lowest note (no crossing, L004).
    needed_floor: int = sop_max - PIECE_MAX_SPACING_SEMITONES
    if bass_register[0] < needed_floor:
        lifted_lo: int = max(bass_inst.sounding_low, needed_floor)
        lifted_hi: int = min(bass_inst.sounding_high, sop_min - 1)
        if lifted_lo < lifted_hi and entry_planner.register_fits(
            degrees=list(template.bass.degrees), key=local_key,
            register=(lifted_lo, lifted_hi),
        ):
            bass_register = (lifted_lo, lifted_hi)
    bass_target: int | None = sop_min - _INTERIOR_BASS_DROP  # a tenth+ below the floor
    if bass_target < bass_register[0]:
        bass_target = None
    return bass_register, bass_target, None


def _bass_band(
    *, template: CadenceTemplate, local_key: str, start_bar: int, arc: DramaturgicArc,
    scoring: Scoring, total_bars: int, bass_voice: int,
) -> tuple[int, int]:
    """The arc band fitted to the close's bass line -- before any soprano is known, so the FINAL
    soprano can be seated clear of it (`_final_soprano_range`) and the bass seated inside it."""
    bass_inst = scoring.assignments[bass_voice]
    return entry_planner.fit_register(
        degrees=list(template.bass.degrees),
        key=local_key,
        register=arc_planner.register_target(
            arc=arc, voice=bass_voice, bar=start_bar, scoring=scoring,
            total_bars=total_bars,
        ),
        instrument_range=(bass_inst.sounding_low, bass_inst.sounding_high),
        voice=bass_voice,
        bar=start_bar,
    )


def _final_soprano_range(
    *, sop_range: tuple[int, int], bass_band: tuple[int, int], degrees: list[int], key: str,
) -> tuple[int, int]:
    """The compass a FINAL soprano is fitted inside: the instrument's, floored
    `_FINAL_SOPRANO_CLEARANCE` above the top of the bass's band -- unless the floored compass
    cannot hold the formula, when the instrument's own is kept (the old seat, never a refusal)."""
    floor: int = max(sop_range[0], bass_band[1] + _FINAL_SOPRANO_CLEARANCE)
    floored: tuple[int, int] = (floor, sop_range[1])
    if floor < sop_range[1] and entry_planner.register_fits(degrees=degrees, key=key, register=floored):
        return floored
    return sop_range


def bass_octaves(
    *, template: CadenceTemplate, local_key: str, start_bar: int, arc: DramaturgicArc,
    scoring: Scoring, total_bars: int, bass_voice: int, sop_pitches: list[int], is_final: bool,
) -> list[int]:
    """The close's bass octaves UNDER a seated soprano: the arc band fitted to the bass, the final
    grounding or the interior #0038 lift (`_bass_octave_seating`), then the per-note seat -- whose
    free 5-1 leap direction is the register choice #0417 grounds a final with."""
    sop_min: int = min(sop_pitches)
    sop_max: int = max(sop_pitches)
    bass_inst = scoring.assignments[bass_voice]
    bass_register: tuple[int, int] = _bass_band(
        template=template, local_key=local_key, start_bar=start_bar, arc=arc, scoring=scoring,
        total_bars=total_bars, bass_voice=bass_voice)
    bass_register, bass_target, bass_root = _bass_octave_seating(
        is_final=is_final, bass_inst=bass_inst, bass_voice=bass_voice, start_bar=start_bar, bass_register=bass_register,
        sop_min=sop_min, sop_max=sop_max, sop_last=sop_pitches[-1],
        template=template, local_key=local_key,
    )
    return entry_planner.assign_octaves(
        degrees=list(template.bass.degrees), key=local_key,
        register=bass_register, first_target=bass_target, last_target=bass_root,
    )


def _octaves_for(
    template_name: str,
    local_key: str,
    start_bar: int,
    arc: DramaturgicArc,
    scoring: Scoring,
    total_bars: int,
    metre: tuple[int, int],
    templates_path: Path,
    is_final: bool,
) -> dict[int, list[int]]:
    """Explicit per-note octaves for both template voices (L025).

    The FINAL close grounds its bass on a low ROOT (P1.3): instead of the #0038
    upward coupling, the root is seated two octaves below the soprano's close
    inside the widest legal window, and the close's register is then floored at
    that root -- so the sustained final tonic resolves low AND is the lowest note
    the close sounds. The no-crossing cap (below the soprano's lowest note, L004)
    still holds; the spacing ceiling is a warning, and a low root under a
    resolving soprano is idiomatic. Deterministic (A005)."""
    template: CadenceTemplate = load_cadence_template(
        templates_path=templates_path,
        name=template_name,
        metre=metre,
    )
    # The close's two lines are the formation's FIRST part and its FOUNDATION (a cadence has no lead concept;
    # nvoice_parts.md S9.1 S51/S53, the parts core's K6), never a re-spelled sort (#0156).
    assert scoring.formation is not None, (
        "a template close sounds on the formation's first part and its foundation, but this scoring carries none; "
        "score the piece from its formation binding (driver_scoring.scoring_from_formation)")
    soprano_voice: int = scoring.formation.first_in_order()
    bass_voice: int = scoring.formation.foundation()
    octaves: dict[int, list[int]] = {}

    # #0038: bound the RUNNING soprano-bass span across the close, not
    # only the first note. The pre-#0038 coupling pinned the soprano a
    # tenth above the bass's FIRST pitch, but the cadential soprano
    # climbs to its apex while the bass descends onto a low dominant
    # pedal, so the gap breached PIECE_MAX_SPACING_SEMITONES mid-cadence.
    # Assign the soprano first (the arc-driven outlier that must be free
    # to climb), then floor the bass so it stays within the spacing
    # ceiling of the soprano's APEX -- lifting the dominant pedal an
    # octave when it would otherwise breach -- and keep it below the
    # soprano's lowest note (no crossing, L004). Register is a soft hint
    # (L003); the octaves stay explicit and deterministic (L025).
    sop_inst = scoring.assignments[soprano_voice]
    sop_range: tuple[int, int] = (sop_inst.sounding_low, sop_inst.sounding_high)
    if is_final:
        sop_range = _final_soprano_range(
            sop_range=sop_range,
            bass_band=_bass_band(
                template=template, local_key=local_key, start_bar=start_bar, arc=arc,
                scoring=scoring, total_bars=total_bars, bass_voice=bass_voice),
            degrees=list(template.soprano.degrees), key=local_key)
    sop_planned: tuple[int, int] = arc_planner.register_target(
        arc=arc, voice=soprano_voice, bar=start_bar, scoring=scoring, total_bars=total_bars,
    )
    # A floored final compass also floors the arc band, which fit_register returns UNTOUCHED
    # whenever the formula already fits it (the band is a target, the compass a bound).
    sop_planned = (max(sop_planned[0], sop_range[0]), max(sop_planned[1], sop_range[0]))
    sop_register: tuple[int, int] = entry_planner.fit_register(
        degrees=list(template.soprano.degrees),
        key=local_key,
        register=sop_planned,
        instrument_range=sop_range,
        voice=soprano_voice,
        bar=start_bar,
    )
    walk: list[int] = _walk(
        template_name=template_name, degrees=list(template.soprano.degrees), key=local_key,
        register=sop_register, instrument_low=sop_inst.sounding_low)
    octaves[soprano_voice] = walk if is_final else seat_formula(
        degrees=template.soprano.degrees, name=template_name, key=local_key,
        departure_octave=walk[0])
    sop_pitches: list[int] = [
        entry_planner._degree_octave_midi(degree=d, octave=o, key=local_key)
        for d, o in zip(template.soprano.degrees, octaves[soprano_voice])
    ]
    octaves[bass_voice] = bass_octaves(
        template=template, local_key=local_key, start_bar=start_bar, arc=arc, scoring=scoring,
        total_bars=total_bars, bass_voice=bass_voice, sop_pitches=sop_pitches, is_final=is_final)
    return octaves
