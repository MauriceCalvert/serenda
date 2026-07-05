"""Ensemble: the single named selection for *who plays what* + how the voices
sit together (render_mix spec section 2).

One ``data/ensembles/<name>.yaml`` binds an instrument to each voice and defines
the treatment of the two structural roles -- *lead* (the voice carrying the
material in a span) and *duck* (everyone else). It **supersedes** a genre's
inline ``forces:`` (operator ruling 2026-06-26): a genre names ``ensemble:
<name>`` and this file is the source of truth for the binding.

The pivotal contract is the **loader split** (section 2.1): ``load_ensemble``
returns TWO distinct surfaces, never one blended object --

- ``EnsembleBinding`` (instrument stems only) is the ONLY thing the planner
  receives, so no render field (level_db, pan, send, profile, mix) can perturb
  the engraved octave/compass decisions and break byte-reproducibility;
- ``EnsembleMix`` (profiles, mixes, pans, sends, balance) is the ONLY thing the
  render layer receives -- post-engraving, byte-identical to the engraved .note.

Defensive against faulty external YAML (CLAUDE.md Coding): a bad value throws
with a message that makes the fix obvious. Structural range invariants live on
the dataclasses' ``__post_init__`` (every construction path, L017); the
voice-count match and the per-library file-existence checks need the genre's
voice count and the filesystem, so they live in ``load_ensemble``.

This module is a FACADE (M008 size split): the treatment dataclasses live in
``mix.ensemble_balance``, the descriptor + split surfaces in
``mix.ensemble_descriptor``, and the loader in ``mix.ensemble_loader``. Every
public name is re-exported here so external callers resolve unchanged.

See docs/Tier3_Design/render_mix_model.md section 4 and
docs/Tier4_Specs/render_mix.md section 2.
"""
from mix.ensemble_balance import (
    Balance,
    DuckTreatment,
    LeadTreatment,
)
from mix.ensemble_descriptor import (
    Ensemble,
    EnsembleBinding,
    EnsembleMix,
    EnsembleVoice,
    build_ensemble,
)
from mix.ensemble_loader import (
    load_ensemble,
    load_ensemble_binding,
    validate_ensemble_libraries,
)
