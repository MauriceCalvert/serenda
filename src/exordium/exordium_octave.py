"""Octave / tessitura band math for the exordium writer.

Split out of ``exordium_writer`` (M008 size). Holds the shared-body register frame
(``shared_body_frame``), the pricing constants and the pure octave-choosing / collision
helpers; ``exordium_writer`` re-imports the public names so external callers resolve
unchanged. The collision-dodging octave search (``_find_safe_octave``) lives in its own
sibling and imports from here."""
from fractions import Fraction
from functools import lru_cache

from common.formation_binding import default_first_part
from common.note_event import NoteEvent as _Event
from driver_capability import part_instrument
from theory.harmony import degrees_to_midi_or_none


@lru_cache(maxsize=1)
def shared_body_frame() -> tuple[int, int]:
    """The register frame of every exordium voice that SHARES a body (docs/Tier3_Design/nvoice_parts.md S10.6
    item 120): the planning band (`Instrument.planning_low()`, `planning_high()`) of the DEFAULT binding's first
    part (`data/formations/_defaults.yaml`, `common.formation_binding.default_first_part`), built through the one
    Instrument builder the scoring uses (`driver_capability.part_instrument`). The frame is the exposition's
    historic keyboard frame, and it seats EVERY voice that shares a body, whatever that body is: every keyboard
    (pieces on the organ, piano and clavichord consorts compose on it) AND the one-player pairs, two parts on one
    body (the harp and violin_duo consorts, on the one_player_2 formation). Both are D018 debt, stated by name as
    the swap test's keyboard exemption is (item 3). A voice alone on its body keeps its own instrument's band
    (`exordium_span_register.band`)."""
    row, body = default_first_part()
    instrument = part_instrument(stem=row.instrument, actuators=row.actuators, body=body, planning_body="")
    frame: tuple[int, int] = (instrument.planning_low(), instrument.planning_high())
    return frame


# Minimum vertical separation between simultaneous voices (semitones).
MIN_VOICE_SEPARATION_ST: int = 3

# Ceiling-excess pricing in _find_safe_octave: superlinear, so a large
# breach (the #0008 class 1 escape, e.g. G6 = +7) costs more than the
# collision it dodges (1000), while a 1-2 semitone visit above the
# tessitura stays affordable. The floor is priced linearly (FLOOR_DEFICIT_*)
# because the keyboard frame floor is a SOFT register preference, not a hard
# bound -- the left hand legitimately lives below it. A consort voice, whose
# band IS its hard instrument compass, instead passes band_is_hard=True so an
# out-of-band octave is excluded outright (R014: range never relaxed), rather
# than merely priced (#0079).
CEILING_EXCESS_LINEAR: float = 50.0
CEILING_EXCESS_QUADRATIC: float = 150.0
FLOOR_DEFICIT_LINEAR: float = 50.0


def _ranked_octaves(
    degrees: list[int],
    pitch_levels: list[int],
    home_key: str,
    opening_degree: int,
    floor: int,
    ceiling: int,
    preferred: int,
    *,
    alteration: list[int] | None,
) -> list[int]:
    """Every opening octave in [1, 7] whose line sounds in valid MIDI, best first: least total
    out-of-band [*floor*, *ceiling*] excess, then nearest *preferred*, then the lower octave
    (deterministic, A005). The line is judged as it SOUNDS, its own *alteration* added (None: diatonic):
    the answer and its transported countersubject carry the answer key's accidentals (#0436), so a line
    whose natural top sits on the ceiling may sound a semitone over it. The in-band octaves of a line
    are contiguous, so the head is the
    nearest in-band octave whenever one exists. A probe octave whose line leaves valid MIDI (a
    low consort line at octave 1) is not a viable seat and is skipped, never crashing the strict
    converter (#0079)."""
    candidates: list[tuple[int, int, int]] = []  # (excess, |oct-preferred|, oct)
    for octave in range(1, 8):
        line: list[int] | None = degrees_to_midi_or_none(
            degrees=degrees, pitch_levels=pitch_levels, home_key=home_key,
            opening_degree=opening_degree, opening_octave=octave, alterations=alteration,
        )
        if line is None:
            continue
        excess: int = sum(max(0, floor - p) + max(0, p - ceiling) for p in line)
        candidates.append((excess, abs(octave - preferred), octave))
    assert candidates, (
        f"_ranked_octaves: no octave in [1, 7] seats the line in valid MIDI "
        f"for band [{floor}, {ceiling}], key {home_key}"
    )
    return [octave for _, _, octave in sorted(candidates)]


def _least_breach_octave(
    degrees: list[int],
    pitch_levels: list[int],
    home_key: str,
    opening_degree: int,
    floor: int,
    ceiling: int,
    preferred: int,
    *,
    alteration: list[int] | None,
) -> int:
    """The opening octave whose line has the least total out-of-band [*floor*, *ceiling*]
    excess, as it sounds: the head of `_ranked_octaves`."""
    return _ranked_octaves(
        degrees=degrees, pitch_levels=pitch_levels, home_key=home_key,
        opening_degree=opening_degree, floor=floor, ceiling=ceiling, preferred=preferred,
        alteration=alteration,
    )[0]


def _exposition_octaves(
    degrees: list[int],
    pitch_levels: list[int],
    home_key: str,
    default_octave: int,
    floor: int,
    ceiling: int,
    compass: tuple[int, int],
    *,
    alteration: list[int] | None,
) -> list[int]:
    """The octaves the exposition's first voice may open at, best first (#0464): the nearest
    octave to *default_octave* that seats the whole line in its band [*floor*, *ceiling*], then
    the rest by `_ranked_octaves`, kept to the octaves whose line sounds inside the voice's
    playable *compass* (L003). The band is the voice's register band -- the keyboard-wide
    tessitura, or a consort voice's own instrument (#0079, A006) -- and the only register input
    (D011). The exposition is seated as ONE decision -- the caller takes the
    first octave at which every later event also finds a seat -- so a high key whose
    in-band octave leaves no room above the answer seats the whole exposition lower, never
    the answer alone."""
    assert floor < ceiling, (
        f"_exposition_octaves: band floor {floor} must be below ceiling "
        f"{ceiling}; fix the instrument compass passed by the caller"
    )
    ranked: list[int] = _ranked_octaves(
        degrees=degrees, pitch_levels=pitch_levels, home_key=home_key,
        opening_degree=degrees[0], floor=floor, ceiling=ceiling, preferred=default_octave,
        alteration=alteration,
    )
    inside: list[int] = []
    for octave in ranked:
        line: list[int] | None = degrees_to_midi_or_none(
            degrees=degrees, pitch_levels=pitch_levels, home_key=home_key,
            opening_degree=degrees[0], opening_octave=octave, alterations=alteration,
        )
        assert line is not None, "_ranked_octaves keeps only lines in valid MIDI"
        if compass[0] <= min(line) and max(line) <= compass[1]:
            inside.append(octave)
    assert inside, (
        f"_exposition_octaves: no octave seats the opening line inside the compass "
        f"[{compass[0]}, {compass[1]}], key {home_key}, degrees {degrees}; the subject is wider "
        f"than the instrument -- fix the subject draw"
    )
    return inside


def _anchor_octave_in_band(
    degrees: list[int],
    pitch_levels: list[int],
    home_key: str,
    preferred_octave: int,
    floor: int,
    ceiling: int,
    *,
    alteration: list[int] | None,
) -> int:
    """The opening octave that seats a voice's line, as it sounds (its own *alteration*), inside its compass band
    [*floor*, *ceiling*], preferring *preferred_octave* (the keyboard's
    octave-per-voice stack) when it already fits.

    #0079 (D010 prevent, A006, D011): a consort voice rides its own
    instrument, so the exposition's blind octave stack
    ``first - (voice - first)`` drops lower voices below their floor. This
    seats each voice in ITS instrument's band at the moment the octave is
    chosen -- never a downstream transpose (D008). When the preferred octave
    fits the band it wins (so a keyboard whose stack already lands in
    compass is byte-identical); otherwise the octave whose line has the
    least total out-of-band excess wins, ties broken toward the preferred
    octave then the lower octave (deterministic, A005). The band is the
    only register input (D011: no voice-name branching)."""
    assert floor < ceiling, (
        f"_anchor_octave_in_band: band floor {floor} must be below ceiling "
        f"{ceiling}; fix the instrument compass passed by the caller"
    )

    return _least_breach_octave(
        degrees=degrees, pitch_levels=pitch_levels, home_key=home_key,
        opening_degree=degrees[0], floor=floor, ceiling=ceiling,
        preferred=preferred_octave, alteration=alteration,
    )


def _octaves_in_band(
    degrees: list[int],
    pitch_levels: list[int],
    home_key: str,
    floor: int,
    ceiling: int,
    *,
    alteration: list[int] | None,
) -> set[int]:
    """The opening octaves whose whole line, as it sounds (its own *alteration*), lies within
    [*floor*, *ceiling*].
    Used by the hard-band collision dodge (#0079): the set of octaves that
    keep a consort voice on its instrument."""
    in_band: set[int] = set()
    for octave in range(1, 8):
        line: list[int] | None = degrees_to_midi_or_none(
            degrees=degrees,
            pitch_levels=pitch_levels,
            home_key=home_key,
            opening_degree=degrees[0],
            opening_octave=octave,
            alterations=alteration,
        )
        if line is not None and all(floor <= p <= ceiling for p in line):
            in_band.add(octave)
    return in_band


def _build_onsets(durations: list[Fraction]) -> list[Fraction]:
    """Return cumulative onset positions from a list of durations."""
    onsets: list[Fraction] = []
    pos: Fraction = Fraction(0)
    for dur in durations:
        onsets.append(pos)
        pos += dur
    return onsets


def _has_collision_with_events(
    my_midi: list[int],
    my_onsets: list[Fraction],
    my_durations: list[Fraction],
    other_events: list[_Event],
) -> bool:
    """Return True if any note is closer than MIN_VOICE_SEPARATION_ST to another sounding note."""
    for i, m_on in enumerate(my_onsets):
        for ev in other_events:
            ev_end: Fraction = ev.onset + ev.duration
            if ev.onset <= m_on < ev_end:
                if abs(my_midi[i] - ev.pitch) < MIN_VOICE_SEPARATION_ST:
                    return True
    return False


def _breaks_register_order(
    my_midi: list[int],
    my_onsets: list[Fraction],
    my_durations: list[Fraction],
    events_above: list[_Event],
    events_below: list[_Event],
) -> bool:
    """True when this line leaves its seat in the register order of its body (L004, #0408): some
    note sounds AT OR BELOW an overlapping note of a voice seated below it (*events_below*), or AT
    OR ABOVE one of a voice seated above it (*events_above*).

    A crossing and a unison are the same failure here -- the unison is the crossing's boundary
    (#0325), the moment two hands fold into one line. Bach never does either where this is asked:
    across the four bars from the second voice's entry of all 21 two-voice movements (the 15
    inventions, the 4 duetti, BWV 855 and 961) his 1,035 verticals hold 0 crossings and 0 unisons,
    and at the answer's entry the counter-subject is on its own side in 54 of 54 expositions
    (inventions, duetti and WTC fugues; #0408's measurement). Only voices sharing the line's BODY
    belong in either list: between instruments, register inversion is idiomatic (L004)."""
    for i, m_on in enumerate(my_onsets):
        m_end: Fraction = m_on + my_durations[i]
        for ev in events_below:
            if ev.onset < m_end and m_on < ev.onset + ev.duration and my_midi[i] <= ev.pitch:
                return True
        for ev in events_above:
            if ev.onset < m_end and m_on < ev.onset + ev.duration and my_midi[i] >= ev.pitch:
                return True
    return False
