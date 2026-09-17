---
id: 470
slug: reverb-buses-name-the-impulse-responses-at-the-old-repo-path
severity: high
disposition: implemented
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

## Resolution (2026-09-17, branch `s/reverb-ir-path`)

**The operator's choice: option 3**, "make it absolutely robust". It supersedes the 2026-08-01 read-only
ruling (#0240), which had predicted exactly this breakage on the next move.

**Built** (`publisher.reverb_ir`):
- **Read and rewrite share one parse.** It uses REAPER's VST frame (`rpp_sforzando_cegp.decode_block` /
  `encode_block`, the Sforzando codec's frame code). ReaVerb's state is `[40 bytes of parameters]
  "FILELDR\0" [u32 len] [u32 kind] path "\0"`, measured on both committed buses. The parse refuses any
  other shape: no or two FILELDR, a length that disagrees with the path, bytes after the path, a non-ASCII
  path, two ReaVerbs, or a header state length that disagrees with the state.
- **`with_impulse_response`** changes only the path, its FILELDR length and the header's state length. It
  reads the rewrite back, with parameters, kind and trailer compared byte for byte, before returning it.
- **`render_bus_text`** is what `tools/reaper_render.py` now uses. It takes only the IR's FILE NAME from the
  committed chunk, requires that file in `fx_sources/ir/` beside the bus, and returns the bus text pointed
  at its absolute path on this machine. The committed `.rpp` is never rewritten, so a moved or re-cloned
  checkout needs no step.
- **Before REAPER runs**, `assert_impulse_response_present` reads the IR back out of the generated project
  and refuses if it is not on disk.

**Tests** (`tests/reverb_ir_test.py`, 17):
- Every refusal above has a must-reject fixture.
- A rewrite to a shorter and a longer path keeps every other byte and every line outside the block.
- A rewrite to the same path is the identity.
- A bus naming a vanished `D:\projects\Barok\...` path resolves to the `ir/` beside it, and the committed
  bus is left untouched.
- Both committed buses resolve to this checkout's IRs: a machine-independent check the suite could not
  make before.

**Confirmed:**
- duetto seed 1 renders with reverb through `harpsichord`. The log and the generated project name
  `...\fx_sources\ir\st_margarets_ncem_r17_w.wav` in this checkout.
- Against the dry render of the same `.human.mid`, the wet FLAC differs by 34 % RMS, and its last 2.5 s
  carry twice the energy (the room's tail). The reverb reaches the audio.
- The same piece through `organ` renders with `lady_chapel_stalbans_a_w.wav` (room `organ`).
