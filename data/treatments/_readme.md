# treatments

**Voice-expansion treatment table.** One file, `treatments.yaml`: a named table of how the
soprano and bass voices are expanded from source material (subject, counter-subject, pedal).
Loaded by **`common/treatment_table.py`** (`load_treatment`, cached per process).

**Pruned 2026-09-15 (operator ruling).** The POC-era rows nothing read (augmentation, diminution,
imitation, dialogue_invert, voice_exchange, the bass_* rows and a dozen more) and the
`bar_treatments` phrase list were removed. What remains, verified against the code:

- the four entry treatments an emitter renders — `statement`, `inversion`, `stretto`,
  `fragmentation` (`entry/entry_renderer_treatments.py`; `mirror_stretto` renders through
  `entry/entry_renderer_mirror.py` and has no row). Of these only `fragmentation` is READ:
  `fragment_head_size()` takes its `soprano_transform_params.size` and
  `fragment_follower_delay()` its `bass_delay`. The other three rows document the treatment;
  no code reads their values.
- the two pedal rows, `pedal_dominant` and `pedal_tonic`, whose `pedal_type` + `bass_source`
  `episode/render_seams.py` reads through `pedal_type()`.

`common.domain_plan.TREATMENT_VOCABULARY` names the same five renderable treatments.

## Structure

- **`_default`** — the base mapping every named treatment inherits. `load_treatment(name)`
  starts from a copy of `_default` and overlays the named entry, so an entry states only what
  differs. The load asserts `_default` exists.
- **A named treatment** (`fragmentation`, `pedal_dominant`, ...) — a mapping overriding
  `_default` fields. `load_treatment` rejects the name `_default` and any unknown name.

## Per-voice parameters (prefix `soprano_` or `bass_`)

Both voices carry the same seven fields, defaulted in `_default`:

- `{voice}_source` — material source: `subject`, `counter_subject`, `sustained`, `pedal`.
- `{voice}_transform` — melodic transform: `none`, `invert`, `head`.
- `{voice}_transform_params` — a mapping of transform args, e.g. `{ size: 4 }` for `head`.
  `treatment_table.fragment_head_size` reads `soprano_transform_params.size` off
  `fragmentation` and asserts it is a positive int.
- `{voice}_derivation` — post-transform derivation: `null` or `imitation`.
- `{voice}_derivation_params` — derivation args, e.g. `{ interval: -4 }` for `imitation`.
- `{voice}_delay` — entry delay as a fraction (`1/4`, `1/2`, `1`) or int, creating a rest
  before the voice enters. `treatment_table.fragment_follower_delay` parses `bass_delay` off
  `fragmentation` via `_fraction` (int or `"a/b"` string).
- `{voice}_direct` — bool; when true the source is used directly.

`_default` also carries `interdictions` — a list of passes forbidden for the treatment
(`ornaments`, `inner_voice_gen`); free-form, not validated by the loader.

## Special parameters (only on the treatments that use them)

- `pedal_type` — `tonic` or `dominant`, on the pedal treatments. `treatment_table.pedal_type`
  reads it and asserts the value is one of the two AND that `bass_source == "pedal"`.
