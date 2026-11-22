# Duration convention: whole-note units.

"""The compass the canon solver GATES in, and the centre it SEATS toward (design section 6,
Stage 3; finding #0354). Two decisions, and one function used to make both with one authored
octave -- which is what caged the keyboard canons.

- **The gate's range.** On a keyboard the compass is the INSTRUMENT's: both hands ride one body,
  a hand straying into the other's register is performance practice (S001), and
  `Scoring.voice_compass` unions the body for exactly that reason. This module builds the SAME
  Scoring the render scores through (`driver_resolve._resolve_scoring`: the consort's formation
  binding, or the default binding), so
  draw and render agree by construction rather than by a re-derivation that can drift (L017). A
  consort of single-line players (`FormationBinding.single_line_stems`) keeps its per-voice
  instrument compass, which is that same union's non-degenerate case.
- **The seat.** A register PLAN, and it is the preset's MAP that says how far apart the images
  sit. The upper image voice centres on the keyboard's tessitura anchor; every other image voice
  is TRANSPORTED from it by its own map -- `image_position` at the generator's identity register,
  which reads a direct map as its level and folds an inverted one's mirror about the axis into the
  same number, converted to real semitones. A canon at the third then seats its follower a third
  above its leader, in the right-hand register, crossing as the preset already declares with
  `crossing_exempt`.

What the authored octave cost, measured on twenty composed subjects (#0354): under the third
canon's bands seven could not be seated at all, the whole 16-bar walk had four semitones of free
room, and the pair sounded a TENTH where Bach's canon at the third on one manual sounds a third
(Goldberg 9 realises -5 semitones: the follower a third BELOW). It was a cage, not a collision --
the intersection of the two bands is 14 semitones against a subject occupying 10 to 15 of it, so
nearly every candidate failed the range gate and the solve visited its whole domain at every node.
The octave canon lives in the same cage with two more semitones of slack, which is why it composed
and the third did not. Bach's canons at the second, third and fourth on one manual keep the pair in
ONE register and let it cross.

**How much of `seat_centres` the corpus actually warrants** (measured 2026-09-14,
`tools/mine_canon_register.py` -> `data/mined/_corpus/canon_register.yaml`; the canonic pair
detected from the notes, the titles the independent check):

- For a DIRECT map the plan is corpus-correct, and precisely so. Bach's realised median gap IS the
  canonic interval, within 2 semitones over eleven canons from the unison to the twelfth -- which
  is exactly what `_keyboard_centres` computes (the map's own offset in `real_semitones`). Nothing
  here is a guess.
- For an INVERTED map it is an ARBITRARY NUMBER, and must not be read as more. An inverted canon's
  gap is `axis - 2 * median(leader)`: a PITCH sets the register, not an interval, and Bach's eight
  inverted canons scatter across 27 semitones with no target at all (the mine records
  `target: none`). So the `+7` this module hands `fifth_inverted` is a defensible CENTRING HINT --
  the seat must aim somewhere, and the nearest in-compass octave to it is as good as any -- but it
  is not a target the corpus supports, and `canon_select` deliberately does not select toward it.

Pure and deterministic.
"""

from driver_scoring import scoring_from_formation
from mix.consort_loader import load_consort_binding
from playability.playability_body_reach import voice_compasses

from common.formation_binding import load_default_binding

from canon.canon_image import real_semitones
from canon.canon_map import image_position
from common.domain import ResolvedBrief, Scoring
from common.domain_canon import CanonSpec
from common.domain_formation_binding import FormationBinding
from weave.weave_gate import Band

# The TESSITURA ANCHOR: the upper image voice's seat centre sits this far below the keyboard's
# comfortable top (`voice_planning_band`'s ceiling -- the right hand's `tessitura_high`). It is
# exactly where the former upper band's centre sat (half that band's 18-semitone span), so the
# octave canon -- the one canon the former octave-apart rule was written for -- seats unchanged.
_KEYBOARD_ANCHOR_DROP: int = 9
# Every voice of a keyboard rides ONE body, so each voice's planning band IS that body's union and
# any voice reads the same anchor; voice 0 is present in every layout.
_ANCHOR_VOICE: int = 0
# The generator position each image's offset is read at: the dux's IDENTITY register, the same
# reference `canon_map.crossing_class` measures a map against. At pos 0 a direct map's offset is
# its level and an inverted map's is its mirror about the axis, so one reading serves both.
_REFERENCE_POS: int = 0


def _binding(*, brief: ResolvedBrief) -> FormationBinding:
    """The binding the RENDER scores this canon through -- `driver_resolve._resolve_scoring`'s: the consort's, or the
    default binding (L017: the draw's compass and the render gate's cannot drift apart). A keyboard binding seats
    no single-line player (`FormationBinding.single_line_stems` None) and is scored by `_resolve_scoring`'s own
    builder, called rather than re-derived."""
    if brief.consort is None:
        return load_default_binding(voice_count=brief.voice_count)
    return load_consort_binding(brief.consort, voice_count=brief.voice_count, layout=brief.consort_layout)


def notional_compass(*, brief: ResolvedBrief) -> dict[int, Band]:
    """The per-voice HARD compass the draw and the render both gate in, derived from the brief so
    the two build it identically. A keyboard gates in the instrument's own compass (the render
    gate's body union); a consort of single-line players (`single_line_stems`) in each voice's own
    instrument's sounding compass. A subject wider than the instrument is still refused; a
    15-semitone one is not."""
    binding: FormationBinding = _binding(brief=brief)
    stems: tuple[str, ...] | None = binding.single_line_stems
    if stems is None:
        return scoring_from_formation(binding).voice_compass()
    return {v: band for v, band in enumerate(voice_compasses(stems))}


def _image_offsets(*, spec: CanonSpec) -> dict[int, int]:
    """Each image voice's diatonic offset from the generator's identity register: how far apart the
    preset's own maps put the images, before any seat."""
    offsets: dict[int, int] = {
        v.voice: image_position(m=v.map, pos=_REFERENCE_POS)
        for v in spec.voices if v.kind == "image"}
    assert offsets, (
        "the canon spec declares no image voice, so there is nothing to seat; a canon IS its image "
        "voices (canon_spec refuses a spec without one) -- fix the preset, not the seating"
    )
    return offsets


def _keyboard_centres(*, scoring: Scoring, offsets: dict[int, int]) -> dict[int, int]:
    """Seat by the MAP: the upper image voice on the tessitura anchor, every other transported from
    it by the real semitones of its offset difference (the mirror about the axis already folded in
    for an inverted map). A centre is a TARGET, not a bound -- `canon_image_seat.image_seat_octave` takes the in-compass
    octave nearest it -- so the reference-scale reading of a diatonic size is exact where it must be
    (the octave) and a semitone's approximation at a third."""
    anchor: int = scoring.voice_planning_band()[_ANCHOR_VOICE][1] - _KEYBOARD_ANCHOR_DROP
    top: int = max(offsets.values())
    return {voice: anchor + real_semitones(offset - top) for voice, offset in offsets.items()}


def seat_centres(*, brief: ResolvedBrief, spec: CanonSpec) -> dict[int, int]:
    """The MIDI each image voice's seat octave is drawn toward -- the register PLAN, identical at
    the draw and the render. A consort of single-line players (`single_line_stems`) centres each
    voice in its own instrument's band, exactly as before; a keyboard seats by the preset's maps off
    the tessitura anchor."""
    offsets: dict[int, int] = _image_offsets(spec=spec)
    binding: FormationBinding = _binding(brief=brief)
    stems: tuple[str, ...] | None = binding.single_line_stems
    if stems is None:
        return _keyboard_centres(scoring=scoring_from_formation(binding), offsets=offsets)
    compass: dict[int, Band] = notional_compass(brief=brief)
    missing = sorted(set(offsets) - set(compass))
    assert not missing, (
        f"the canon spec images voice(s) {missing}, which the consort "
        f"{list(stems)} does not score (it names {len(compass)} voices); a preset "
        f"and its genre's consort must agree on the voice count -- fix the genre, not the seating"
    )
    return {voice: (compass[voice][0] + compass[voice][1]) // 2 for voice in offsets}
