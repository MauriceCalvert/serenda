# `fix_rpp_sample_paths` — repoint Sforzando sample paths in `.rpp` files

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
path** (e.g. `P:/VCSL-1.2.2-RC/Chordophones/Zithers/Harpsichord, Flemish - Full.sfz`).

Move a sample library — or check one out on a machine where the libraries live
somewhere else — and every affected render **silently loads nothing**: no error, no
sound, just an empty track. There is no other place the path is declared; fixing it
by hand is impractical because **the path is not plain text** in the `.rpp` (see
below). This tool is the reliable, repeatable, verifiable way to move it.

The concrete case it was built for: the `Recorder_CE` sample library used to sit
*inside the repo tree* (`src/publisher/Recorder_CE/`, 111 MB of FLAC). It was moved
out to `P:\Recorder_CE`, matching every other instrument (which already reference
`P:\`), and the four recorder `.rpp` were repointed with:

```bash
.venv/Scripts/python tools/fix_rpp_sample_paths.py \
    --from D:/projects/Barok/barok/source/serenda/src/publisher/Recorder_CE/ \
    --to   P:/Recorder_CE/ --write
```

## How it works

### Where the path hides

A Sforzando VST block in an `.rpp` stores its state as base64. Decoded, that is a
small REAPER frame wrapping a `CEGP` container whose payload is **zlib-compressed**
XML. The loaded patch lives in there as `<Slot id="0" name="…​.sfz" …>`. So the
path is: `base64` → REAPER frame → `CEGP` → `zlib` → XML attribute. A blind
text search of the `.rpp` finds nothing.

### The frame

After the standalone 45-byte VST-magic line, the decoded state chunk is
(little-endian):

```
[u32 A][u32 nProgram][u32 curProgram][u32 D] "CEGP" [u32 inflated_len] <zlib stream> <tail>
```

- `D` = size of the `CEGP` container = `4 ("CEGP") + 4 (inflated_len) + len(zlib)`
- `A` = `D + 8` (the two program `u32`s sit between `A` and `D`)

Only `A`, `D` and `inflated_len` scale with the payload. When the tool rewrites the
path it inflates the XML, substitutes the prefix, recompresses, and patches **only**
those three length fields by the exact delta — **every other byte is preserved
verbatim**, and the original trailing bytes are kept as-is.

### Safety guarantees

- **Selective** — only VST blocks whose state is a Sforzando `CEGP` chunk are
  touched. A native FX block (ReaVerb, ReaEQ in `reverb_bus.rpp`) is left alone.
- **Refuses the unfamiliar** — the frame invariants (`D == 8 + len(zlib)`,
  `A == D + 8`, exactly one `CEGP`) are asserted. Anything else **throws**, so an
  unexpected REAPER/Sforzando revision is refused rather than corrupted.
- **Verified before write** — every rewrite is re-decoded in memory and the
  resulting `.sfz` path is checked to equal the intended one *before* the file is
  written. A failed verification aborts.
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
    --from D:/.../Recorder_CE/ --to P:/Recorder_CE/ --write
```

`--from`/`--to` are prefix-anchored (not loose substrings) and must be paired. Add
`--check` to any run to also verify the resulting paths exist.
