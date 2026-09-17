---
id: 0240
slug: reverb-ir-path-stale-after-import-root-collapse
severity: high
disposition: implemented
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

## Resolution

Landed in two commits. `@e0e7c62c` took **fix direction 2** -- the operator re-pointed the asset
in REAPER and re-saved it, on the ruling that REAPER writes its own chunk rather than a
hand-patched length-prefixed base64 field. That commit proved the falsifiable check this finding
asks for: on `canon_C_42`, reverb-on and `--no-reverb` were byte-identical before
(both `sha256 01bdd71f...`) and differ after (`2792e66b...` vs `01bdd71f...`).

This commit closes the two items that commit left open, plus the collateral.

### The hang is now a message (the half that mattered)

`src/publisher/reverb_ir.py` reads the IR path back OUT of ReaVerb's base64 VST state, and
`tools/reaper_render.py` asserts it exists **before** REAPER is invoked. A missing room was an
*infinite block* on a modal dialog no headless `-renderproject` can answer; it is now a refusal
naming the absent file, the bus that named it, and the two ways out (re-point in REAPER, or pass
`--no-reverb` deliberately). The resolved path is logged on every reverb render, so a dry render
can no longer look like a wet one in the log.

**Fix direction 3 was NOT taken, and deliberately.** Rewriting the chunk at render time would make
the asset location-independent, but it means this repo hand-writing a reverse-engineered binary
format -- the exact move the operator's 2026-08-01 ruling rejects, and a silent-corruption risk in
the same family as the defect itself. Reading is safe where writing is not: the read cannot damage
the asset, and it converts the failure mode from silent to loud, which is what the finding asks
for. The module says so in its docstring so the next reader does not re-litigate it.

### Reject fixtures (E007)

`tests/reverb_ir_test.py`, 9 checks. The one this finding names is
`check_a_missing_impulse_response_is_refused_before_reaper`. Four more refuse chunk shapes that
would otherwise yield a plausible-but-wrong path: no `FILELDR` block at all (an empty convolution,
i.e. a dry render reporting success), a length prefix that disagrees with the path it precedes
(**the signature of a hand-patched chunk** -- which is how fix direction 1 would fail), two ReaVerb
instances, and an unterminated `<VST>` block.

The committed bus is checked for SHAPE, not for its absolute path existing: that path is
machine-specific by design (`reaper.yaml` S3.1), so asserting it in the suite would bind the tests
to one machine. What IS asserted repo-relatively is that the IR the chunk names is committed under
`fx_sources/ir/` -- otherwise a fresh clone has nothing to re-point the bus at.

### Collateral: the runbook flag

`workflow/runbook.md` S3/S5 gave `--ensemble harpsichord`; the argument is `--consort`. Both
occurrences fixed, so every runbook render command as written now runs.

### Collateral found while fixing it: `render_verb` was renamed and only half reverted

`tests/reaper_render_test.py:203` asserted `ReaperHost.render_figure`, which has never existed --
a **red test on master**, and it failed the moment this finding's gate ran. [[0185]] lists
`render_verb` under "what was deliberately NOT renamed" (it is the REAPER command `-renderproject`,
an English verb, not a grammar figure) and records the sweep being reverted; the revert reached
`reaper_host.py`, `reaper.yaml` and `reaper_render.py` but missed the test and two docs
(`render_mix.md:154`, `render_mix_model.md:82`). All three corrected here -- same vocabulary sweep,
same missed corner, same commit.

### What this does not do

The five dry FLACs from 2026-08-01 still need re-rendering; that is an audition action, not a code
one. And the embedded path remains absolute, so a future move of `fx_sources/` breaks the room
again -- the difference is that it now breaks LOUDLY, at the first render, naming the file.

## Superseded (2026-09-17, #0470): the render points the bus at the repo's IR

It broke again when the checkout moved to `D:\projects\serenda`, exactly as "What this does not do" above
predicted. The operator then ruled for fix direction 3 ("make it absolutely robust"), superseding the
2026-08-01 read-only ruling: `publisher.reverb_ir.render_bus_text` takes the IR's file name from the chunk,
finds it in `fx_sources/ir/` beside the bus, and rewrites only the path and its length fields in the
rendered copy, reading the rewrite back before use. The committed bus is never rewritten, and a move no
longer breaks the room.
