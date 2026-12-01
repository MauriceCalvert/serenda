# data/anticopy/

These hand-read landmarks let the comparison tool line up a composed passage with its source. Each record names the role, bars, pitch and key of a tonic, dominant, pedal or departure in the source. The cello-prelude passage design records how those comparisons were used.

## `landmarks.yaml` — where each source sounds its landmarks

One row per (source, role, bars, pitch, key): a pedal, a pin or a departure bass of a source movement, in the frame
role it plays there. The gate REPORTS (never refuses) every passage of a composed piece that sounds the **same absolute
pitch**, open or stopped, in the **same local function** (the same pitch over the same tonic, mode-free, so a parallel
key matches) in the **same role class** as a row. One hit is (our role, our bars, source, source bars), every row of one
source joined. A registered piece's report must equal its committed landmark list (§7.13; hard stop 5).

| Key | Value |
|---|---|
| `source` | the movement, `BWV <number>/<movement>`, read by catalogue triple |
| `role` | `tonic` (the tonic pedal of a statement or a return), `departure` (the bass of the departure's applied dominant, its first bar), `region` (a pedal or pin inside a key region, home or away), `dominant` (a V pedal in the home key; a one-bar event counts, so BWV 1010/1's bar-81 trill is one) |
| `bars` | `[first, last]`, 1-based, in today's `canonical.db` numbering |
| `pitch` | as it sounds, sharp-spelt (`D#2`, not `Eb2`: the internal spelling, CLAUDE.md) |
| `key` | the key in force, spelt as `tools/research/mine_cello_prelude_arc.py`'s `_HAND_KEYS` spells it (`D# major`) |
| `from` | where the row was read; required, so no row is unsourced |

Our side maps the frame's roles onto the classes: statement and arrival → `tonic`, the first bar of M1 and of C2's
later middle keys M3 and M4 → `departure` (each enters its key on its own V over a free bass), home and M2 →
`region`, the approach with the summit (the trace's V pedal) → `dominant`. The class, not the role, decides the
landmark's bars (`anticopy_landmarks.placed_roles`).

**How it was read** (hand-read, ONE READER, the cello rewrite's design pass of 2026-09-25): every tonic pedal,
dominant pedal, departure dominant and region pedal of BWV 1007/1–1012/1 in slice B of the cello study
(`B_cello_corpus.md` §1's frame table, §2a's segmentation — the STOPPED pins and pedals included, e.g. 1012/1 22–29 on
E3, which §5a's open-string column missed, §10.1 fix 5 — and §5a's landmark list), each pitch checked against the
study's bar dumps of today's corpus. A departure's pitch is the bass §1's slash chord names (`C7/E` → E3), as it sounds
on that bar's downbeat. Keys: tonic and dominant rows are in the home key by definition; a departure row is in the
region its dominant enters; a region row takes `_HAND_KEYS` where it reads the bars, else the hand region the
passage opens or continues (each such row says which), and 1011/1's fugue, which has no key reading, the home key.

**Not in the table:** BWV 1006/1 and the violin idiom movements (1001/4, 1002/2, 1002/4, 1003/4, 1005/4) — slice B
reads the cello preludes only. The CLI names every source of a slice that has no row, so a report is never silently
partial.
