# publisher / fx_sources / ir

The **impulse responses** for the shared convolution room. Every voice is sent to
the same room, so a consort sounds like an ensemble in one space rather than a set
of separately reverberated tracks. Two rooms are committed: `reaper.yaml` `reverb_bus` is
the default, and a consort names another with `reverb_room:`, which `reverb_rooms` maps
to its bus (see docs/Tier5_Guides/reverb_setup.md).

- `st_margarets_ncem_r17_w.wav` — St Margaret's Church (NCEM), York; RT60 ~1.49 s.
  The chamber/consort room, used by `reverb_bus.rpp`.
- `lady_chapel_stalbans_a_w.wav` — Lady Chapel, St Albans Cathedral; T30 ~1.98 s.
  The organ room as MEASURED (source position A, near the source: 66% of its energy
  is the 4.5 ms direct pulse). No bus loads it; it is the source of the next file.
- `lady_chapel_stalbans_a_w_wet.wav` — GENERATED, do not edit: the organ room with its
  direct sound removed and its level calibrated, used by `reverb_bus_organ.rpp`
  (reverb_setup.md section 3.5). Made by

  ```
  python tools/derive_wet_ir.py --source src/publisher/fx_sources/ir/lady_chapel_stalbans_a_w.wav --direct-ms 3.7 --gain-db -7.4 --out src/publisher/fx_sources/ir/lady_chapel_stalbans_a_w_wet.wav --write
  ```

  `--direct-ms 3.7`: the quiet gap after the direct peak, before the first reflection
  at +4 ms. `--gain-db -7.4`: the organ room's late reverberation per unit send at the
  chamber bus's level (measured by rendering one organ note through each bus).
- `ATTRIBUTION.txt` — sources and licences (both OpenAIR, CC BY 4.0). Read this
  before redistributing anything built from them.

## Outputs

None — input to the reverb bus at render time.
