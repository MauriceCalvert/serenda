"""Render-side constants (facade group): how a sampled instrument's notes are read.

Re-exported by `common.constants`; import from there, not from this module directly.
"""

# The window a sampled note's loudness is read over, in seconds after its onset in a render, or
# after its region's ``offset`` when the sample file is read directly (tools/measure_key_evenness.py,
# tools/regulate_sfz.py). A SUSTAINED note -- blown, bowed or winded -- is read in its steady tone,
# past the attack and inside the shortest sample: the window the organ was regulated over
# (2026-09-25). A plucked or struck string's loudness IS its attack, and by a second it has died
# away, so a DECAYING note is read from its onset.
SAMPLE_READ_SUSTAINED_S: tuple[float, float] = (0.2, 0.95)
SAMPLE_READ_DECAYING_S: tuple[float, float] = (0.0, 0.5)

# How far one sample may stand off its neighbours' line before it is a JUMP: the operator's "a
# jump between neighbouring samples" (2026-09-25), almost always a recording artefact. Read by the
# evenness report (publisher.key_evenness) and by regulation, which fits a rank's register curve
# without any sample this far off it (publisher.sfz_regulate).
SAMPLE_JUMP_DB: float = 2.0

# How many open strings the sympathetic resonator bank tunes: the string sliders of
# `src/publisher/fx_sources/jsfx/sympathetic_strings.jsfx`. Six, the most any instrument file
# declares (the viols); an instrument with more is refused where its mix is loaded
# (mix.mix_open_strings), not silently truncated in the render.
SYMPATHETIC_STRING_SLOTS: int = 6

# The published score video's frame (publish --video, publisher.score_video): ly2video renders the
# scrolling score at this size, and the letterbox keeps its full WIDTH while cropping its height to
# the band the staves use (publisher.video_letterbox). 1080p, the operator's 2026-10-05 recipe.
VIDEO_WIDTH_PX: int = 1920
VIDEO_HEIGHT_PX: int = 1080
