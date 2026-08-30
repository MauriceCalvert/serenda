# DCP subject library — the subject-generator (sg) pipeline

This directory is the **committed source of every subject** the compose pipeline draws
(`DcpSubjectSource`). It is produced entirely by the three-stage sg pipeline below; nothing
here is hand-authored. A subject is key/mode-free invertible double counterpoint tied to a
**frame** (metre · bars · harmonic rhythm · voice count); each frame keeps its own subfolder.

## Layout — one subfolder per frame

```
<metre>_<bars>bar_<harmonic_rhythm>_<N>v/
    subject_prizes.yaml     curated view: the --manifest-limit best-ranked subjects + the
                            full prize span. COMPOSE reads this; browsably small.
    subject_all.yaml        complete view: EVERY admitted survivor, uncapped. The layered
                            CS2 sweep reads this; large (tens of MB). Absent on 3v frames
                            (nothing layers onto them) and on any pre-split library.
    _readme.csv             one row per prize, the browsable index.
    provenance.json         git rev + sweep tallies of the run that produced the frame.
    prize_<key>_<seed>_<NN>.{mid,note,pdf,yaml}    rendered prize demos.
    subject_<key>_<seed>_<NN>.{…}                  rendered non-prize demos (top --demos).
```

The voice count is **always** suffixed, so 2-voice and 3-voice frames are symmetric and
self-labelling:

- `4-4_1bar_bar_2v/`  — the 2-voice invention frame (subject + CS1).
- `4-4_1bar_bar_3v/`  — the 3-voice sinfonia frame (subject + CS1 + CS2), design S8.
- `4-4_2bar_bar_2v/`  — the 2-bar invention frame.

`cs2_reference/` is a hand-kept reference, not a swept frame.

## The two manifests — why the split

`subject_dcp_layered` (the CS2 sweep) lays a third line onto **every octave-invertible
survivor**, so it must see the complete set, not a curated top. The curated
`subject_prizes.yaml` starves it (only `--manifest-limit` rows). So a sweep writes **both**:
the curated file for compose/browsing, and `subject_all.yaml` — the uncapped complete set —
for the layerer. `--manifest-limit` governs **only** the curated file; `subject_all.yaml` is
always complete.

## The pipeline — search → (finalize) → promote

Run everything with the checkout's own venv python. All commands are PowerShell, from the
worktree/checkout root.

### 1 · search — `tools\dcp_subject_search.py`

Exhaustively sweeps a frame, certifies invertibility, ranks, and writes the two manifests +
demos into a scratch `--out` folder.

**2-voice invention frame** (the S+CS1 library — exhaustive over harmonic skeletons):
```
.venv\Scripts\python.exe tools\dcp_subject_search.py --skeletons --length-bars 1 --harmonic-rhythm bar --metre 4/4 --mode both --workers 6 --out output\subjects_dcp\4-4_1bar_bar_2v
```

**3-voice sinfonia frame** (layers CS2 onto the committed 2-voice frame — reads its
`subject_all.yaml`; the 2-voice sibling must be swept + promoted first):
```
.venv\Scripts\python.exe tools\dcp_subject_search.py --voices 3 --length-bars 1 --harmonic-rhythm bar --metre 4/4 --mode both --workers 6 --out output\subjects_dcp\4-4_1bar_bar_3v
```

Add `--max-units 20` for a quick sanity slice before the full run.

### 2 · finalize (only after a killed run) — `tools\dcp_finalize_manifest.py`

A run killed before its final stage leaves `subject_prizes.yaml` with unrendered prize stems
and no demos. This renders the prize demos and stamps their stems, from the manifest alone —
no re-solve. (It completes the curated file only; `subject_all.yaml` needs a completed run.)
```
.venv\Scripts\python.exe tools\dcp_finalize_manifest.py output\subjects_dcp\4-4_1bar_bar_2v
```

### 3 · promote — `tools\dcp_promote_subjects.py`

Copies both manifests + the demos + a provenance stamp verbatim from the scratch `--src` into
the committed library here, keyed by each manifest's frame header. `--src` is the **parent**
of the frame folder(s).
```
.venv\Scripts\python.exe tools\dcp_promote_subjects.py --src output\subjects_dcp
```

### Re-render one row — `tools\dcp_render_entry.py`

Every manifest row is a lossless render source (pitch levels + skeleton + frame header), so any
row rebuilds its demo family without re-solving:
```
.venv\Scripts\python.exe tools\dcp_render_entry.py data\counterpoint\subjects\4-4_1bar_bar_2v\subject_prizes.yaml --stem prize_C_1000_00
```

## The knobs — each controls exactly one thing

| flag | controls |
|---|---|
| `--max-units` | how much of the sweep space actually runs (cost / coverage; `0` = all) |
| `--manifest-limit` | size of the **curated** `subject_prizes.yaml` only (`0` = all; default 500). Never affects `subject_all.yaml` or the layerer |
| `--demos` | how many top-ranked survivors are **rendered** as demo files (every prize is rendered on top regardless). Affects neither manifest |
| `--per-mode-limit` | solver draw budget per invertibility mode per unit (coverage depth) |
| `--voices` | `2` = fresh S+CS1 sweep; `3` = layer CS2 onto the committed 2-voice frame |
| `--skeletons` | exhaustive: one unit per enumerated harmonic skeleton (vs `--seeds` sampling) |

A **prize** is a survivor invertible at BOTH the tenth and twelfth AND strettable; the rarest
find, always rendered and listed regardless of the curated cap.
