"""Exordium demo event building: interpret the recipe into a voiced event list, each
voice seated in its register band. Split out of ``exordium_writer`` (M008 size), which
re-exports ``_build_exordium_events`` and ``_make_pair_for_genre``. Both served the
listening-demo CLI deleted with the kopfmotiv engine at 128812bf (its
``exordium_unusual_shapes_test`` went with it); nothing calls either now."""
import dataclasses
from fractions import Fraction

from common.domain import (
    ExordiumEvent,
    ExordiumRecipe,
    GeneratedSubjectPair,
    ResolvedBrief,
)
from common.note_event import NoteEvent as _Event
from exordium.exordium_recipe import load_recipe, resolve_recipe
from exordium.exordium_octave import _pick_voice_octave
from exordium.exordium_safe_octave import _find_safe_octave
from midi.subject_writer import _add_voice, VOICE_VELOCITIES


def _make_pair_for_genre(
    base_pair: GeneratedSubjectPair,
    answer_degrees: list[int],
    answer_durations: list[Fraction],
    answer_type: str,
) -> GeneratedSubjectPair:
    """Create a copy of base_pair with a different answer for genre-specific demos."""
    return dataclasses.replace(
        base_pair,
        answer_degrees=answer_degrees,
        answer_durations=answer_durations,
        answer_type=answer_type,
    )


def _choose_voice_octave(
    rev: ExordiumEvent,
    key: str,
    brief: ResolvedBrief,
    voice_octaves: dict[int, int],
    voice_events: dict[int, list[_Event]],
) -> int:
    """The opening octave for *rev*: an already-chosen octave for the voice, else
    the first voice's picked octave (``_pick_voice_octave``) or the blind
    exposition stack for later voices, then dodged down when it overlaps another
    voice (``_find_safe_octave``). Reads *voice_octaves* / *voice_events* but
    mutates neither -- the caller records the returned octave."""
    if rev.voice not in voice_octaves:
        if not voice_octaves:
            default_oct: int = brief.opening_octave
            oct: int = _pick_voice_octave(
                degrees=rev.degrees,
                pitch_levels=rev.pitch_levels,
                home_key=key,
                opening_degree=rev.degrees[0],
                default_octave=default_oct,
            )
        else:
            first_voice: int = min(voice_octaves.keys())
            oct = voice_octaves[first_voice] - (rev.voice - first_voice)
    else:
        oct = voice_octaves[rev.voice]
    other_events: list[_Event] = []
    for v, ev_list in voice_events.items():
        if v != rev.voice:
            other_events.extend(ev_list)
    rev_end: Fraction = rev.onset + sum(rev.durations, Fraction(0))
    overlapping: list[_Event] = [
        e for e in other_events
        if e.onset < rev_end and rev.onset < e.onset + e.duration
    ]
    if overlapping:
        oct = _find_safe_octave(
            degrees=rev.degrees,
            pitch_levels=rev.pitch_levels,
            durations=rev.durations,
            other_events=overlapping,
            home_key=key,
            default_octave=oct,
            start=rev.onset,
        )
    return oct


def _build_exordium_events(
    pair: GeneratedSubjectPair,
    brief: ResolvedBrief,
) -> list[_Event]:
    """Build event list for one exordium demo using the recipe interpreter."""
    recipe: ExordiumRecipe = load_recipe(name=brief.exordium)
    resolved: list[ExordiumEvent] = resolve_recipe(
        recipe=recipe,
        pair=pair,
        brief=brief,
    )
    key: str = pair.home_key
    events: list[_Event] = []
    voice_octaves: dict[int, int] = {}
    voice_events: dict[int, list[_Event]] = {}
    for rev in resolved:
        if rev.material == "silent":
            continue
        oct: int = _choose_voice_octave(
            rev=rev, key=key, brief=brief,
            voice_octaves=voice_octaves, voice_events=voice_events,
        )
        voice_octaves[rev.voice] = oct
        pre_len: int = len(events)
        _add_voice(
            events=events,
            degrees=rev.degrees,
            durations=rev.durations,
            pitch_levels=rev.pitch_levels,
            home_key=key,
            opening_degree=rev.degrees[0],
            opening_octave=oct,
            start=rev.onset,
            channel=rev.voice,
            velocity=VOICE_VELOCITIES[rev.voice],
        )
        voice_events.setdefault(rev.voice, []).extend(events[pre_len:])
    return events
