# publisher / fx_sources / ir

The **impulse responses** for the shared convolution room. Every voice is sent to
the same room, so a consort sounds like an ensemble in one space rather than a set
of separately reverberated tracks. Two rooms are committed; the active one is
chosen by `reaper.yaml` `reverb_bus` (see docs/Tier5_Guides/reverb_setup.md).

- `st_margarets_ncem_r17_w.wav` — St Margaret's Church (NCEM), York; RT60 ~1.49 s.
  The chamber/consort room, used by `reverb_bus.rpp`.
- `lady_chapel_stalbans_a_w.wav` — Lady Chapel, St Albans Cathedral; T30 ~1.98 s.
  The organ room, used by `reverb_bus_organ.rpp` — a larger church tuned for a
  detached organ touch (reverb_setup.md section 3.5).
- `ATTRIBUTION.txt` — sources and licences (both OpenAIR, CC BY 4.0). Read this
  before redistributing anything built from them.

## Outputs

None — input to the reverb bus at render time.
