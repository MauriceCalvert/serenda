# corpus / sources / bach — the committed source of BWV 1001–1012

> **Since 2026-11-29 the MIDI here is gitignored** (the repository is published to GitHub and these are third-party files). They stay on disk in the main checkout. "Committed" below names this source root (`--committed`), not git tracking.

The six works for solo violin (BWV 1001–1006, 31 movements) and the six cello suites (BWV
1007–1012, 42 movements) as **committed, verified MIDI**: one file per movement, 73 in all, plus
`_manifest.yaml`, which records every one. Operator rulings 2026-09-23; the specification is
`docs/Tier3_Design/violin_prelude.md` §5 (Stage 0).

**Never edit a file here by hand.** Everything in this folder except this readme is written by

```
.venv\Scripts\python.exe tools\corpus\solo_strings_commit.py
```

from the commit table `tools/corpus/solo_strings_commit.yaml` and the played sources it names.
To change a note, change the table and re-run; the tool is deterministic (same table and
sources, same bytes) and refuses a `.mid` here that the table does not name.

## What the build reads, and when

This folder is the build's **source of truth** for BWV 1001–1012 (operator ruling 2026-09-23):
`build_canonical.cmd` reads it as its second source root (`--committed`), and the E: copies of
these works leave the roster (`source_exclusions.yaml`, reason `superseded_by_committed`; the
manifest's `supersedes` list names each file and sha, plus the whole-sonata NoteWorthy
sequencing of BWV 1001 — the two lists must agree name for name). A file here is stored in
`tFile.path` as `<repo>/corpus/sources/bach/<name>`, never as an absolute path, and resolved
against the checkout running the build (`src/corpus/tools/canonical/source_roots.py`), so a DB
built in a worktree is current in the main checkout while the bytes here agree. `_manifest.yaml`
is a fingerprinted build input, hashed as git stores it (every CRLF read as LF, so the line
endings a checkout writes cannot move it): re-writing its content, or any file here, plans a
rebuild. Certify invariant 19 (`certify_sources.py`) holds the corpus to the manifest — one
`tFile` per movement from this folder at the manifest's sha, its bars, metre, key and note
count, ONE actuator (the merge ruling) naming the manifest's instrument or none (1011, 1012), no
fold leaving a repeat, and no copy of a claimed work from another root (violin_prelude.md
§5.4–5.5).

## The files

- **Names** — `bwvNNNN_OO.mid`, the form `source_names` parses to (BWV, NNNN, ordinal OO); the
  folder is FLAT because the build's roster is a flat listing and a file's identity is its name.
- **Format** — MIDI type 1 at the source's ppq (480 violin, 384 cello). Track 0: the name
  `BWV.NNNN/O <Title>` (`plan_titles`' auditable form), a provenance text event, the time and key
  signatures, the opening tempo (playback only; the build drops tempo). No markers — the build
  reads a marker as a movement boundary. Track 1: the ONE actuator — every note on channel 0,
  with GM program 40 (violin) or 42 (cello), and **no program at all for 1011 and 1012**, which
  are flagged instrument-free (scordatura; five strings): no instrument row, so no
  instrument-specific miner reads them.
- **Bars** — bar 1 is padded: an upbeat of p quarters starts p quarters before bar 2, so the
  build's origin is tick 0. The time signature at tick 0 is the NOTATED metre; alla-breve
  movements are 2/2 (1001/2, 1002/2, 1002/7, 1002/8, 1003/4, 1005/2, 1006/3).
- **Repeats** — written-out repeats are FOLDED: the second pass is dropped and the manifest's
  fold map (`fold.sections`: committed start, lag, and the second pass's gate and velocity
  differences) unfolds the file to the played source note for note. Stay as played: the
  movements with voltas (1002/1, 1002/5, 1002/6, 1003/3, 1004/3 — the schema has no volta),
  1005/2 (its written-out reprise is Bach's text), 1004/5 (varied restatements), 1006/3 beyond its
  refrain (the rondeau returns are text), and the preludes.
- **Velocities and gates** are what the sequencer wrote: echo layers and gate times are
  recorded, never mined.

## What was done to the played sources

- **Violin** — the NBA (VI/1, the critical edition from the autograph P 967) is the authority.
  Where it reads with the comparator edition or gives its own reading, the MIDI is repaired to
  it; where it reads with the MIDI, the MIDI stands and the manifest says so
  (`kept_readings`). Two added performance layers are deleted (1001/2 and 1004/5, track 5 —
  keeping 1004/5 bar 89 beat 1, which is Bach's written-out model). Over-filled dotted figures
  keep the MIDI's reading (policy P1). P1 does not govern a printed triplet: 1001/1 bar 21 is
  repaired to the NBA's dotted 16th + 64th-note triplet (operator ruling 2026-09-23). Every
  repair names the notes it expects, so a repair the source does not match is refused.
- **Cello** — re-split from the whole-suite files by `cello_suite_split.yaml` (#0461, #0474),
  with the 1007/2 B1 seam removed. Its comparator is the DCML score (bach_solo, edition unnamed:
  a witness, never the authority -- ruling R2, `docs/Tier3_Design/dcml/dcml_programme.md` S5), which
  decided the 52 bars left open: a reading DCML shares with the older independent sequence repairs
  the split (1007/1, 1007/2's upbeat, 1007/4-7), one it shares with the split closes the item, and a
  trill the sequencer plays out is reduced to DCML's written notes. Where DCML alone reads
  otherwise (151 bars) the cello text stands, and the manifest lists those bars as expected.
- **Merge** — each movement's streams are one actuator: a unison the text writes in two voices
  sounds once (recorded), a same-pitch overlap is cut at the later onset (recorded).
- **Ornaments** — the files hold the written notes; the ornaments the text prints are
  `ornaments.marks` in the manifest, over principal notes the file holds (`witness: NBA` where
  an NBA reader confirmed the sign; `witness: DCML` on the cello). The cello's played-out trills
  are reduced to the DCML score's written notes; no violin source plays an ornament out.
- **Witnesses** — a second witness (an independent sequencing, a Bach arrangement; policy P3) is
  cited by catalogue triple and its file name under `E:\Music\midi\Bach`, never by a stored
  movement id: every build renumbers the ids.

## Validation

```
.venv\Scripts\python.exe tools\corpus\solo_strings_commit_check.py --db <canonical.db> --comparator d:\downloads\serenda\sources\comparator\bach-violin\scores --dcml d:\downloads\DCML\bach_solo-main
```

re-runs the Stage 0 audit on every committed file: the sha matches the manifest, the fold map
unfolds it to the played source, no note changed at a tick no repair names, and the comparator
edition disagrees exactly where the manifest's `expected_disagreements` say (the MIDI readings
the NBA backs), apart from ornament signs and two-voice unisons. The tests are
`tests/corpus_solo_strings_commit_test.py` and `tests/corpus_solo_strings_audit_test.py`; the
audit test's real-data fixtures read the PLAYED sources the commit table names (no corpus DB
holds them now), sha-checked, on their own bar grids (`tools/corpus/solo_strings_file_facts.py`,
the override the validator above shares). The checks that read the comparator skip, saying why,
unless **`SERENDA_COMPARATOR`** names its scores root (below); a played source missing from
this machine skips naming its path.

## The evidence (outside the repository)

The audit's evidence lives in **`d:\downloads\serenda\sources\`** on the operator's machine and is
never committed — the NBA scans are copyrighted, and none of it is an input to the build:

- the **NBA VI/1** volumes (`IMSLP4972*-...bachNBAVI,1....pdf`, one per work) and the autograph
  **P 967** (and P 269) facsimiles, as downloaded;
- the rendered NBA page images the readers worked from, one folder per volume and reader —
  `nba1001\`, `nba1002_B\`, `nba1002_readerA\`, `nba1003_A\`, `nba1003_B\`, `nba1004_B\`,
  `nba1005_A\`, `nba1005_B\`, `nba1006_A\`, `nba1006_B\` (`pageNNN.png`, plus crops) — and
  **`render_pdf.ps1`**, which renders them with Windows' own PDF engine, no third-party tools:
  `powershell -File d:\downloads\serenda\sources\render_pdf.ps1 -Pdf <volume.pdf> -OutDir <folder> -First <p> -Last <q>`;
- the **comparator edition**, `comparator\` (the Bach Violin Dataset's public-domain MusicXML,
  downloaded with the operator's approval 2026-09-23; `list.txt` is its file list). Its scores
  root is `comparator\bach-violin\scores`: pass it as `--comparator`, and set
  **`SERENDA_COMPARATOR`** to it for the tests.
