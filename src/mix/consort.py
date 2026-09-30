"""Consort: the single named selection for *who plays what* + how the voices
sit together (render_mix spec section 2).

One ``data/consorts/<name>.yaml`` binds an instrument to each voice and defines
the treatment of the two structural roles -- *lead* (the voice carrying the
material in a span) and *duck* (everyone else). It **replaced** a genre's
inline ``instrumentation:`` list (operator ruling 2026-06-26; that key retired at the parts core's K1, deleted at
K12): a genre names ``consort: <name>`` and this file is the source of truth for the binding.

The pivotal contract is the **loader split** (section 2.1): ``load_consort``
returns TWO distinct surfaces, never one blended object --

- ``FormationBinding`` (``common.domain_formation``: the formation and each part's
  instrument stem and actuator) is the ONLY thing the planner receives, so no render
  field (level_db, pan, send, profile, mix) can perturb the engraved octave/compass
  decisions and break byte-reproducibility;
- ``ConsortMix`` (profiles, mixes, pans, sends, levels, ducks, balance) is the ONLY thing the
  render layer receives -- post-engraving, byte-identical to the engraved .note.

Defensive against faulty external YAML (CLAUDE.md Coding): a bad value throws
with a message that makes the fix obvious. Structural range invariants live on
the dataclasses' ``__post_init__`` (every construction path, L017); the
voice-count match and the per-library file-existence checks need the genre's
voice count and the filesystem, so they live in ``load_consort``.

This module is a FACADE (M008 size split): the treatment dataclasses live in
``mix.consort_balance``, the descriptor + split surfaces in
``mix.consort_descriptor``, the hand-binding refusals in ``mix.consort_actuators``,
the global stereo and balance rules in ``mix.consort_stereo`` and
``mix.consort_accompaniment``, and the loader in ``mix.consort_loader``. Every public
name is re-exported here so external callers resolve unchanged.

See docs/Tier3_Design/render_mix_model.md section 4 and
docs/Tier4_Specs/render_mix.md section 2.
"""
from mix.consort_actuators import (
    instrument_actuator_names,
    validate_consort_actuators,
)
from mix.consort_balance import (
    Balance,
    DuckTreatment,
    LeadTreatment,
)
from mix.consort_descriptor import (
    Consort,
    ConsortMix,
    ConsortVoice,
    build_consort,
)
from mix.consort_loader import (
    consort_placeholders,
    consort_voice_count,
    load_consort,
    load_consort_binding,
    validate_consort_libraries,
)
