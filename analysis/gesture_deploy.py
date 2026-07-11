"""Deterministic deployment of a gesture grammar into a per-bar verb sequence
(finding #118, D3 -- the SUCCESSION layer's core).

The freeze-not-sample rule (gesture_stream_method.md S5): a mined succession table
is NOT sampled at runtime -- that is the runtime-Markov ceiling prove_v2 hit, and
A005 forbids RNG in the executor. Instead each step selects DETERMINISTICALLY from
the ORDERED PREFERENCE of the current verb's continuations, dispatched by BAR
POSITION (V001): bar i takes the (i mod k)-th preference among the top ``_SPREAD``,
so the sequence follows the grammar's shape yet VARIES with position instead of
collapsing to the single most-likely continuation (the "reads mechanical" risk).
No RNG; the same grammar + bar count always yields the same sequence.
"""

from analysis.gesture_grammar import GestureGrammar, ordered_preference

# Cycle among the top-N continuations by bar position (V001 variety without RNG).
_SPREAD: int = 3
_VOICES: tuple[str, str] = ("melody", "bass")
_PLANES: tuple[str, str] = ("tonal", "rhythm")


def deploy_plane(succession: dict[str, dict[str, int]], marginal: dict[str, int],
                 bars: int) -> list[str]:
    """The per-bar verb sequence for one voice/plane. Bar 0 opens on the marginal's
    top verb; each next verb is the (bar mod k)-th ordered preference of the previous
    verb's continuations (k = min(#prefs, _SPREAD)), falling back to the marginal's
    order when the previous verb has no recorded continuation."""
    assert bars >= 1, f"deploy needs >= 1 bar, got {bars}"
    opening: list[str] = ordered_preference(marginal)
    assert opening, "empty marginal: the grammar plane has no verbs to deploy"
    sequence: list[str] = [opening[0]]
    for bar in range(1, bars):
        prefs: list[str] = ordered_preference(succession.get(sequence[-1], {})) or opening
        sequence.append(prefs[bar % min(len(prefs), _SPREAD)])
    return sequence


def deploy(grammar: GestureGrammar, bars: int) -> dict[str, dict[str, list[str]]]:
    """Per-voice {tonal, rhythm} verb sequences for ``bars`` bars, deterministic from
    the frozen grammar -- the SUCCESSION each voice speaks, ready for the realiser."""
    return {
        voice: {
            plane: deploy_plane(grammar.succession[voice][plane],
                                grammar.marginals[voice][plane], bars)
            for plane in _PLANES}
        for voice in _VOICES}
