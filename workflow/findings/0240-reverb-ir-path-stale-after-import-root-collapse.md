---
id: 0240
slug: reverb-ir-path-stale-after-import-root-collapse
severity: high
disposition: open
scope: src/publisher/fx_sources/reverb_bus.rpp, tools/reaper_render.py, workflow/runbook.md
rules: [D003, A007]
blocked_by: []
---

# The reverb IR path never followed `publisher/` under `src/`, so every render is silently DRY — and a headless render HANGS on a modal

## Repro

```bash
python tools/reaper_render.py --mid <any>.human.mid --consort harpsichord \
    --allow-flat-dynamics --out X.flac          # reverb defaults ON
python tools/reaper_render.py --mid <any>.human.mid --consort harpsichord \
    --allow-flat-dynamics --no-reverb --out X_DRY.flac
```

> **The two outputs are BYTE-IDENTICAL.** `canon_C_42`: both 5,976,117 bytes,
> both `sha256 01bdd71f7f622b0681d2ad91ca09b59d…`.

Reverb defaults ON (runbook §3, and the operator's audition condition is "Werckmeister III,
A4=415, harpsichord, reverb on"), so **every audition FLAC rendered since the import-root
collapse has been dry** while reporting success.

## Root cause

The import-root collapse (@c42e7ed) moved `publisher/` to `src/publisher/`. `reaper.yaml`
followed — it correctly names `src/publisher/fx_sources/reverb_bus.rpp`. What did **not**
follow is the absolute IR path embedded in that project's ReaVerb VST state, which is
base64 inside the `<VST "VST: ReaVerb (Cockos)" …>` chunk and so invisible to a text grep
for the filename:

```
D:\projects\Barok\barok\source\serenda\publisher\fx_sources\ir\st_margarets_ncem_r17_w.wav
```

The file is now at `src\publisher\fx_sources\ir\st_margarets_ncem_r17_w.wav`. The stale path is
copied verbatim into every generated `.rpp`.

`docs/Tier5_Guides/reverb_setup.md:122` already documents the NEW location, so the doc and the
committed asset disagree — the doc is right and the asset is stale.

## Why HIGH — it fails INTERACTIVELY, not loudly

REAPER cannot find the IR and opens a **modal "Replace missing file…" dialog**. Under
`-renderproject` (headless) there is no one to answer it, so the render **blocks forever**
rather than failing. Observed 2026-08-01: the first render of a five-piece batch sat on that
dialog until the process was killed by hand.

Worse is what happens next: once the missing file is dismissed/ignored, REAPER renders on with
the convolution offline, the tool reports `INFO rendered …` plus a normal makeup-gain line, and
the FLAC is dry. **There is no failure signal anywhere in the log.** The dynamics guard
(`--allow-flat-dynamics`) does not cover this, and nothing else checks that the reverb bus is
live.

So the defect has two independent faces: an automated render hangs, and a render that gets past
the dialog is silently wrong.

## Fix direction (operator's call — it edits a COMMITTED asset)

The path is absolute and machine-specific by design (`reaper.yaml` header says so), so the
options are not equivalent:

1. **Re-point the embedded path** in `src/publisher/fx_sources/reverb_bus.rpp`. The path sits in
   a length-prefixed field inside the base64 VST chunk, so the byte length must be updated with
   it — not a text substitution. Smallest change; keeps the existing design.
2. **Rebuild the reverb bus in REAPER** against the current location and re-commit it. Safest
   (REAPER writes the chunk), but manual and not reproducible from the repo.
3. **Resolve the IR at render time** in `reaper_render.py`, rewriting the chunk as the bus is
   copied — makes the asset location-independent and immune to the next move, at the cost of
   the renderer knowing about ReaVerb's chunk format.

Whichever is chosen, the reverb bus must FAIL LOUDLY when its IR is missing rather than
reaching REAPER: `reaper_render` should assert the IR file exists before invoking REAPER, which
converts an infinite hang into a message naming the missing path.

## Reject fixture (E007)

A render whose reverb IR is absent must raise before REAPER is invoked, with a message naming
the path. And a reverb-on render must NOT be byte-identical to the same piece rendered
`--no-reverb` — that equality is exactly the bug and makes a falsifiable check.

## Collateral: the runbook is wrong about the flag

`workflow/runbook.md` §3/§5 give `--ensemble harpsichord`. The argument is **`--consort`**
(`reaper_render.py --help`; the genre YAMLs say `consort:` too). `--ensemble` is rejected with
`unrecognized arguments`, so every runbook render command as written fails. Same vocabulary
rename, same missed sweep. Fix in the same commit.

## Renumbered on integration

Filed as 0235; renumbered to 0240 when merging to master, because `s/ornament-collapse` had already landed a different finding on that id (CLAUDE.md: ids may collide across parallel branches and the integrator renumbers). Commit messages on this branch predate the renumber and still name the old id.

## Provenance

Found 2026-08-01 rendering the canon (#0136) and `prelude_fortspinnung` audition set. All five
FLACs produced that day are dry and must be re-rendered once this is fixed.
