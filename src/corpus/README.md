# src/corpus/ — self-contained gesture-extraction workspace

**Rule (load-bearing).** Everything this prototype needs is copied *into*
this folder. **Nothing here points outside
`D:\projects\serenda`.** All code, corpus, schemas, and
rationale that originally lived in sibling trees (`barok/source/*`,
`BarokV4/source/diatonic`, `barok/db`, `Barok/Design`) has been vendored
below. If you add a dependency, copy it in — do not reference an external
path.

## Layout

```
src/corpus/
├── gesture_design.md        # the build design (start here)
├── README.md                # this file
├── .gitignore               # excludes the 1.1GB corpus DBs + bytecode
│   (the vendored tree moved to ../src/vendor/barok/, imported as vendor.barok.*)
│   ├── datalayer/           # barok CURRENT: db, piece, note, meta, track, chord, basemodel, …
│   ├── utility/             # barok CURRENT: motif, statistic, melody, transposer, quantise, constants, …
│   └── diatonic/            # BarokV4 ARCHIVED, lifted on top (cache/ stripped — was 65M of pickles)
│       ├── analysis/        # siatec, vocabulary, extractor, segmentation, sequitur
│       ├── core/            # key (pitch_to_scale_degree), note, pattern
│       ├── data/            # corpus, diatonicpiece, midi
│       └── utils/           # accidentals  (+ config.py)
├── corpus/                  # gitignored binaries
│   ├── barok.sql            # schema reference
│   ├── bach.db              # the mining corpus (1,883 pieces)
│   ├── scarlatti.db         # CANONICAL schema: 69 DCML expert-annotated sonatas (dcml_programme.md S7)
│   └── handel / vivaldi / telemann / purcell / pachelbel / corelli / rameau .db
│                            # Baroque baseline (Bach's contemporaries; Handel..Rameau
│                            # lifted from all.db via tools/build_baroque.py)
└── vocab/                   # the MINED per-composer head pools (the LIVE vocabulary, 2026-06-29)
    └── {bach,handel,telemann,shared}_gestures.yaml
                             # best-50 4-6-note heads per composer, deduped + variety-filtered,
                             # full provenance (count, mode/key habitat, occurrences). Contours
                             # shared by 2+ composers live in shared_gestures.yaml. The
                             # hand-authored head_src/corpus/tail_cells/kadenz_formulas are RETIRED.
reference/                   # rationale (read-only): gesture_extraction.md (the spec),
                             # subject_gestures.md, diatonic_design.md, whyGPTFailsAtMusic.md
```

## Import root

Both barok and BarokV4 root their imports at `source.*` (e.g.
`from source.datalayer.db import open_database`,
`from source.diatonic.analysis.siatec import SIATEC`). They are merged here
under one `source/` so a single `PYTHONPATH=src` resolves all three
sub-packages. `db.py` is byte-identical between the two trees — same
lineage — so the merge is safe at the datalayer boundary.

## Known adaptation gap (from the spec, §3)

`diatonic` was written against an **older** datalayer/utility. Lifting it
onto the **current** `Note`/`Piece` is part of the build, not the gather.
Expect drift at the seams the spec flags — e.g. `diatonic` imports
`source.utility.melody.extract_melody`, but the current `melody.py` exposes
`class Melody` / `MelodyILPConfig`. Adapt at the call site; do not fix
downstream (D008).

## Corpus note

`all.db` (3.1GB, "all composers minus Bach" cheap-pool baseline) was **not**
copied — the four per-composer baseline DBs already supply the
distinctiveness denominator (and per-composer is finer; see spec §8). If
the pooled baseline is wanted later, copy `all.db` from
`D:\projects\Barok\barok\db`.

## Source of each vendored item

| Here | Copied from |
|---|---|
| `source/datalayer`, `source/utility` | `D:\projects\Barok\barok\source\{datalayer,utility}` |
| `../src/vendor/barok/diatonic` | `D:\projects\Barok\BarokV4\source\diatonic` (minus `cache/`; same divergence) |
| `corpus/*.db`, `corpus/barok.sql` | `D:\projects\Barok\barok\db` |
| `vocab/{bach,handel,telemann,shared}_gestures.yaml` | mined here 2026-06-29 (build_baroque.py + the head miner) |
| `reference/gesture_extraction.md` | `serenda/docs/archive` (archived 2026-08-13) |
| `reference/subject_gestures.md` | `serenda/docs/Tier3_Design` |
| `reference/diatonic_design.md`, `whyGPTFailsAtMusic.md` | `D:\projects\Barok\Design` |
