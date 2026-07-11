"""Deterministic, DIRECTION-biased deployment of a gesture grammar into a per-bar
verb sequence (finding #118, D3 -- the SUCCESSION + DIRECTION layers' core).

The freeze-not-sample rule (gesture_stream_method.md S5): a mined succession table
is NOT sampled at runtime -- that is the runtime-Markov ceiling prove_v2 hit, and
A005 forbids RNG in the executor. Selection is DETERMINISTIC.

DIRECTION (S6) applies to BOTH planes, each with its own axis:

  - TONAL: a per-bar ``need`` in {-1,0,+1} from the arc's register trajectory (rising
    leg toward the climax => +1, falling leg => -1). The axis is pitch direction --
    ascending {scale_up, skip_up} vs descending {scale_down, skip_down}.
  - RHYTHM: a per-bar DENSITY ``need`` from the arc (busy toward the climax, sparse at
    the ends). The axis is density -- busy {run} vs sparse {sustain}; this replaces the
    old mechanical run/other/sustain rotation (the "start-stop" the ear flagged).

On a directed bar the OPPOSITE-axis verbs are DROPPED from the grammar's real
continuations and the matching ones ranked ahead of the axis-neutral verbs; the
position schedule (V001: bar mod k over the top ``_SPREAD`` of that goal-side pool)
then picks within it -- a composed, goal-directed sequence, never a mechanical cycle
nor a fixed point, and never a continuation the composer does not use (it falls back to
the full preferences only when the grammar offers nothing on the goal side). ``need ==
0`` leaves selection at the grammar's own count order -- backward-identical to the
pre-direction deployment. All deterministic (A005).
"""

from gesture_stream.grammar import GestureGrammar, ordered_preference

# Cycle among the top-N (direction-ranked) continuations by bar position.
_SPREAD: int = 3
_VOICES: tuple[str, str] = ("melody", "bass")
_PLANES: tuple[str, str] = ("tonal", "rhythm")
# Tonal DIRECTION axis: ascending vs descending scalar/skip verbs.
_UP: tuple[str, ...] = ("scale_up", "skip_up")
_DOWN: tuple[str, ...] = ("scale_down", "skip_down")
# Rhythm DENSITY axis: the busiest surface vs the sparsest (a held note); the middle
# verbs (plain/dotted/syncope/other) are density-neutral, kept for variety.
_BUSY: tuple[str, ...] = ("run",)
_SPARSE: tuple[str, ...] = ("sustain",)
# Per-plane (forward-when-need>0, backward-when-need>0) direction classes.
_AXES: dict[str, tuple[tuple[str, ...], tuple[str, ...]]] = {
    "tonal": (_UP, _DOWN), "rhythm": (_BUSY, _SPARSE)}


def _pick(prefs: list[str], need: int, bar: int,
          forward: tuple[str, ...], backward: tuple[str, ...]) -> str:
    """The bar's verb. With direction (need != 0) the OPPOSITE-axis verbs are DROPPED
    (not merely down-ranked) and the matching ones ranked ahead of the axis-neutral
    verbs, so the (bar mod k) position cycle stays on the goal side rather than sampling
    the wrong way ~1/k of the time. Falls back to the full preferences only when the
    grammar offers nothing on the goal side (never inventing a continuation)."""
    fwd, bwd = (forward, backward) if need >= 0 else (backward, forward)
    ranked: list[str] = prefs if need == 0 else sorted(
        prefs, key=lambda v: 0 if v in fwd else 2 if v in bwd else 1)
    if need != 0:
        ranked = [verb for verb in ranked if verb not in bwd] or ranked
    return ranked[bar % min(len(ranked), _SPREAD)]


def deploy_plane(succession: dict[str, dict[str, int]], marginal: dict[str, int],
                 bars: int, needs: list[int] | None = None,
                 forward: tuple[str, ...] = _UP, backward: tuple[str, ...] = _DOWN) -> list[str]:
    """The per-bar verb sequence for one voice/plane. Bar 0 opens on the direction-
    preferred marginal verb (the top verb matching ``needs[0]``, or the marginal's top
    when ``need == 0``); each next verb is the direction-ranked (bar mod k)-th preference
    of the previous verb's continuations, falling back to the marginal when the previous
    verb has no recorded continuation. ``forward``/``backward`` are the plane's DIRECTION
    axis (tonal pitch by default; rhythm density passed explicitly). ``needs`` (per-bar
    direction) defaults to none, backward-identical to the pre-direction deployment."""
    assert bars >= 1, f"deploy needs >= 1 bar, got {bars}"
    steps: list[int] = needs if needs is not None else [0] * bars
    assert len(steps) == bars, f"needs length {len(steps)} != bars {bars}"
    opening: list[str] = ordered_preference(marginal)
    assert opening, "empty marginal: the grammar plane has no verbs to deploy"
    sequence: list[str] = [_pick(opening, steps[0], 0, forward, backward)]
    for bar in range(1, bars):
        prefs: list[str] = ordered_preference(succession.get(sequence[-1], {})) or opening
        sequence.append(_pick(prefs, steps[bar], bar, forward, backward))
    return sequence


def deploy(grammar: GestureGrammar, bars: int,
           needs: dict[str, dict[str, list[int]]] | None = None) -> dict[str, dict[str, list[str]]]:
    """Per-voice {tonal, rhythm} verb sequences for ``bars`` bars, deterministic from
    the frozen grammar + the arc-derived per-voice per-plane ``needs`` (DIRECTION:
    ``{voice: {plane: [need per bar]}}``). Each plane biases on its own axis (tonal
    pitch, rhythm density); ``needs`` defaults to none (no direction, backward-identical)."""
    voice_needs: dict[str, dict[str, list[int]]] = needs or {}
    return {
        voice: {
            plane: deploy_plane(
                grammar.succession[voice][plane], grammar.marginals[voice][plane], bars,
                needs=voice_needs.get(voice, {}).get(plane),
                forward=_AXES[plane][0], backward=_AXES[plane][1])
            for plane in _PLANES}
        for voice in _VOICES}
