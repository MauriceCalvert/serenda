"""Per-form prelude recipes (A003: the prelude's front-door recipe is DATA in
``forms.yaml``, not Python constants in full_prelude.py).

A ``PreludeForm`` names the engine (the default harmonic motor), the register
profile, the major/minor grand tours (the key journey the piece travels,
ending on the dominant), and the per-leg texture map -- everything
``compose_full_prelude`` used to hardcode. The ``grand`` form reproduces the
operator-approved #0120 Tier-1 map byte-for-byte; the data file is the seam
new genres and within-genre variety hang off (prelude_refactor_plan.md S6).

Defensive throughout (external data): every field is type-checked and every
name resolved at load time, so a typo throws at source with a fix-obvious
message rather than degrading silently (the no-fallback law). ``parse_form``
takes a raw mapping directly, so a malformed recipe is falsifiable without a
file (fortspinnung_forms_test).

This module is a facade (M008): the ``PreludeForm`` recipe lives in
``forms_recipe``, the defensive parsers in ``forms_parse``, and the disk/cache
loaders in ``forms_load``. The public names are re-exported here so external
callers resolve ``figuration.fortspinnung.forms.<name>`` unchanged.
"""

from figuration.fortspinnung.forms_load import form_names, load_form
from figuration.fortspinnung.forms_parse import (
    parse_figure,
    parse_form,
    parse_station,
    parse_texture,
)
from figuration.fortspinnung.forms_recipe import PreludeForm, Station
