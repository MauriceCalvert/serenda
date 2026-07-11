"""DIRECTION + SUCCESSION planning for the gesture_stream model (finding #118, P3).

Build the piece's GestureStreamPlan in the planner (A005): the arc-shaped per-bar
register TRAJECTORY for each voice (DIRECTION -- reusing the melody core's
``plan_register_trajectory``, an "arch" that rises to a mid climax then falls, in
SEPARATED bands so voice 0 sits above voice 1), the per-bar direction NEED derived
from each trajectory's slope, and the frozen grammar DEPLOYED under that need
(SUCCESSION). The realiser (figuration_gesture) then replays the plan RNG-free.
"""

from common.domain import GestureStreamPlan, Scoring
from figuration.melody_core.melody_skeleton import plan_register_trajectory
from gesture_stream.deploy import deploy
from gesture_stream.grammar import load_grammar

# The melody rides the upper half of the keyboard band, the bass the lower half, so
# the two trajectories never cross (voice 0 above voice 1, L004). A rise-then-fall
# "arch" is the phrase shape the arc traces; the deploy need follows its slope.
_CONTOUR: str = "arch"
# Turns-taking CONVERSATION (P4): the bass takes the figure (answers) at the last bar of
# each phrase while the melody holds -- the running figure trades hands, always oblique.
_PHRASE_BARS: int = 4


def _lead_schedule(total_bars: int) -> tuple[bool, ...]:
    """Per-bar turns-taking: True where the BASS leads (figures) -- the last bar of each
    _PHRASE_BARS phrase, an answer rounding off the melody's phrase. Composed (V001), no
    RNG; the melody leads every other bar."""
    return tuple((bar + 1) % _PHRASE_BARS == 0 for bar in range(total_bars))


def _needs(targets: tuple[int, ...]) -> list[int]:
    """Per-bar tonal DIRECTION need in {-1,+1} from the arch: ASCEND up to the peak bar,
    DESCEND after it. Keyed on the peak POSITION, not the rounded per-bar slope, so the
    flat rounding plateau at the top never yields need=0 -- a 0 there lets the count-
    dominant `repeat` verb fill the apex (the repeated-note bars the ear flagged). The
    melody is always going somewhere, so it never sits on `repeat`."""
    peak: int = max(range(len(targets)), key=lambda i: targets[i])
    return [1 if i <= peak else -1 for i in range(len(targets))]


def _density_needs(targets: tuple[int, ...]) -> list[int]:
    """Per-bar rhythm DENSITY need in {-1,0,+1} from the trajectory HEIGHT: busy (+1)
    near the climax (top third of the arch), sparse (-1) near the ends (bottom third),
    neutral between. This gives the rhythm plane a dramatic shape -- contiguous busy and
    calm stretches -- instead of the mechanical run/other/sustain rotation."""
    low: int = min(targets)
    span: int = max(targets) - low
    if span == 0:
        return [0] * len(targets)
    heights: list[float] = [(target - low) / span for target in targets]
    return [1 if h > 0.6 else -1 if h < 0.4 else 0 for h in heights]


def _bands(scoring: Scoring, melody_voice: int) -> tuple[tuple[int, int], tuple[int, int]]:
    """The melody (upper-half) and bass (lower-half) register bands for the trajectory."""
    mel = scoring.assignments[melody_voice]
    bass = scoring.assignments[1 - melody_voice]
    mid: int = (mel.planning_low() + mel.planning_high()) // 2
    return ((mid, mel.planning_high()),
            (bass.planning_low(), (bass.planning_low() + bass.planning_high()) // 2))


def build_gesture_plan(
    *, grammar_path: str, scoring: Scoring, total_bars: int, melody_voice: int,
) -> GestureStreamPlan:
    """The piece's deployed gesture stream + per-bar register targets."""
    (mel_lo, mel_hi), (bass_lo, bass_hi) = _bands(scoring, melody_voice)
    mel_targets: tuple[int, ...] = plan_register_trajectory(
        contour=_CONTOUR, register_offset=0, n=total_bars, lo=mel_lo, hi=mel_hi)
    bass_targets: tuple[int, ...] = plan_register_trajectory(
        contour=_CONTOUR, register_offset=0, n=total_bars, lo=bass_lo, hi=bass_hi)
    streams: dict = deploy(
        load_grammar(grammar_path), total_bars,
        needs={
            "melody": {"tonal": _needs(mel_targets), "rhythm": _density_needs(mel_targets)},
            "bass": {"tonal": _needs(bass_targets), "rhythm": _density_needs(bass_targets)}})
    return GestureStreamPlan(
        melody_tonal=tuple(streams["melody"]["tonal"]),
        melody_rhythm=tuple(streams["melody"]["rhythm"]),
        bass_tonal=tuple(streams["bass"]["tonal"]),
        bass_rhythm=tuple(streams["bass"]["rhythm"]),
        melody_targets=mel_targets, bass_targets=bass_targets,
        bass_leads=_lead_schedule(total_bars))
