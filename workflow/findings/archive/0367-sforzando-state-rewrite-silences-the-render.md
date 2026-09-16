---
id: 367
slug: sforzando-state-rewrite-silences-the-render
severity: medium
disposition: implemented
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

## Resolution (2026-09-15)

**The premise was wrong: a `rebuild_state` state renders.** One real frame defect was found
and fixed on the way.

Renders, invention C/1000 `.human.mid`, harpsichord, headless `--template` path (a route since
deleted, #0412), temp copies only (no committed fx_source touched):

| state | render |
|---|---|
| R1 — pure recompression through the codec as it was (`78da`, header state length left stale, +2 bytes) | audible, −25.3 LUFS-I |
| R2 — R1 with only the header state length corrected | audible, same |
| R3 — `fix_rpp_sample_paths --write`, fixed codec, slot relocated to a longer path to the same `.sfz` | audible; temperament gate: 1.26 ¢ RMS from WIII against 4.12 ¢ from equal |
| R4 — `scala=` rewritten to the existing `src/publisher/werck3.scl` (this finding's repro), fixed codec | audible; same reading |

R1 was predicted silent and was not — a hard stop, answered by reading instead of rendering.
**The silent renders above came from the #0366 session's render-time repoint** inside
`reaper_render`, its own uncommitted splice, since reverted and unrecoverable. No
`rebuild_state` + `encode_block` file was ever rendered then. So the "rejects the rebuilt
chunk, not its content" inference was never tested, and R1 refutes it: neither the
compression level nor the recompressed bytes are rejected.

**The defect: a length the frame model missed.** REAPER's VST header line — the codec's
"magic line0", kept verbatim — declares the state's byte length. It equalled the state lines'
length in all 29 VST blocks of the committed fx_sources (VST3 and VST2). The codec changed the
state's length without updating it, and folded the program trailer line into the state. REAPER
tolerated the 2-byte mismatch (R1), but the codec was writing a frame REAPER never writes.
Fixed in `rpp_sforzando_cegp`: `decode_block` splits header / state / trailer and refuses a
header that misdeclares its state; `encode_block` writes the true length in REAPER's line
layout. Must-reject fixture: `check_rejects_a_header_that_misdeclares_its_state`. Every
committed fx_source is read and relocated under the asserts
(`check_committed_fx_sources_read_and_rewrite_under_the_frame`).

**The proposed byte-identity unit test cannot exist.** No zlib level (−1..9) × memLevel (1..9)
× strategy (0..4) — 1485 combinations over three instruments — reproduces Sforzando's saved
deflate stream; the closest is 2–3 bytes off. A rebuilt stream always differs, and R1–R4 show
it need not match.

`fix_rpp_sample_paths --write` therefore does not refuse; R3 is its render proof. Its README's
`Recorder_CE` example was false history — the four recorder `.rpp` load VCSL recorders,
re-authored in REAPER — and is corrected, with `publisher/_readme.md` §4 now pointing a
library move at the tool.
