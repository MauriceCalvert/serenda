"""The GENERATOR verb alphabets -- the shared contract (finding #118, D2/D3).

The finer deployment vocabulary (gesture_stream_method.md S3): 7 tonal verbs +
6 rhythm verbs, ONE per bar. This is the token set the grammar validates against,
the deployer emits, and the realiser consumes -- so it lives on the composition
side (``src/``). Distinct from the ruler's 6-verb measurement alphabet
(``analysis/gesture_verbs.py``), which is measurement-only and stays in analysis.
The mining classifiers (analysis/gesture_grammar_verbs.py) emit these same tokens.
"""

GEN_TONAL: tuple[str, ...] = (
    "scale_up", "scale_down", "skip_up", "skip_down", "neighbour", "leap", "repeat")
GEN_RHYTHM: tuple[str, ...] = ("run", "sustain", "dotted", "syncope", "plain", "other")
