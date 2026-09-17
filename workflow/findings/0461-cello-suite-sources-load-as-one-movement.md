---
id: 461
slug: cello-suite-sources-load-as-one-movement
severity: high
disposition: implemented
scope: E:\Music\midi\Bach (corpus sources), src/corpus/tools/cello_suite_split.yaml, docs/Tier6_Reference/bach_catalogue.yaml
rules: [L021]
blocked_by: []
---

# The six whole-suite cello sources would load as one movement each, and five of them as the suite's Prelude

## Problem

On 2026-09-16 the operator added one file per cello suite to the Bach source folder: `bwv1007.mid` to
`bwv1012.mid`. Each holds a whole suite (ppq 384, GM program 42, two tracks, no markers, repeats written
out). The canonical build reads them like any top-level `.mid`
(`tools/corpus/canonical_full_build.py` lists `os.listdir(sources_dir)`), and nothing splits them:

- the name matches `_BWV_FILE` with no `_NN` suffix, so `SourceName.ordinal` is `None`
  (`source_names._parse_bwv_style`);
- there are no usable markers (`plan_marker_windows` needs at least two) and the track names are
  `unbenannt`, so no `track_name` claim;
- `file_plan._windows` therefore returns one window, `(1, 0, max_tick + 1, "single", "")`.

Each suite becomes a single movement at ordinal 1 holding all seven movements. BWV 1007 is protected: two
sources state its ordinal 1 (`Cello Suite No.1 in G_BWV1007 - 1.Prelude.mid` by filename,
`Cello Suite No.1 in G_BWV1007.mid` by markers), and certify's `tMovement.preferred` rule (#0239) refuses a
preferred `single` reading where a sibling states the ordinal. For BWV 1008 to 1012 there is no other source, so
the whole suite IS the preferred Prelude: five corrupt preludes (seven movements of notes read as one),
and movements 2 to 7 absent from the corpus.

## Repro

```
.venv\Scripts\python.exe -c "import os; print(sorted(n for n in os.listdir(r'E:\Music\midi\Bach') if n.lower().startswith('bwv10') and n.lower().endswith('.mid')))"
```

lists `bwv1007.mid` ... `bwv1012.mid`. Rebuilding (`tools\corpus\build_canonical.cmd E:\Music\midi\Bach`) and
then `SELECT w.catalog_number, m.ordinal, m.ordinal_authority, m.preferred FROM tMovement m JOIN tFile f ON
f.ID = m.file JOIN tWork w ON w.ID = f.work WHERE f.path LIKE '%bwv10%.mid'` shows one `single` movement per
file, preferred for 1008-1012.

## The files also carry playback errors

A split cannot copy the files blindly. Measured 2026-09-16 by verbatim-repeat mapping (token = pitch set +
IOI to the next onset), five dances contain a repeat sign that jumped back to the wrong section:

| Suite | Movement | Source ticks | What is wrong |
|---|---|---|---|
| 1007 | Menuet I | 305184-314112 | a third playing of the Sarabande's B between Menuet I's two A sections (copy of 278208-287088) |
| 1008 | Sarabande | 265920-293568 | A A B A A B: a second A A (copy of 219840-247488) |
| 1010 | Allemande / Courante | 255744-292608 | the Allemande's missing second B, played between the Courante's two A sections (copy of 188928-225792); also the file's stray 4/4 signature |
| 1011 | Allemande | 236064-291168 | A A B A A B (copy of 153408-208512) |
| 1012 | Allemande | 282624-307200 | A A B A A B (copy of 239616-264192) |

Movement starts (first note, file ticks), each verified against the notes on both sides:

| Suite | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| 1007 | 0 | 64512 | 163008 | 259776 | 295968 | 360192 | 415488 |
| 1008 | 0 | 72576 | 146112 | 219840 | 312000 | 367296 | 422592 |
| 1009 | 0 | 101376 | 175200 | 368736 | 424032 | 510048 | 583968 |
| 1010 | 0 | 139776 | 225792 | 410112 | 483840 | 631296 | 668160 |
| 1011 | 0 | 153408 | 318720 | 429312 | 475392 | 585984 | 653568 |
| 1012 | 0 | 239616 | 325632 | 491520 | 638976 | 724992 | 798720 |

The time signatures are not bar lines of the music: pickups are written AT the signature (1007 Courante:
the file's 3/4 grid sits an eighth early), and several first endings run longer or shorter than their bars
(1007 Sarabande B -336 ticks, 1009 Allemande A +48, 1011 Gigue B +192). The per-movement `.note`
extraction built on these facts (main checkout, gitignored: `output\bwv1007` ... `output\bwv1012`, tooling
and reports in `output\solo_strings_extraction\`) matched the corpus's marker-segmented 1007 bar for bar.

## Impact

The next canonical build silently corrupts five cello preludes and leaves the corpus with no cello dances
beyond BWV 1007. Any solo-strings mining (the operator's partita/suite direction) reads wrong data.

## Fix sketch

The operator decides, because both options edit his source folder:

1. **Split.** Write each movement as its own source named by the folder's convention
   (`Cello Suite No.N in K_BWV10NN - M.Title.mid`), cut at the starts above. Decide whether the split files
   carry the five repairs (the canonical corpus records what a file says -- a repaired split is a new
   source, and its provenance should say so) or the playback errors verbatim. Then move the whole-suite
   files out of the folder.
2. **Exclude now, split later.** Add the six files to `source_exclusions.yaml` so the next build ignores
   them.

## Resolution (2026-09-17, branch `s/solo-cello`)

**Operator rulings 2026-09-17:** option 1, split, with the five playback errors REPAIRED; BWV 1007's two older
sources moved out so all six suites come from one sequencer; the eleven dance seams carried verbatim and filed
(#0472); the mined slices left frozen through the rebuild.

What landed:

- **The split is a committed, reproducible tool.** `src/corpus/tools/cello_suite_split.yaml` holds every
  movement's source-tick segments, upbeat and repair. `suite_split_table` reads it defensively: ordinals 1..n,
  filename components that refuse path separators and `.`/`..`, and segments plus removed ranges that must
  cover each file from tick 0 exactly once. `suite_split` cuts a movement, restates what is in force at its
  start (signatures, tempo, programs, controllers) at tick 0, opens bar 1 with `bar - pickup` ticks of rest (the
  corpus's padded-bar convention), and refuses a note sounding across any cut. The CLI is
  `tools/corpus/split_suite_sources_cli.py`; it never overwrites. Each output file carries its provenance as a
  text event at tick 0. `tests/corpus/suite_split_test.py` covers it: 19 checks, 14 of them inputs the tool must
  refuse, plus every committed output name parsing to its own work and ordinal. `plan_metre.bar_ticks` was made
  public so the splitter measures a bar exactly as the build does.
- **The source folder.** The 42 files `Cello Suite No.N in K_BWVnnnn (split) - M.Title.mid` are in
  `E:\Music\midi\Bach`. `bwv1007.mid` ... `bwv1012.mid` and the two older BWV 1007 sources are in
  `E:\Music\midi\Bach_removed_arrangements`, with sha256s in its README.
- **The catalogue.** BWV 1008-1012 gain their seven movement records (title, genre, key), and BWV 1007's records
  gain keys. Without them 1008-1012 would carry no genre, and every movement the suite's key: Menuet II of 1008
  is D major, Bourree II of 1009 C minor, Menuet II of 1007 G minor, and the MIDI key signatures never set the
  minor flag. `canonical_catalogue_test`'s pinned shape moves 294/799 -> 299/834.
- **Docs.** The runbook, `build_canonical.cmd` and `canonical_build.py` said an in-place source edit was the only
  change the smart build cannot see; no input change is visible to it, so they now say so (#0471 filed for the
  real fix). The runbook's certify command gains its required `--catalogue`, its delete command is PowerShell,
  and "what green looks like" carries this build's numbers.

Verified, predictions written first:

1. A throwaway build of the 42 files alone: all 42 preferred, and note and bar counts IDENTICAL to the
   2026-09-16 `.note` extraction for all 42, the seam movements included (every drift is under a bar). Metres,
   catalogue keys and genres as authored. 1011 Prelude carries its one metre change (3/8 at bar 27); 1011
   Gavotte II carries four toggle rows but stays barred. 1012 Gigue is unbarred, as #0472 predicted. Certify
   failed only invariant 14's two corpus-wide harmony ceilings, which a corpus of 42 one-line movements exceeds
   by construction. A throwaway build of the 32 solo-violin sources behaved the same way.
2. The full rebuild (worktree `corpus\canonical.db`, 35 min + certify 13 min): **certify GREEN, 0 violations.**
   tFile 1,823, tMovement 1,976, tActuator 8,201, tNote 3,516,907, refused 104 (unpositioned 62, unidentified 40,
   multi_work 2), preferred 1,351. Harmony withholding 27.2% against the predicted ~26% (ceiling 35%). The 42
   cello rows are identical to the throwaway build's.
3. Preferred-movement diff against the 2026-08-03 corpus: every change is in BWV 1001-1012 (the arrangements
   replaced by the Grossman solo-violin sequences; 1003/1, 1003/3 and 1006/3 newly present; the cello suites),
   except the 21 BWV 910-916 toccata sections, which lose `toccata`. That loss is #0383's ruled state being
   restored (operator 2026-09-15, "the refusal stands"): the old DB held genres written outside the build.

Surfaced and filed rather than fixed here: #0471 (the build is blind to input changes), #0472 (dance seams and
signature toggles), #0473 (the solo-violin movements are keyed by their signatures: G minor reads F major).
