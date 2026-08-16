# treatments

**Voice-expansion treatment table.** One file, `treatments.yaml`: a named table of how the
soprano and bass voices are expanded from source material (subject, counter-subject, pedal,
...). Loaded by **`common/treatment_table.py`** (`load_treatment`, cached per process);
`data/treatments/treatments.yaml`.

Scope caveat, verified against the code: most of this table is POC-era and **not** read by
the live pipeline — but three values genuinely are. `entry/entry_renderer_treatments.py`
reads `FRAGMENT_NOTES = fragment_head_size()` (the `fragmentation` head size) and the
fragmentation follower delay; `episode/render_seams.py` reads `pedal_type("pedal_dominant")`.
So the entries actually consumed today are `fragmentation` (its `soprano_transform_params.
size` and `bass_delay`) and the two pedal treatments (their `pedal_type` + `bass_source`).
The remaining named treatments and `bar_treatments` are exposed raw for a future consumer;
`tools/lab/README.md`'s blanket "not read by the current pipeline" is stale for those three
paths.

## Structure

- **`_default`** — the base mapping every named treatment inherits. `load_treatment(name)`
  starts from a copy of `_default` and overlays the named entry, so an entry states only what
  differs. The load asserts `_default` exists.
- **A named treatment** (`augmentation`, `fragmentation`, `pedal_dominant`, ...) — a mapping
  overriding `_default` fields. `load_treatment` rejects the names `_default` and
  `bar_treatments` and any unknown name.
- **`bar_treatments`** — the POC-era phrase-concatenation list, exposed raw (no `_default`
  inheritance). Each item is `{name, transform, shift}` and cycles bar-by-bar to avoid
  consecutive repeats.

## Per-voice parameters (prefix `soprano_` or `bass_`)

Both voices carry the same six fields, defaulted in `_default`:

- `{voice}_source` — material source: `subject`, `counter_subject`, `sustained`, `pedal`,
  `schema`, `accompaniment`.
- `{voice}_transform` — melodic transform: `none`, `invert`, `retrograde`, `head`, `tail`,
  `augment`, `diminish`.
- `{voice}_transform_params` — a mapping of transform args, e.g. `{ size: 4 }` for
  `head`/`tail`, `{ min_duration: 1/16 }` for `diminish`. `treatment_table.fragment_head_size`
  reads `soprano_transform_params.size` off `fragmentation` and asserts it is a positive int.
- `{voice}_derivation` — post-transform derivation: `null` or `imitation`.
- `{voice}_derivation_params` — derivation args, e.g. `{ interval: -4 }` for `imitation`.
- `{voice}_delay` — entry delay as a fraction (`1/4`, `1/2`, `1`) or int, creating a rest
  before the voice enters. `treatment_table.fragment_follower_delay` parses `bass_delay` off
  `fragmentation` via `_fraction` (int or `"a/b"` string).
- `{voice}_direct` — bool; when true the source is used directly, bypassing bar-treatment
  cycling.

`_default` also carries `interdictions` — a list of passes forbidden for the treatment
(`ornaments`, `inner_voice_gen`); free-form, not validated by the loader.

## Special parameters (only on the treatments that use them)

- `pedal_type` — `tonic` or `dominant`, on the pedal treatments. `treatment_table.pedal_type`
  reads it and asserts the value is one of the two AND that `bass_source == "pedal"`.
- `swap_at` — a phrase fraction (e.g. `1/2`) at which `voice_exchange` swaps material.
- `schema` — a schema name (e.g. `romanesca`) for the `schema` treatment.

## bar_treatments item fields

- `name` — the bar treatment's name.
- `transform` — `none`, `head`, `tail`, `invert`, `retrograde`.
- `shift` — an integer scale-degree shift applied to that bar.
