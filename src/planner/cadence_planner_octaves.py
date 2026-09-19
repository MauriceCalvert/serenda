"""Per-note octave seating for the two cadence-template voices (L025).

Extracted from cadence_planner.py to keep every function within the M008
statement cap. `_octaves_for` assigns the soprano first (the arc-driven
outlier that must be free to climb) then seats the bass through
`_bass_octave_seating`, which owns the FINAL-grounding vs interior-lift
decision. Behaviour is byte-identical to the pre-split single function.
Spec: docs/Tier4_Specs/cadence_planner.md.
"""

from pathlib import Path

from cadence.cadence_renderer import CadenceTemplate, load_cadence_template
from common.constants import PIECE_MAX_SPACING_SEMITONES
from common.domain import DramaturgicArc, Scoring
from common import voice_layout
from common.voice_layout import VoiceLayout
from planner import arc_planner, entry_planner

# Final templates whose soprano is a LONG stepwise descent to the tonic (P3): they
# must seat the whole line in one register and land on a low-mid tonic, NOT fold
# the tail up an octave when the arc's narrow raised final register cuts off the
# bottom of the descent (a folded 6-5-4 | 3-2-1 breaks the grand descent's whole
# identity). _octaves_for floors their soprano register at the instrument bottom
# and anchors the top note at the band apex so every step has its lower octave.
# cadenza_piana (a shorter 4-3-2-1) is intentionally NOT here: its seating is
# operator-approved (P2) and lands the tonic in the upper register by design -- a fold
# into a high tonic is a FLOURISH at the end of a piece.
# comma_corrente IS here (#0490). It is the same shape as piana, a 5-4-3-2-1 descent, but it
# is an INTERIOR arrival mid-flow and its whole point is that the upper voice RUNS INTO the
# cadence: a fold is not a flourish there, it is a seventh leap in the middle of a run and it
# breaks the one thing the gesture exists to do (invention C/1000 bar 20 seated D5-C5-B4-A5-G5
# before this; bar 27, which happened not to reach the floor, seated A5-G5-F5-E5-D5 and is what
# the template is for). So the set is no longer final-only.
_DESCENT_TEMPLATES: frozenset[str] = frozenset({"cadenza_grande", "comma_corrente"})

# How far below the soprano's closing register the FINAL cadence grounds its
# bass root (P1.3): two octaves, vs the interior tenth+ (16). The final thus
# resolves on a low, resonant root, clearly outweighing every interior joint --
# without dropping to the very bottom of the compass (which can read hollow in a
# two-voice texture). Clamped to the instrument floor.
_FINAL_BASS_DROP: int = 24

# The interior close aims its bass a tenth+ (16 semitones) below the soprano's
# lowest note, well clear of the no-crossing cap; the final grounds far lower.
_INTERIOR_BASS_DROP: int = 16


def _bass_octave_seating(
    *,
    is_final: bool,
    bass_inst: object,
    bass_register: tuple[int, int],
    sop_min: int,
    sop_max: int,
    template: CadenceTemplate,
    local_key: str,
) -> tuple[tuple[int, int], int | None]:
    """Return the (bass_register, bass_target) for the close's bass voice.

    Extracted verbatim from `_octaves_for`; the FINAL branch grounds the bass on
    a low root (P1.3) while the interior branch couples it UP only when the arc
    register would breach the spacing ceiling below the soprano apex (#0038). No
    crossing (L004): the register caps below the soprano's lowest note."""
    bass_target: int | None
    if is_final:
        # Ground the close on a low root (P1.3): widen the bass register down to
        # the instrument floor and aim the first bass note there, so the
        # sustained final tonic resolves low. No #0038 up-coupling here -- a
        # grounded final under a resolving soprano is the goal, and the spacing
        # ceiling is only a warning. Keep the no-crossing cap (below the
        # soprano's lowest note). Best effort: if the low window cannot hold the
        # line, fall back to the arc register floored at its own bottom.
        grounded_lo: int = bass_inst.sounding_low
        grounded_hi: int = min(bass_inst.sounding_high, sop_min - 1)
        if grounded_lo < grounded_hi and entry_planner.register_fits(
            degrees=list(template.bass.degrees), key=local_key,
            register=(grounded_lo, grounded_hi),
        ):
            bass_register = (grounded_lo, grounded_hi)
        # Aim two octaves below the soprano's close (not the bare compass
        # floor), clamped into the grounded register.
        bass_target = max(sop_min - _FINAL_BASS_DROP, bass_register[0])
    else:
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
        bass_target = sop_min - _INTERIOR_BASS_DROP  # a tenth+ below the floor
        if bass_target < bass_register[0]:
            bass_target = None
    return bass_register, bass_target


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

    The FINAL close grounds its bass on a low root (cadence_notes.md P1.3):
    instead of the #0038 upward coupling, the bass register is widened down to
    the instrument floor and the first bass note aimed there, so the sustained
    final tonic resolves low rather than in the arc's raised final-bar register.
    The no-crossing cap (below the soprano's lowest note, L004) still holds; the
    spacing ceiling is a warning, and a low root under a resolving soprano is
    idiomatic. Deterministic (A005)."""
    template: CadenceTemplate = load_cadence_template(
        templates_path=templates_path,
        name=template_name,
        metre=metre,
    )
    # The close's two lines are a REGISTER pair (a cadence has no lead concept), so
    # they come from the canonical layout rather than a re-spelled sort (#0156).
    layout: VoiceLayout = voice_layout.from_scoring(scoring=scoring)
    soprano_voice: int = layout.top
    bass_voice: int = layout.bass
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
    sop_register: tuple[int, int] = entry_planner.fit_register(
        degrees=list(template.soprano.degrees),
        key=local_key,
        register=arc_planner.register_target(
            arc=arc, voice=soprano_voice, bar=start_bar, scoring=scoring,
            total_bars=total_bars,
        ),
        instrument_range=(sop_inst.sounding_low, sop_inst.sounding_high),
        voice=soprano_voice,
        bar=start_bar,
    )
    if template_name in _DESCENT_TEMPLATES:
        # Floor the register at the instrument bottom and anchor the top note at
        # the fitted band's apex, so the long descent flows unbroken to a low-mid
        # tonic instead of folding up an octave (the apex cut-off, P3). Every
        # descending step then has its lower octave available.
        sop_register = (sop_inst.sounding_low, sop_register[1])
        octaves[soprano_voice] = entry_planner.assign_octaves(
            degrees=list(template.soprano.degrees), key=local_key,
            register=sop_register, first_target=sop_register[1],
        )
    else:
        octaves[soprano_voice] = entry_planner.assign_octaves(
            degrees=list(template.soprano.degrees), key=local_key,
            register=sop_register,
        )
    sop_pitches: list[int] = [
        entry_planner._degree_octave_midi(degree=d, octave=o, key=local_key)
        for d, o in zip(template.soprano.degrees, octaves[soprano_voice])
    ]
    sop_min: int = min(sop_pitches)
    sop_max: int = max(sop_pitches)

    bass_inst = scoring.assignments[bass_voice]
    bass_register: tuple[int, int] = entry_planner.fit_register(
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
    bass_register, bass_target = _bass_octave_seating(
        is_final=is_final, bass_inst=bass_inst, bass_register=bass_register,
        sop_min=sop_min, sop_max=sop_max, template=template, local_key=local_key,
    )
    octaves[bass_voice] = entry_planner.assign_octaves(
        degrees=list(template.bass.degrees), key=local_key,
        register=bass_register, first_target=bass_target,
    )
    return octaves
