"""The DCP subject frame-directory + manifest naming (one home, four users).

A DCP subject is key/mode-free but tied to a FRAME -- metre, subject length in
bars, harmonic rhythm. That frame names the subfolder a sweep writes into
(`subject_dcp_campaign`), the subfolder promotion commits into
(`subject_dcp_promote`), and the subfolder the committed source resolves a brief
against (`subject_source_dcp`). The two manifest FILENAMES inside each subfolder
(curated + complete) are shared by the same users. All three names live in this LEAF
module (no engine imports) -- the source seam can import them without dragging the
CP-SAT solver or reintroducing the composition_model cycle.
"""

# A sweep writes TWO per-frame manifests, split by concern (one literal each, shared
# by all readers):
#   subject_prizes.yaml -- the CURATED view: the --manifest-limit top-ranked subjects
#     PLUS the full prize span. The compose source (subject_source_dcp), the `_readme.csv`
#     index and the killed-run finalizer read this -- the best subjects, browsably small.
#   subject_all.yaml -- the COMPLETE admitted survivor set, uncapped. The layered CS2
#     sweep (subject_dcp_layered) reads this so it lays CS2 over EVERY octave-invertible
#     survivor, not just the curated top; nothing else reads it.
PRIZES_MANIFEST: str = "subject_prizes.yaml"
ALL_MANIFEST: str = "subject_all.yaml"


def frame_dirname(
    *, metre: tuple[int, int], bars: int, harmonic_rhythm: str, voice_count: int = 2,
) -> str:
    """The per-frame subfolder name, e.g. '4-4_2bar_half_bar_2v'. Encodes the metre,
    bar-length AND voice count so distinct frames never collide in one library tree.

    The voice count is ALWAYS suffixed (`_2v`, `_3v`), so 2-voice and 3-voice frames are
    symmetric and self-labelling: a 3-voice sinfonia sweep (design S8) layers a third line
    onto the SAME metre/bars/harmonic-rhythm as the 2-voice invention, and each keeps a
    distinct population under its own `_<N>v` subfolder rather than overwriting the other."""
    base: str = f"{metre[0]}-{metre[1]}_{bars}bar_{harmonic_rhythm}"
    return f"{base}_{voice_count}v"
