"""The phrase breath explaining itself (D003; the BR design's S8): the `L2br` lines, one text for both trace modes.

- `plan_line`: ONE decision line per piece -- the clock (tempo and felt beat), the rule, every phrase end the walk
  considered in time order with its seconds, kinds, chord and verdict, and every stretch of motion the walk leaves
  past 30 s (flagged past the census's 65 s ceiling).
- `breath_line`: one line per breath -- its bar, tier, landing beat (notated and felt), seconds, the motion before it,
  kinds, chord, approach (`b<bar> beat <n>`: it may start in the bar before), span, release, landing tones, the held
  dominant, the arrival, the phrase end it was preferred over.

The arch prints both as flat decision lines (`planner.phrase_breath_plan`); the device schedule's tree, which replaces
the flat lines, prints the plan line as a node of its root and each breath line as a BREATH node under its block
(`device_schedule.device_schedule_plan_tree_breath`), read off the plan's `BreathPlan`. The items are separated by
" | " and a phrase end reads `b<bar>[ <seconds> s] kinds <k+k> chord <chord>: <tier|unsuitable> -- <verdict|why>`, so
the gate's parser (`output/nvoice_parts/br/gate/br0_placement.py`) reads both modes alike.
"""
from __future__ import annotations

from fractions import Fraction

from common.constants import PITCH_CLASS_NAMES
from common.constants_breath import BREATH_AFTER_SECONDS, BREATH_CEILING_SECONDS, COMMA_PREFERENCE_SECONDS
from common.domain_breath import PhraseBreath
from common.domain_breath_plan import BreathPlan, PhraseEndVerdict
from theory.metre import bar_length as metre_bar_length
from theory.tempo_seconds import seconds_of

PLAN_TAG: str = "L2br Breath plan: "        # the plan line's lead, the gate parser's anchor
BREATH_TAG: str = "L2br Breath b"           # a breath line's lead


def plan_line(plan: BreathPlan) -> str:
    """The piece's one `L2br Breath plan` line."""
    clock = (f"q={plan.tempo_bpm} felt beat {plan.felt} ({_s(plan.felt, plan, 2)} s); after "
             f"{BREATH_AFTER_SECONDS} s of motion the first suitable phrase end breathes, a comma landing within "
             f"{COMMA_PREFERENCE_SECONDS} s after it preferred")
    return PLAN_TAG + " | ".join([clock, *(_end_item(end) for end in plan.ends), _stretches(plan)])


def _end_item(end: PhraseEndVerdict) -> str:
    if end.site is None:
        return f"b{end.bar} kinds {'+'.join(sorted(end.kinds))} chord {end.chord}: {end.verdict} -- {end.why}"
    return (f"b{end.bar} {float(end.site.seconds):.1f} s kinds {'+'.join(sorted(end.kinds))} chord {end.chord}: "
            f"{end.site.tier}{'' if end.comma_why is None else f' (no comma: {end.comma_why})'} -- {end.verdict}")


def _stretches(plan: BreathPlan) -> str:
    """Every stretch of motion past 30 s: from the piece's start or the last breath's barline to the next landing or
    the body's end, with its excess, flagged past the census's ceiling."""
    starts = [Fraction(0), *(b.barline for b in plan.breaths)]
    stops = [*(b.landing for b in plan.breaths), plan.motion_end]
    items = [_stretch(start, stop, plan) for start, stop in zip(starts, stops)
             if seconds_of(duration=stop - start, tempo_bpm=plan.tempo_bpm) > BREATH_AFTER_SECONDS]
    return f"stretches past {BREATH_AFTER_SECONDS} s: " + ("; ".join(items) if items else "none")


def _stretch(start: Fraction, stop: Fraction, plan: BreathPlan) -> str:
    length = seconds_of(duration=stop - start, tempo_bpm=plan.tempo_bpm)
    ceiling = f", over the {BREATH_CEILING_SECONDS} s ceiling" if length > BREATH_CEILING_SECONDS else ""
    return (f"{_s(start, plan, 1)}-{_s(stop, plan, 1)} s "
            f"(+{float(length - BREATH_AFTER_SECONDS):.1f} s{ceiling})")


def _s(duration: Fraction, plan: BreathPlan, places: int) -> str:
    """*duration* in seconds at the plan's clock, to *places* decimals."""
    return f"{float(seconds_of(duration=duration, tempo_bpm=plan.tempo_bpm)):.{places}f}"


def breath_line(breath: PhraseBreath, plan: BreathPlan) -> str:
    """One breath's `L2br Breath` line."""
    bar_len = metre_bar_length(metre=plan.metre)
    bar_start = breath.barline - bar_len
    unit = Fraction(1, plan.metre[1])
    chord = next(end.chord for end in plan.ends if end.bar == breath.bar)
    release = breath.barline - breath.release
    return (f"{BREATH_TAG}{breath.bar}: {breath.tier} at beat {(breath.landing - bar_start) / unit + 1} (felt beat "
            f"{(breath.landing - bar_start) / breath.felt + 1}) of {plan.metre[0]}/{plan.metre[1]}, "
            f"{float(breath.seconds):.2f} s, after {float(breath.motion):.1f} s of motion; "
            f"kinds {'+'.join(sorted(breath.kinds))}; chord {chord}; approach from "
            f"{_bar_beat(onset=breath.approach, bar=breath.bar, bar_start=bar_start, bar_len=bar_len, unit=unit)}, "
            f"span {breath.span} ({_s(breath.span, plan, 2)} s), "
            f"release {release} ({_s(release, plan, 2)} s); lands {PITCH_CLASS_NAMES[breath.root_pc]} (lower) and "
            f"{PITCH_CLASS_NAMES[breath.upper_landing_pc]} (upper)"
            + "".join(f"; {extra}" for extra in _extras(breath=breath, bar_start=bar_start, unit=unit)))


def _bar_beat(*, onset: Fraction, bar: int, bar_start: Fraction, bar_len: Fraction, unit: Fraction) -> str:
    """*onset* as `b<bar> beat <n>` (1-based, in the notated unit) in the bar it falls in, found from *bar*, which
    starts at *bar_start*: an approach may start in the bar before the breath's."""
    shift = (onset - bar_start) // bar_len
    return f"b{bar + shift} beat {(onset - bar_start - shift * bar_len) / unit + 1}"


def _extras(*, breath: PhraseBreath, bar_start: Fraction, unit: Fraction) -> list[str]:
    """The held dominant (a comma), the arrival (a thinning comma), the plain phrase end a comma was preferred over."""
    out: list[str] = []
    if breath.dominant_root_pc is not None:
        out.append(f"the dominant {PITCH_CLASS_NAMES[breath.dominant_root_pc]} held over the approach")
    if breath.arrival is not None:
        out.append(f"arrival beat {(breath.arrival - bar_start) / unit + 1}")
    if breath.preferred_over is not None:
        out.append(f"preferred over b{breath.preferred_over[0]} ({float(breath.preferred_over[1]):.1f} s)")
    return out
