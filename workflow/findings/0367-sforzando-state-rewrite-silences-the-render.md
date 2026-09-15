---
id: 367
slug: sforzando-state-rewrite-silences-the-render
severity: medium
disposition: open
scope: publisher.rpp_sforzando_cegp
rules: [E007]
blocked_by: []
---

## Problem

Rewriting a Sforzando plugin state with `publisher.rpp_sforzando_cegp.rebuild_state` produces a
`.rpp` that **renders digital silence**. The codec's tests pass because they only check that a
rebuilt chunk round-trips through the same codec — never that Sforzando will load it — so the
surgeon looks bullet-proof and is not.

`tools/fix_rpp_sample_paths.py --write`, the documented way to relocate a sample library, goes
through this same rebuild. Run across `src/publisher/fx_sources/`, it would silently mute every
consort instrument, and it would look like a clean success.

No committed fx_source has ever carried a rebuilt state. All 21 still hold REAPER's own zlib
header `789c`, where a rebuild writes `78da` — including the four recorder `.rpp` whose
`Recorder_CE` relocation the tool's README gives as its worked example. That relocation was
evidently done another way, and the tool's `--write` output has never been rendered.

## Evidence (2026-09-14, invention C/1000, harpsichord, headless render)

| state of `harpsichord.rpp` | render |
|---|---|
| committed, REAPER-authored (`789c`) | 10.9 MB, audible |
| `scala=` path rewritten to another existing file, via `rebuild_state` | 18 KB, silent |
| `scala=` path rewritten at **identical byte length**, so the inflated payload keeps its length and only the recompressed stream differs | 18 KB, silent |
| operator re-saved the instrument in REAPER, the path changed by hand | audible |

In every rebuilt case the decoded XML was intact — the SFZ `<Slot>` path unchanged and existing,
the new `scala=` path read back correctly — so Sforzando is rejecting the rebuilt *chunk*, not
its content. Suspects, unverified: the compression level (`_ZLIB_LEVEL = 9` writes `78da`;
REAPER wrote `789c`), or a length or checksum the codec does not model.

## Repro

The byte-surgery code that exposed this was reverted (#0366); the defect lives in
`rebuild_state`. Run first, as the minimal case:
1. Decode `src/publisher/fx_sources/harpsichord.rpp` with `vst_blocks` / `decode_state` /
   `inflate`.
2. `rebuild_state(chunk, inflated)` with the **identical** inflated payload — a pure
   recompression — and splice it back with `encode_block`.
3. Render any `.human.mid` through it. Prediction: digital silence (`_normalize_flac` refuses).
   If it is audible instead, the content change rather than the recompression is the trigger.

Then test the compression-level suspect with `zlib.compress(..., 6)`.

## Why it matters

The next sample-library move will reach for `fix_rpp_sample_paths --write` because its README
says to. Until `rebuild_state` produces a state Sforzando loads — proven by a render, not by a
round-trip — that command should refuse to write.
