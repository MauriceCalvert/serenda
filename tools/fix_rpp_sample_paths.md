# `fix_rpp_sample_paths` — repoint Sforzando sample paths in `.rpp` files

Use this tool when a sample library has moved and REAPER still points to the old path. Start with `--list` or `--check`. Preview any replacement before adding `--write`.

## What it is

A CLI that **audits and repoints the `.sfz` sample-library paths** baked into the
REAPER project files under `src/publisher/fx_sources/` — one `.rpp` per consort
instrument (recorders, viols, harpsichord, strings, …).

- Tool: [`tools/fix_rpp_sample_paths.py`](fix_rpp_sample_paths.py) — the thin CLI.
- Surgeon: [`src/publisher/rpp_sforzando.py`](../src/publisher/rpp_sforzando.py) — the public API (`repoint_file`).
- Codec: [`src/publisher/rpp_sforzando_cegp.py`](../src/publisher/rpp_sforzando_cegp.py) — the CEGP frame arithmetic.
- Tests: `tests/rpp_sforzando_test.py`.

## Why it exists

Each instrument is rendered by the **Sforzando** VST3 sampler hosted inside its
saved `.rpp`. Sforzando remembers *which* `.sfz` patch it loaded as an **absolute
path** (e.g. `P:/VCSL-1.2.2-RC/Chordophones/Zithers/Harpsichord, English - Normal (down to key 29).sfz`).

Move a sample library — or check one out on a machine where the libraries live
somewhere else — and every affected render **silently loads nothing**: no error, no
sound, just an empty track. There is no other place the path is declared; fixing it
by hand is impractical because **the path is not plain text** in the `.rpp` (see
below). This tool is the reliable, repeatable, verifiable way to move it.

A repoint rewrites **only the slot's `.sfz` path**. Every other saved Sforzando slot state
crosses over unchanged — the reference pitch (`globalTuning`), the polyphony (`poly`), the effect
slot, the switch memory (`sw_last`) — so the tool also moves a slot ACROSS patches, not only
across drives, and that is sanctioned practice: `harpsichord_lute.rpp` was repointed from
`harpsichord.rpp` (2026-09-16), `organ.rpp` from one organ patch to another (2026-09-21), and
`cello.rpp` from the VPO cello onto the generated Philharmonia patch (landed 2026-09-28). The
carried state is the new patch's to read: `cello.rpp` still holds the VPO slot's `sw_last=84`,
which is inert because it lies outside the Philharmonia patch's `sw_lokey`/`sw_hikey` 23-26 (the
2026-09-19 certificate probe sounded 480 pairs a band through exactly this state with no switch
sent). Check that for any cross-patch repoint: a saved switch INSIDE the new patch's switch range
would select that layer until a render sends a switch.

It was written for the `Recorder_CE` move (that library once sat inside the repo tree,
at `src/publisher/Recorder_CE/`), but **that move never went through it**: the four
recorder `.rpp` were re-authored in REAPER onto the VCSL recorders
(`P:/VCSL-1.2.2-RC/Aerophones/Edge-blown Aerophones/…`), and no `--write` output was
rendered until 2026-09-15. Its render proof is finding #0367 (see *Safety guarantees*).

## How it works

### Where the path hides

A Sforzando VST block in an `.rpp` stores its state as base64. Decoded, that is a
small REAPER frame wrapping a `CEGP` container whose payload is **zlib-compressed**
XML. The loaded patch lives in there as `<Slot id="0" name="…​.sfz" …>`. So the
path is: `base64` → REAPER frame → `CEGP` → `zlib` → XML attribute. A blind
text search of the `.rpp` finds nothing.

### The frame

A VST block's base64 lines are REAPER's three parts (all 29 VST blocks in the committed
fx_sources, VST3 and VST2 alike):

```
line 0   header: [u32 id][u32 magic][u32 n_in][n_in × u64 pin mask]
                 [u32 n_out][n_out × u64 pin mask][u32 STATE_LEN] …
lines    the plugin state — exactly STATE_LEN bytes, 128 base64 columns a line
last     the program trailer, on its own line
```

Sforzando's state is (little-endian):

```
[u32 A][u32 nProgram][u32 curProgram][u32 D] "CEGP" [u32 inflated_len] <zlib stream> <tail>
```

- `D` = size of the `CEGP` container = `4 ("CEGP") + 4 (inflated_len) + len(zlib)`
- `A` = `D + 8` (the two program `u32`s sit between `A` and `D`)

Only `A`, `D`, `inflated_len` and the header's `STATE_LEN` scale with the payload. When
the tool rewrites the path it inflates the XML, substitutes the prefix, recompresses, and
patches **only** those four length fields — **every other byte is preserved verbatim**,
the trailer line included. The recompressed stream never matches Sforzando's own bytes (no
zlib level, memLevel or strategy reproduces them, #0367), and it need not: a rewritten
state renders.

### Safety guarantees

- **Selective** — only VST blocks whose state is a Sforzando `CEGP` chunk are
  touched. A native FX block (ReaVerb, ReaEQ in `reverb_bus.rpp`) is left alone.
- **Refuses the unfamiliar** — the frame invariants (`D == 8 + len(zlib)`,
  `A == D + 8`, exactly one `CEGP`, and the header's `STATE_LEN` equal to the state
  lines' length) are asserted. Anything else **throws**, so an unexpected
  REAPER/Sforzando revision is refused rather than corrupted. `STATE_LEN` is checked
  on every read, so even `--list` refuses a frame it does not understand.
- **Verified before write** — every rewrite is re-decoded in memory and the
  resulting `.sfz` path is checked to equal the intended one *before* the file is
  written. A failed verification aborts.
- **Render-proven** — a `--write` relocation of the harpsichord's slot, rendered through
  `tools/reaper_render.py`, came out audible and in temperament (2026-09-15, #0367). The
  round-trip tests alone could never show that: they read the codec's output back
  through the codec.
- **Idempotent** — a prefix that no longer matches is a no-op; re-running is safe.
- **Dry-run by default** — nothing is written without `--write`.
- **LF output** — files are written LF-terminated, per the repo's `.gitattributes`.

## Usage

All modes default to scanning `src/publisher/fx_sources/*.rpp`; pass explicit paths
to narrow. Run with the checkout's own interpreter.

```bash
# Audit: list every Sforzando slot's current .sfz path
.venv/Scripts/python tools/fix_rpp_sample_paths.py --list

# Health check: verify every referenced .sfz exists on disk (exit 1 if any missing)
.venv/Scripts/python tools/fix_rpp_sample_paths.py --check

# Repoint a moved library — dry-run first, then apply
.venv/Scripts/python tools/fix_rpp_sample_paths.py --from OLD/PREFIX/ --to NEW/PREFIX/
.venv/Scripts/python tools/fix_rpp_sample_paths.py --from OLD/PREFIX/ --to NEW/PREFIX/ --write

# Several remaps at once (paired, order matters — first matching prefix wins)
.venv/Scripts/python tools/fix_rpp_sample_paths.py \
    --from P:/old-vcsl/ --to P:/VCSL-1.2.2-RC/ \
    --from D:/old-samples/ --to P:/samples/ --write
```

`--from`/`--to` are prefix-anchored (not loose substrings) and must be paired. Add
`--check` to any run to also verify the resulting paths exist.

**After a `--write`, re-certify every consort that uses a rewritten `.rpp`.** A temperament
certificate (`data/tuning/certificates/`, finding #0412) hashes the fx_source it was measured
through and the path of the patch it loads, so a repoint makes it stale and the render refuses,
naming `tools\certify_temperament.py --consort <consort>`.
