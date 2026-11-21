# humanisation/styles

One **humanisation style** per file: `<style>.yaml` is the shared MANNERS of a performance --
the expressive shaping and articulation every instrument in that style takes on, independent of
any one instrument's own dynamic window. The styles include `baroque` (restrained rubato, clear metric
hierarchy, crisp detache, notes inegales) and `cantabile` (a strong phrase envelope and singing
melody for the bowed & blown lines), and `connected` (longer keyboard gates, with no metric detachment or notes inegales). A render names one with `--humanise <instrument>/<style>` (or a
bare `<style>`): the instrument each part is humanised as is its binding row's `profile:`, a consort's or the
default binding's (`data/formations/_defaults.yaml`); only with no consort is an explicit instrument taken
verbatim (the parts core's K9b).

Loaded by `src/humanisation/profile.py` (`load_profile(instrument, style)`), which MERGES the
`data/humanisation/instruments/<instrument>.yaml` physical profile with this style file: **style
values OVERRIDE the instrument where both set a key** (deep-merged span by span). So a style file
carries only the keys it wants to impose on top of the instrument -- the manners the whole
performance shares (rubato arc, metric accent, gate character) -- and leaves the instrument's own
dynamic window / timing untouched by omitting those keys.

Apart from `melody:` (below), the schema is EXACTLY the same as `data/humanisation/instruments/` -- the same `timing`,
`dynamics`, `articulation` spans and `enabled_models`, with the same types and the same built-in
defaults. **See `../instruments/_readme.md` for the full key-by-key reference.** A style simply
sets a subset. In practice a style leans on:

- `timing`: `rubato_max_accel`, `rubato_max_decel`, `rubato_cadence_start`, `agogic_downbeat_ms`
  -- the phrase tempo arch (a push toward the peak, a relaxation into the cadence).
- `dynamics`: `phrase_envelope_strength`, `metric_weight_range` -- how hard the dynamics DRIVE
  with direction (cantabile turns these up; baroque keeps a flatter keyboard envelope).
- `articulation`: `default_gate`, `staccato_gate`, `fast_passage_gate`, `phrase_end_gate`,
  `metric_articulation`, `melody_legato`, `notes_inegales_ratio`, `notes_inegales_threshold` --
  the crisp detache default, the weak-beat lift, and the singing legato melody above it.

Any key a style omits keeps the merged-in instrument value (or, if neither sets it, the built-in
default). A style may also set `enabled_models`, but the shipped styles omit that key.

**One key is the style's alone and REQUIRED: `melody:`**, the part the analysis treats as the tune (it sings
legato, leads, is brought forward in the balance). It is an OWNER SELECTOR -- `first_in_order` (the formation's
first part) or `foundation` -- resolved on the piece's formation by the caller, never a voice number
(docs/Tier3_Design/nvoice_parts.md S8.1; the parts core's K9b). The shipped styles state `first_in_order`, the
part the humaniser has always sung (voice 0). One part sings for the whole ensemble, so the key lives here and
nowhere else: `load_profile` refuses a style that omits it, a value outside the selectors, and an instrument file
that states it.
