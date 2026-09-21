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
# leave it: the nearest root octave to it is taken from the fitted arc register, which
# is why a soprano that closes low (a third-close on E4) grounds on the band's C3 and
# not on the C2 two octaves under it.
_FINAL_BASS_DROP: int = 24

# The interior close aims its bass a tenth+ (16 semitones) below the soprano's
# lowest note, well clear of the no-crossing cap; the final grounds far lower.
_INTERIOR_BASS_DROP: int = 16


def _root_seat(*, degree: int, local_key: str, register: tuple[int, int], target: int) -> int:
    """The MIDI pitch of the close's grounding ROOT: the octave of *degree* nearest
    *target*, inside *register*.

    ONE statement of the nearest-octave rule (A007) -- it is `assign_octaves`'s own
    first-note choice, asked for a single degree, rather than a second copy of the
    arithmetic here."""
    octave: int = entry_planner.assign_octaves(
        degrees=[degree], key=local_key, register=register, first_target=target,
    )[0]
    return entry_planner._degree_octave_midi(degree=degree, octave=octave, key=local_key)


def _bass_octave_seating(
    *,
    is_final: bool,
    bass_inst: object,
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
            degree=template.bass.degrees[-1], local_key=local_key,
            register=(bass_register[0], grounded_hi), target=sop_last - _FINAL_BASS_DROP,
        )
        return (root, grounded_hi), None, root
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
    bass_register, bass_target, bass_root = _bass_octave_seating(
        is_final=is_final, bass_inst=bass_inst, bass_register=bass_register,
        sop_min=sop_min, sop_max=sop_max, sop_last=sop_pitches[-1],
        template=template, local_key=local_key,
    )
    octaves[bass_voice] = entry_planner.assign_octaves(
        degrees=list(template.bass.degrees), key=local_key,
        register=bass_register, first_target=bass_target, last_target=bass_root,
    )
    return octaves
