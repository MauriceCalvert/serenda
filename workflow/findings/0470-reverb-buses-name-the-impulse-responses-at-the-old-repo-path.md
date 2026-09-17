---
id: 470
slug: reverb-buses-name-the-impulse-responses-at-the-old-repo-path
severity: high
disposition: open
scope: src/publisher/fx_sources/reverb_bus.rpp, src/publisher/fx_sources/reverb_bus_organ.rpp, publisher.reverb_ir
rules: [L021]
blocked_by: []
---

# Every reverb render refuses: both reverb buses name their impulse response at the repo's old location

## Problem

The two reverb bus projects hold ReaVerb's impulse response as an absolute path inside the plugin's base64
state. They still name the checkout's former location:

```
D:\projects\Barok\barok\source\serenda\src\publisher\fx_sources\ir\st_margarets_ncem_r17_w.wav
```

The repo now lives at `D:\projects\serenda`, where the same files are committed
(`src/publisher/fx_sources/ir/st_margarets_ncem_r17_w.wav`, `lady_chapel_stalbans_a_w.wav`). So
`publisher.reverb_ir.assert_impulse_response_present` refuses every render that uses reverb, before REAPER
runs. That is the default: `compose --render` and `reaper_render.py` without `--no-reverb`. The refusal is
correct: a missing IR would hang a headless render on a modal dialog, or render dry and report success.

Until #0469 the old per-note bend path refused the duetto earlier in `main`, so this check was not
reached there. Whether other consorts' reverb renders already failed on this machine since the move has not
been checked.

## Evidence

2026-09-17, branch `s/temperament-in-patch`:

```
.venv\Scripts\python.exe tools\reaper_render.py --mid d:\downloads\serenda\duetto\duetto_G_1.human.mid --consort harpsichord --allow-flat-dynamics --out d:\downloads\serenda\duetto\duetto_G_1.flac
```

The command stops with "the reverb bus ...\reverb_bus.rpp names an impulse response that is not there:
D:\projects\Barok\barok\source\serenda\...\st_margarets_ncem_r17_w.wav". With `--no-reverb` the same render
completes.

## Why its own session

The IR path is baked into opaque ReaVerb state. There are two ways to repoint it:
- by hand in REAPER (open each bus, point ReaVerb at the IR, re-save), as `reverb_setup.md` describes;
- with a codec like `publisher.rpp_sforzando`, which repoints Sforzando paths but does not read ReaVerb
  state.

A repo-relative resolution of the IR would also stop the next move breaking it. Which to do is the
operator's call, and it needs a reverb render confirmed by ear.
