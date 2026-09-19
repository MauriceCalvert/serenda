"""Entry planner -- bars, voices, treatments, registers, explicit octaves.

Plans the entry sequence over the as-built GeneratedSubjectPair (the
generator's product; the hand-authored SubjectPair library is
retired). Octave assignment is L025-explicit: every entry stores one
octave per note for every active voice; renderers never infer
register. Spec: docs/Tier4_Specs/entry_planner.md.

This module is a FACADE. Under the M008 size law the implementation is
split across cohesive sibling modules; the public names are re-imported
here so external callers resolve them unchanged at
`planner.entry_planner`:
  * entry_planner_octaves   -- explicit (degree, octave) octave assignment
  * entry_planner_registers -- per-entry register derivation and fitting
  * entry_planner_treatment -- treatment selection (which device an entry takes)
  * entry_planner_lines     -- line/octave mapping per treatment
  * entry_planner_seam      -- seam-context notes and add-only fault filter
  * entry_planner_build     -- entry building and the realisation gate
  * entry_planner_spans     -- exposition/development/peroration placement
  * entry_planner_sequence  -- plan_entries orchestration + lead schedule

WHERE the development's entries go, and WHY each one is there, is no longer here at all: the
retired `entry_planner_grid` / `entry_planner_alignment` pair (a density clock plus a snap that
moved the key journey onto it) is replaced by the `planner.development_*` family, whose plan this
package realises (fingerprints W1).
"""

import logging

from planner.entry_planner_build import (
    CS_ANCHOR_CANDIDATES,
    _best_candidate_for_treatment,
    _build_entry,
    _stretto_delay_candidates,
)
from planner.entry_planner_lines import (
    _fit_and_assign,
    _inversion_octaves,
    _line_for_voice,
)
from planner.entry_planner_treatment import (
    certified_stretto_delays,
    stretto_viable,
    treatment_for,
)
from planner.entry_planner_octaves import (
    MIDI_OCTAVE_MAX,
    MIDI_OCTAVE_MIN,
    _degree_octave_midi,
    _midi_at_pos,
    assign_octaves,
    pl_anchored_octaves,
    register_fits,
)
from planner.entry_planner_registers import (
    MIN_REGISTER_WIDTH,
    S10_MIN_SEPARATION,
    S11_MAX_GAP,
    _registers_for_entry,
    fit_register,
)
from planner.entry_planner_seam import _adjacent_context_notes, _new_faults
from planner.entry_planner_sequence import plan_entries, plan_lead_schedule

_logger: logging.Logger = logging.getLogger(__name__)
