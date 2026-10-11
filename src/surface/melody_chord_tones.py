"""The CHORD TONES near a line note, as scale positions (moved out of `surface.melody_fill` unchanged, so the two-tune
fill can read the same definition without an import cycle -- scarlatti_two_tunes.md T2, L017)."""

# A triad's members as diatonic steps above its root: root, third, fifth.
_TRIAD_STEPS: frozenset[int] = frozenset({0, 2, 4})


def _chord_tones_near(*, base_pos: int, near: int) -> list[int]:
    """The chord's tones (the triad steps over *base_pos*) within a seventh either side of *near*, by diatonic step
    from it: so the chord tone next to any note exists in both directions wherever the line has climbed or fallen. A
    set fixed on the bar's ROOT, two octaves either way, ran out under a line further from it (F/12, P1: a run with
    nothing left to step to). A tie in sounding distance takes the lower tone (`_treated`, `_run_step`)."""
    return [near + d for d in range(-7, 8)
            if (near + d - base_pos) % 7 in _TRIAD_STEPS]  # lawcheck: L028 diatonic-degree wrap (position -> chord step), an identity not a clock
