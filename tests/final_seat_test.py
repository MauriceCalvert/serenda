"""Falsifiable tests for where a retrieved Bach final may be SEATED (#0481).

A retrieved gesture moves by WHOLE OCTAVES only, so it can be narrower than the compass and still
have no legal placement -- every octave position overshoots one end or the other. `invention
G/1002` closed on G6 against an F6 ceiling and carried 12 `range` errors (E010, not fit for
audition) because the renderer's ceiling safety was blocked: dropping an octave would have pushed
the gesture's bass under the keyboard's bottom F.

The arithmetic is checked on the fixtures it must REJECT (a line too wide; a line that fits but
whose window falls between two octaves; two lines each fine alone but with no SHARED shift). The
guarantee is then checked end to end over the real vocabulary: whatever the draw returns, seated
by the real renderer, sounds inside the compass the CHECKER gates on.
"""

from fractions import Fraction

import pytest
import yaml

from cadence import cadence_retrieval as cr
from cadence.cadence_gesture_render import render_retrieved
from cadence.final_seat import (
    is_seatable, line_seat_shifts, nearest_seat, shared_seat_shifts,
)
from common.close_order import close_compasses
from common.domain import CadenceSpec
from composition_model import MODELS
from brief.brief_resolver import resolve
from driver_resolve import _resolve_scoring
from driver_scoring import AFFECTS_DIR, GENRES_DIR
from planner.part_home_draw import draw_part_homes
from theory.harmony import parse_key

_SIXTEENTH: Fraction = Fraction(1, 16)
_KEYS: tuple[str, ...] = ("C", "G", "D", "F", "Bb", "Am", "Dm", "Em", "Gm")
# One key per mode for the exhaustive walk, which is quadratic in the pool size.
_EXHAUSTIVE_KEYS: tuple[str, ...] = ("G", "Dm")
_WALK_STARTS: int = 50   # >= the largest finals pool, so every distinct start is walked


def _roster_scorings() -> dict[str, object]:
    """Every DISTINCT scoring the roster's genres are composed on, keyed by genre (M010: read
    from `data/genres/`, never a literal).

    This matters more than it looks. A keyboard default gives both hands the one BODY compass
    (29-89 on the harpsichord), which is so wide that almost any seat fits -- and a test written
    on it cannot see a narrow instrument's problem at all. The sinfonia's own consort seats
    (60, 91) / (53, 76) / (34, 69), and it was `sinfonia C` that aborted on the seat clamp."""
    out: dict[str, object] = {}
    for path in sorted(GENRES_DIR.glob("*.yaml")):
        if "_" in path.stem:
            continue                    # compound presets; their atoms are already here
        preset: dict = yaml.safe_load(path.read_text(encoding="utf-8"))
        pinned: object = preset.get("fixed_home_key")   # a preset may pin its key
        # A Form may require a home mode (the ground_variation passacaglia is minor): C, or its minor where required.
        model = MODELS.get(preset.get("form"))
        default: str = "Cm" if model is not None and model.required_home_mode == "minor" else "C"
        brief = resolve(genres_dir=GENRES_DIR, affects_dir=AFFECTS_DIR,
                        brief={"genre": path.stem, "home_key": pinned or default, "seed": 1})
        scoring = _resolve_scoring(brief=brief, humanise_profile=None)[0]
        if len(scoring.assignments) >= 2:
            out[path.stem] = scoring
    assert out, f"no multi-voice genre under {GENRES_DIR}"
    return out


def _distinct_scorings() -> list[tuple[str, object]]:
    """One representative genre per distinct (voice count, compasses) shape."""
    seen: dict[tuple, tuple[str, object]] = {}
    for genre, scoring in _roster_scorings().items():
        seen.setdefault(close_compasses(scoring=scoring), (genre, scoring))
    return sorted(seen.values(), key=lambda pair: pair[0])


def _line(*pitches: int) -> tuple:
    """A retrieved line: (onset, duration, midi) per note. Only the pitches matter here."""
    return tuple((Fraction(i, 4), Fraction(1, 4), p) for i, p in enumerate(pitches))


# --------------------------------------------------------------------------- #
# The arithmetic, on the fixtures it must reject
# --------------------------------------------------------------------------- #
def check_a_line_inside_its_compass_keeps_the_zero_shift() -> None:
    assert 0 in line_seat_shifts(line=_line(60, 64, 67), delta_pc=0, compass=(48, 72))


def check_a_line_wider_than_its_compass_has_no_seat() -> None:
    """FALSIFIABLE: a gesture that cannot fit at all is refused rather than placed somewhere."""
    assert line_seat_shifts(line=_line(40, 100), delta_pc=0, compass=(48, 72)) == ()


def check_a_line_narrower_than_its_compass_can_still_have_no_seat() -> None:
    """FALSIFIABLE, and the case the module exists for: the line spans 3 semitones inside a
    compass 8 wide, so it "fits" -- but the window of legal shifts is only 5 semitones long and
    falls between two multiples of 12, so NO whole-octave placement works."""
    compass: tuple[int, int] = (61, 69)
    line: tuple = _line(72, 75)
    assert (line[-1][2] - line[0][2]) < (compass[1] - compass[0]), "fixture is not narrower"
    assert line_seat_shifts(line=line, delta_pc=0, compass=compass) == ()


def check_the_key_delta_decides_whether_a_line_fits() -> None:
    """The same gesture is seatable in one key and not in another -- which is why the seat is
    filtered at the DRAW, where the piece's tonic is known, and not in the vocabulary."""
    line: tuple = _line(72, 75)
    fits: list[int] = [d for d in range(12)
                       if line_seat_shifts(line=line, delta_pc=d, compass=(61, 69))]
    assert fits and len(fits) < 12, fits


def check_two_lines_each_seatable_can_have_no_shared_seat() -> None:
    """FALSIFIABLE, and the invention G/1002 shape: each line alone has a legal placement, but the
    frame moves as ONE body and the two sets do not meet."""
    upper, lower = _line(79, 91), _line(38, 50)
    compasses = ((77, 93), (36, 52))
    assert line_seat_shifts(line=upper, delta_pc=0, compass=compasses[0])
    assert line_seat_shifts(line=lower, delta_pc=0, compass=compasses[1])
    assert shared_seat_shifts(lines=(upper, lower), delta_pc=0, compasses=compasses) == (0,)
    # ... now move one compass so that only a non-zero shift would serve it:
    apart = ((65, 81), (36, 52))
    assert shared_seat_shifts(lines=(upper, lower), delta_pc=0, compasses=apart) == ()
    assert not is_seatable(lines=(upper, lower), delta_pc=0, compasses=apart, shared=True)
    # independently seated (an N-voice draw), each line still has somewhere to go
    assert is_seatable(lines=(upper, lower), delta_pc=0, compasses=apart, shared=False)


def check_a_mismatched_compass_count_is_refused() -> None:
    """FALSIFIABLE: one compass per line, or the zip would silently judge a subset."""
    with pytest.raises(AssertionError, match="one compass per line"):
        shared_seat_shifts(lines=(_line(60), _line(48)), delta_pc=0, compasses=((48, 72),))


# --------------------------------------------------------------------------- #
# The clamp
# --------------------------------------------------------------------------- #
def check_a_legal_ideal_is_returned_unchanged() -> None:
    """The property that keeps this change from perturbing pieces that already close cleanly: the
    clamp only moves a shift that is out of compass."""
    assert nearest_seat(ideal=12, shifts=(-12, 0, 12, 24)) == 12


def check_an_illegal_ideal_is_pulled_to_the_nearest_legal_seat() -> None:
    assert nearest_seat(ideal=5, shifts=(-12, 0, 24)) == 0
    assert nearest_seat(ideal=20, shifts=(-12, 0, 24)) == 24


def check_a_tie_takes_the_lower_seat() -> None:
    """A close sits under its body rather than over it."""
    assert nearest_seat(ideal=6, shifts=(0, 12)) == 0


def check_clamping_with_no_legal_seat_is_refused() -> None:
    """FALSIFIABLE: the renderer never squeezes a gesture that has no seat -- the DRAW is what
    guarantees one exists, so reaching here with none is a bug, not a case to absorb (L030)."""
    with pytest.raises(AssertionError, match="REJECTED at the draw"):
        nearest_seat(ideal=0, shifts=())


# --------------------------------------------------------------------------- #
# End to end over the real vocabulary and the real renderer
# --------------------------------------------------------------------------- #
def _spec(*, final, key: str) -> CadenceSpec:
    return CadenceSpec(bar=final.bars, cadence_type="PAC", local_key=key, suspension=None,
                       bars=final.bars, octaves={}, retrieved=final)


@pytest.mark.parametrize("genre,scoring", _distinct_scorings(), ids=lambda v: v if isinstance(v, str) else "")
def check_every_drawn_final_sounds_inside_the_checker_s_compass(genre: str, scoring) -> None:
    """THE GUARANTEE (#0481), on every distinct instrument the roster actually composes on: the
    final the draw returns -- seated by the real renderer -- puts every note inside the compass the
    checker gates a `range` fault on. This is what `invention G/1002` failed: 12 errors, 15
    otherwise-clean pieces lost to the class."""
    compasses = close_compasses(scoring=scoring)
    gate = scoring.voice_compass()          # the compass the checker gates a `range` fault on, per part
    checked: int = 0
    for key in _KEYS:
        tonic_pc, mode = parse_key(key=key)
        for variant in range(0, 24, 5):
            final = cr.draw_retrieved_final(one_body=None, 
                mode=mode, metre=(4, 4), subdivision=_SIXTEENTH, variant=variant,
                voice_count=len(compasses), tonic_pc=tonic_pc, compasses=compasses, authentic_frame=False)
            for note in render_retrieved(
                    spec=_spec(final=final, key=key), metre=(4, 4), scoring=scoring,
                    homes=draw_part_homes(scoring=scoring, seed=0)):
                lo, hi = gate[note.voice]
                assert lo <= note.pitch <= hi, (
                    genre, key, variant, final.bwv, note.voice, note.pitch, (lo, hi))
                checked += 1
    assert checked > 0, "no note was judged; the sweep did not reach the renderer"


@pytest.mark.parametrize("genre,scoring", _distinct_scorings(), ids=lambda v: v if isinstance(v, str) else "")
def check_every_walk_start_renders(genre: str, scoring) -> None:
    """EXHAUSTIVE over the seeded walk, and the case a sampled sweep on a keyboard default cannot
    reach.

    An N-voice draw seats each voice INDEPENDENTLY, so it only asks that no single line is stuck;
    it never requires one shift legal for every line at once. The renderer asked for that shared
    placement anyway, on a path that then discards it, and `sinfonia C` seeds 1003 and 1008 aborted
    on the clamp's own refusal -- a piece the draw had already approved. On the sinfonia's real
    consort, 18 (key, final) pairs are admitted by the draw and would be refused by a shared clamp;
    on a keyboard default, none are, which is why this walks the roster's own scorings."""
    compasses = close_compasses(scoring=scoring)
    gate = scoring.voice_compass()          # the compass the checker gates a `range` fault on, per part
    seen: set[tuple[str, str]] = set()
    for key in _EXHAUSTIVE_KEYS:
        tonic_pc, mode = parse_key(key=key)
        # The walk starts at `variant % len(pool)` and rounds the pool once, so every distinct
        # start is reached inside the largest pool (50 today); `CADENCE_VARIANT_MAX` is a million
        # and every value above the pool size repeats a start already walked.
        for variant in range(_WALK_STARTS):
            final = cr.draw_retrieved_final(one_body=None, 
                mode=mode, metre=(4, 4), subdivision=_SIXTEENTH, variant=variant,
                voice_count=len(compasses), tonic_pc=tonic_pc, compasses=compasses, authentic_frame=False)
            if (key, final.bwv) in seen:
                continue
            seen.add((key, final.bwv))
            for note in render_retrieved(
                    spec=_spec(final=final, key=key), metre=(4, 4), scoring=scoring,
                    homes=draw_part_homes(scoring=scoring, seed=0)):
                lo, hi = gate[note.voice]
                assert lo <= note.pitch <= hi, (genre, key, variant, final.bwv, note.pitch, (lo, hi))
    assert len(seen) > 1, f"{genre}: only {len(seen)} distinct (key, final) pairs walked"


def check_the_draw_refuses_the_final_that_cannot_be_seated() -> None:
    """FALSIFIABLE against the live vocabulary: at least one fit final is UNSEATABLE on the
    keyboard in some key, and the draw never returns it. Without this the filter could be a no-op
    and the guarantee above would pass vacuously."""
    compasses = close_compasses(scoring=_roster_scorings()["invention"])
    unseatable: list[tuple[str, str]] = []
    for key in _KEYS:
        tonic_pc, mode = parse_key(key=key)
        for final in cr.outer_frame_finals(
                mode=mode, metre=(4, 4), subdivision=_SIXTEENTH, variant=0, authentic_frame=False,
                widened=False):
            if not cr.seatable_in(final=final, tonic_pc=tonic_pc, compasses=compasses):
                unseatable.append((key, final.bwv))
    assert unseatable, (
        "no fit two-voice final is unseatable on the keyboard in any tested key, so #0481's "
        "filter is exercised by nothing real -- re-point this test at a narrower compass")
    for key, bwv in unseatable:
        tonic_pc, mode = parse_key(key=key)
        for variant in range(0, 40, 3):
            drawn = cr.draw_retrieved_final(one_body=None, 
                mode=mode, metre=(4, 4), subdivision=_SIXTEENTH, variant=variant, voice_count=2,
                tonic_pc=tonic_pc, compasses=compasses, authentic_frame=False)
            assert drawn.bwv != bwv or cr.seatable_in(
                final=drawn, tonic_pc=tonic_pc, compasses=compasses), (key, bwv)
