# Scorer

The scorer describes the piece in numbers. The checker gives the verdict on rule violations, and the listener supplies the musical judgement.

| Measurement | Owner |
| --- | --- |
| Per-piece report | `evaluation_scorer.py` |
| Interval quality by metric position | `evaluation_scorer_harmonic.py` |
| Key-profile correlation | `evaluation_scorer_key.py` |
| Voice-leading by pitch proximity | `evaluation_scorer_smoothness.py` |
| Register, density and dissonance by bar | `tension_measure.py` |

Smoothness, mean interval, harmonic quality and the register curve read each part's melodic line. Density, dissonance and key correlation read every sounding note, including the other members of a grip.
