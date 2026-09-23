## 2026-09-23 (21:10) — violin S0: BWV 1001-1012 committed as the canonical build's source of truth

Stage 0 of the solo-violin plan (violin_prelude.md S5), branch s/violin-sources, worktree
serenda-wt\violin-sources, rebased on master 4acf5b527. NOT COMMITTED -- awaits the operator's approval.

What
- corpus/sources/bach/: the 73 movements of BWV 1001-1006 (violin, 31) and 1007-1012 (cello, 42) as
  committed MIDI, written deterministically by tools/corpus/solo_strings_commit.py from the commit table
  tools/corpus/solo_strings_commit.yaml; _manifest.yaml records per movement the triple, sha256, every
  repair with its NBA reading, fold map, metre, key, instrument, ornament marks and open items, plus the
  74 played E: files it supersedes. Witnesses are cited by catalogue triple and file name, never by a
  stored movement id (every build renumbers the ids).
- The text: 67 repairs in 17 movements, each an NBA verdict; the track-5 performance layers of 1001/2
  and 1004/5 deleted; streams merged to one actuator; 52 movements folded (voltas, 1005/2's written-out
  reprise and the unrepeated left as played); alla breve stored 2/2 in 7 movements; 1011 and 1012
  instrument-free; 94 ornament marks, none reduced. Cello: the 1007/2 B1 seam removed (11 seams; #0474's
  resolution corrected); 33 realised trills left as played, listed open.
- Build: two source roots (source_roots.py); a committed file is stored as
  <repo>/corpus/sources/bach/<name>, resolved against the running checkout, and checkout_roots refuses
  another checkout's folder; build_canonical.cmd passes --committed; source_exclusions.yaml retires the
  74 played copies (superseded_by_committed, a closed reason set); the manifest is a tBuildInput input;
  a text input is hashed as git stores it (CRLF read as LF), a .mid raw; INPUTS_VERSION 1.1.0.
- Certify invariant 19 (certify_sources.py, committed_manifest.py): folder = manifest, supersedes =
  exclusions, one tFile per movement under the token at the manifest's sha with its work, ordinal,
  metre, key, notes and bars, one actuator naming the manifest's instrument or none, no claimed work
  from another root, no fold leaving a repeat (pass-1 window counted from the origin, never empty).
  11 must-reject fixtures plus the manifest reader's refusal of a self-contradicting instrument.
  Invariant 1 moves beside it and walks both roots.
- The audit's real-data tests read the played source the commit table names (sha-checked through
  played_source), with the facts re-stated from the file by solo_strings_file_facts.py, shared with
  solo_strings_commit_check (A007). BWV 1006 catalogue entry fixed. Docs: CLAUDE.md, runbook, corpus
  spec (invariants 1, 3, 17, 19), entity model, population S7, violin_prelude.md S5.1/S5.5, the
  canonical, data/mined and sources readmes, and the docstrings the change made false.

Rulings (operator, 2026-09-23)
- The committed root is the build's source of truth; the NBA (VI/1) is the authority; written notes
  committed, ornaments as marks; one actuator per work; repeats folded at source; alla breve as 2/2;
  1011 and 1012 instrument-free; policies P1-P5.
- Q7 "fix it; accept the moves": BWV 1006 is Partita No. 3 for violin; 1006/1 leaves the keyboard
  preludes slice and 1006/5 leaves peer_rhythm; their owners judge the moved numbers.
- Bar 21: P1 does not govern a printed triplet -- 1001/1 bar 21 repaired to the NBA's dotted 16th +
  64th-note triplet (onsets 11/8, 17/12, 35/24 quarters from the bar start).
- CLAUDE.md lines 31 and 65: the proposed wording, approved.
- The audit evidence stays in d:\downloads\serenda\sources\ (comparator = SERENDA_COMPARATOR, the NBA
  page renders, render_pdf.ps1), never committed.
- Decided under the operator's delegation: M007 -- the commit table (6,437 lines) and the manifest
  (11,507) stay whole (S5.3 names one manifest; invariant 19 and the determinism check read one file);
  N5 -- the 33 realised cello trills stay as played, listed open (no cello text to reduce them against).

Prediction vs seen (every rebuild into the worktree's own corpus\canonical.db; certify GREEN, 0
violations, each time)
- Rehearsal 1 (part B, the first full build; predicted by the mini rehearsal's per-movement diff):
  seen identical to it. Main -> R1: tFile 1,823->1,822, tMovement 1,976->1,975, tActuator
  8,201->8,104, tNote 3,516,907->3,489,737; 1,351 preferred and 104 refusals unchanged; BWV 1001-1012
  notes 68,471->45,721, the whole-sonata file gone; every movement id renumbers (the committed files
  load as ids 1-73).
- Rehearsal 2 (the review's B1/B2/B3/N1 round, prediction.md): predicted and seen -- 1006's tWork
  title/section/genre/scoring/date only, movement genre 790/1351; the four bar-21 notes (Bb5
  [38880,39060]; A5 39060, G5 39080, F#5 39100); tHarmony one row (confidence 0.85->0.833, label
  unchanged); all 9 tBuildInput digests; tCell 16,226 with no flip (main -> R2: 210 dropped, 155 new,
  10 flips); slices keyboard preludes 96->95, peer_rhythm and strict_two_voice 283->282. Outside
  1001-1012: 0 changes in movement facts and in every Tier-1/2 per-movement aggregate. Seen, NOT
  predicted (stop rule raised; discharged by review N-a -- one cause, the prediction's table list was
  short): in 1001/1 only, from the same four onsets, tSlice 3 rows, tFigureShape 2, tCellOccurrence 4
  (offsets), tDurHist +1 bin, tKeyArea bars 18-22 confidence 0.1677->0.1714. Predicted "can change",
  not seen: tNoteDeco beat_strength/on_beat. B1 proven: CURRENT with inputs all CRLF, all LF or mixed;
  one changed manifest byte plans REBUILD naming only that file.
- Rehearsal 3 (B5(c), the 1006 identity_fixes text to the past tense, prediction2.md): predicted
  tBuildInput _manifest.yaml 25a97ffd -> 233ea708 only; seen exactly that -- a row-level diff of all
  34 tables, ids kept, found 2 differing rows (that row before and after); plan CURRENT.
- Rehearsal 4 (B6, witnesses cited by file name instead of movement ids 963/1280/1928/1765/1766/
  1768/1781, which every build renumbers; prediction3.md): the commit tool re-run left the 73 .mid
  byte-identical and moved only _manifest.yaml (commit_table.sha256 2bc7417a -> 37eb3b86 and the 13
  copied citations). Master's 3 new commits (to 4acf5b527) touch 3 modules the build loads, only
  adding constants none of its 119 modules reads. Predicted tBuildInput _manifest.yaml 233ea708 ->
  6ede9b15 only, every other row of every table identical with ids kept, certify GREEN, plan CURRENT;
  seen exactly that -- the row-level diff of all 34 tables found 2 differing rows (that row before
  and after); certify GREEN, 0 violations; plan CURRENT. Built 20:46:15 -> 21:08:17.

Checks (final round): solo_strings_commit_check 73/73 (its JSON report byte-identical to round 2's);
corpus_solo_strings_audit_test 10 passed with SERENDA_COMPARATOR set (0 skipped),
corpus_solo_strings_commit_test 21 passed, certify_committed_test 18 passed; the commit tool re-run
into scratch byte-identical (74 files); validate.py OK (490 findings). The review's 19-file targeted
run: 303 passed, 0 skipped; lawcheck (--new-only on all 52 .py, full on the new files) clean; M008
measured (largest new module 79 statements).

Left
- The commit (operator approval; Chaz's final review names the 143 paths and the message).
- The worktree DB is now FINAL: never rebuild it again -- the re-mine stamps against it. Its Tier-1
  stamp: schema canonical, derivations decorate/inputs(1.1.0)/load/pin/quantise/select (2.0.0)
  @ 2026-09-23T20:46:15; interpret 3.0.0 beside it.
- The re-mines, predicted first, against that DB: Stage 0 owns the six staged pipeline slices
  (canon2v, duetti, inventions, motion_preludes, preludes, sinfonias), landed on master WITH the
  sources and BEFORE the swap (promised to the fingerprints session); the live-read tables
  (break_grammar, prelude_journey, chord_quality, half_bar_clock, peer_rhythm, bach_finals.json) and
  cello_preludes + its models/grammar are their owners' and ear-gated. Never re-mined here: both
  register_frame.yaml (N-voice session, ruling RQ14).
- The swap into main (S5.7), after the fingerprints session's "done with canonical.db": rebase main
  first, stop every reader, no sidecar, rename main's DB to .prev, copy the worktree DB in, preview
  build_plan (must read CURRENT), build_canonical must no-op with certify GREEN, regenerate the
  corpus/samples .note files. Rollback = rename back and revert the re-mine commit.
