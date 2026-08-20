"""Cadence grammar -- the final-family and weight tables, loaded and validated.

The cadence redesign (docs/Tier3_Design/cadence_redesign.md sec 7.1) replaces the
single strength-keyed policy with a data-driven GRAMMAR on two files:

    * data/cadences/final_family.yaml -- the FINAL close as a family: the
      soprano-approach menu (keyed by the degree it lands on), the octave/tenth
      texture voicing, the minor Picardy rate, and the genre PROFILES.
    * data/cadences/weight.yaml -- the realisation WEIGHT ordinal: weight -> gesture
      traits, and the weights each structural slot may draw (interiors omit
      full/grand -- the mechanical D017 cap, sec 6.3).

Everything here is a pure function of the data (A003). The planner owns the seed
(A005); the draw itself is in cadence_select. Both files are parsed DEFENSIVELY.

This is a FACADE, split for M008 into cohesive siblings and re-exported here so
importers are unchanged:
    - `cadence_grammar_model`  -- the frozen dataclasses
    - `cadence_grammar_final`  -- final_family.yaml load + validation
    - `cadence_grammar_weight` -- weight.yaml load + the per-metre template index
"""

from cadence.cadence_grammar_final import load_final_family
from cadence.cadence_grammar_model import (
    FinalFamily,
    FinalProfile,
    SopranoClose,
    WeightGesture,
    WeightModel,
)
from cadence.cadence_grammar_weight import load_weight_model, templates_for_metre

__all__ = [
    "FinalFamily",
    "FinalProfile",
    "SopranoClose",
    "WeightGesture",
    "WeightModel",
    "load_final_family",
    "load_weight_model",
    "templates_for_metre",
]
