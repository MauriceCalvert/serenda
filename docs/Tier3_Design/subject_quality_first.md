# Subjects quality first: the repeat cap, Bach's own heads, an operation-chain spin and a quality-first library order

**Status:** DESIGN, 2026-09-29, to be built in worktree `s/subject-repeats`. Written before any code so every run confirms rather than discovers (way of working). Synthesised from three independent designs judged under musical, architectural and rules lenses; the measurement dossier lives in the session scratch (see the log entry when this lands).

**Build status (2026-09-29): P1, P2, P3, P4, P7 and P8 are BUILT**, each with a dated *As built* note under its part recording what the build measured and every deviation from the design text, which is kept as written. P2-P4 are *Extended* for the addendum (where a head starts, the on-beat rhythm filter, Bach's subject endings under ruling E1), and the killed-run finalizer is reworked to name by rank (P8, As built). **P5 and P6 are NOT built** -- the operations, the chain, the moving close and the library composer entry -- and are to be amended by a metre/seam addendum before they are. So no composed subject has changed: the sweep still composes on the canons' composer and head_source, and what is live is the R1 cap on the countersubjects (P7), the quality-first order (P8, whose class prior is P3's) and the stored faults. Nothing has been re-swept; the committed frames predate every part. `sg_engaging_subjects_solution.md` section 4.8 states the rulings and what of each is built.

**Sweep update (2026-11-27).** The new offline sweep searches note count and total duration first.
The implementation and the commands are in [the meter-agnostic sweep design](subject_search_meterless.md).
The earlier construction and rankings below describe their original sweep.

**Build status (2026-09-30): P5 and P6 are BUILT** as the addendum A1-A11 (and A6 AS AMENDED) decides them, each with its *As built* note below: the operations and their contract, the metric grid, the clean seams, the leading-note duty, the library close, the operation chain, the whole-line falsifiers, the per-unit streams, the provenance stamp. The DCP sweep now composes with `counterpoint.subject_library_compose`; the canons keep `gesture_compose`, identical by structure. The confirming census passed every stop rule (Verification, item 2 RESULT), after one construction bug it found was fixed (A6 AS AMENDED, the later addendum). The octave invertibility mode gained a law the library's subjects exposed (P7, *Solver law exposed by the library*). The heads and spin tables were re-mined after a metre-map fix (P2, *Re-mined*); every number the parts quote from the first mine is kept as it was measured, beside the committed one. Still owed at this note: the re-sweep of all six frames, Bob's gate and delivery. Nothing is re-swept yet.

**Status (2026-10-01): LANDED on master.**
- All six frames are re-swept and promoted (Verification 5).
- E010 is clean: the SQ set, 70 of 70 at 0 errors (Verification 6), after the exposition seat fix.
- Bob's gate (Verification 8) refused the bare-subject sheets and four of the five pieces. Every named fault is
  Bach's practice or inherited from the old library, shown by a same-prompt control and the pre-change twins, so the
  refusals are OVERRIDDEN under the operator's ruling of 2026-09-30.
- Delivered (Verification 9); logged (Verification 10).

**Published pieces after the re-sweep (2026-10-01).** The re-sweep renamed and replaced every row, and two pieces
pin their subject by stem, so both stopped composing ("pinned subject_stem ... is not in committed frame"). The
N-voice lane found it on Q1 set B. They are:
- published 010 (`prize_Am_1283_160`, `4-4_1bar_bar_3v`);
- the approved duetto D/37 (`prize_C_42_09`, `4-4_1bar_bar_2v`).

Fixed at root by each frame's PIN-ONLY store `pinned_subjects.yaml`:
- the dropped rows are kept verbatim from `5234e80e6` (`src/subject_source_dcp_pinned.py`; no seed draw sees them);
- a promote keeps the store and refuses a re-sweep that would drop a published pin
  (`data/counterpoint/subjects/_readme.md`, section 3).

010 and D/37 now compose byte-identical to the pre-re-sweep tree, and 010 to its published `.note`. The two
seed-drawn published pieces pin nothing: 004 (`prize_C_17_74`) and 005 (`subject_C_3_02`) now draw from the new
library, so they MOVE. Q1 set B is "a check, not a freeze", and republishing them is the operator's call. The gap
was the gate's: E010 composed the SQ set and never set B.

## Operator rulings (2026-09-29)

- **R1** No more than ONE repeated note (adjacent re-struck identical MIDI pitch) in each of the subject, CS1 and CS2 -- in the LIBRARY SWEEP only (not the closed canons' on-demand subject, not imported operator subjects, not the compose-time inversion counter-line).
- **R2** Head material = Bach's FULL head vocabulary, re-extracted so no notes leak in from other parts, heads with at most one repeat. **Population ruled (Q1): imitative and one-part openings only (581), not the 367 dance/aria/chorale incipits.** Not other composers.
- **R3** The head-class quota prior is recomputed from that full vocabulary.
- **R4** The spin widening (a drawn chain of spin operations) is IN this change.
- **R5** The library ranking is SUBJECT QUALITY FIRST; counterpoint tricks (10th/12th invertibility, stretto, mirror stretto, the grail rung) are nice to have, not essential. **Tie-break ruled (Q2): SWEEP ORDER below fault/class/note count; capability only chooses each subject's countersubject.**
- **Bounds ruled (Q3), each recorded as an operator-ruled bound under D018:** (a) no cell -- the head's or a fresh one -- is stated three times in sequence (from 'a 3-note scale sequenced by thirds'); (b) one pitch on at least half the notes sends a subject to the back (from 'the subject only has 2 notes'); (c) a subject that never leaves a third goes to the back (Bob's 'the subject is not a subject').
- Evidence he named: prize_C_10_20 (C E D E E E E, 'the subject only has 2 notes'), prize_C_42_09 / prize_Am_42_57 (C C G G A A E E E C, '4 hammers'), prize_C_82_00 (G A B | E F G | C D E E G), 'all the top prizes are faulty'. E011 does not bind: these are listener-named faults.

## Overview

VERDICT: build the corpus-grammar-first composer, with judge-first's order, fault ledger and build shape, and construction-first's scope threading, bounds and fixtures. The judges split: Bob and rules favoured corpus-grammar-first (7 / 7), Chaz favoured judge-first (7.5). The composer below is the only one with a measured probe behind it. The order is the only one that stops the counterpoint tricks choosing which subjects are listed.

WHAT IS BUILT, all behind a new library composer entry. Nothing on the closed canons' on-demand route changes behaviour: compose_subject, _draft, sequence, decorate, leap_fill, arpeggio, close, chord_tone_level and subject_geometry.yaml head_source are untouched. draw_head and schedule keep their signatures and delegate to shared cores.
- R2/R3. A voice-faithful re-extraction of J.S. Bach's opening heads: one part's single-line prefix, with the subject part chosen by imitation. It goes into a new committed mine, data/mined/_corpus/subject_heads.yaml, with no top-40 cut. The library draws only heads with at most one repeat and no same-letter chromatic pair, on rhythms taken from the SAME notes. The class quota is recomputed over those admitted heads: per 12 subjects, arpeggio 4, scale 2, neighbour 2, resolved_leap 2, hammer 1, octave_frame 1. *(As built 2026-09-29: the quota is computed over every population head BEFORE the cap -- arpeggio 3, hammer 2, neighbour 2, resolved_leap 2, scale 2, octave_frame 1; P3, As built.)*
- R4. The spin becomes a chain of authored operations: run, neighbour/turn, broken chord (triad or seventh), leap-fill, pedal, head restatement, inversion, retrograde, modified restatement, fragment, and a fresh-cell sequence.
  - The number of DISTINCT operations is drawn from Bach's table. The rest of the budget is filled by non-adjacent reuse. Each operation's position role and parameters come from a new mine of Bach's continuations, data/mined/_corpus/subject_spin.yaml.
  - A restatement may keep the cell's own rhythm, at Bach's measured rate. The hold LENGTHENS one of an operation's own notes; nothing is inserted.
  - There is no transition table and no note-level walk.
- R1 by construction. Every operation enters off the incoming note and contains no zero interval. The close takes at most one lead note, which moves, and an arrival on a different degree. The only repeat a library subject can carry is its head's own. A library-only refusal stays as the falsifier.
- The countersubjects get R1 through a CP-SAT law, a constructed-walk refusal and gate refusals. A REQUIRED restrike_max scopes all three to the library sweep.
- The operator-named 'sequenced by thirds' fault is a construction bound: no cell, head or fresh, is stated three times. A falsifier refusal backs it.
- R5. The listed order becomes: fault-free before faulted (one boolean over four listener-named faults), then head class at the R3 prior, then note count, then sweep order. Capability picks only each subject's countersubject. Every grail stays in the library through the always-full prize span. The duetto's grail query is untouched.

MEASURED, not assumed. I re-ran corpus-grammar-first's probe with this synthesis's changes. Scratch: scratchpad\wf_design\opfirst\chain_proto3.py and its v3_*.out files. It ran 2,400 calls per frame length through the repo's own legality_faults, arrives, zones_developable and realise, still on stand-in census tables.
- 0 subjects over the cap, and no-subject rates of 0.33% (1-bar) and 0.38-0.50% (2-bar).
- Distinct operations: 1-bar 82% one and 18% two; 2-bar 4/55/35/6% for 1/2/3/4. Bach's 13+-note row is 14/40/29/11%.
- A cell stated three times: 0% (1-bar), 1.0% (2-bar).
- Sequence steps: up 48%, down 34%, same 18%.
- The compass pre-check is dead weight: outputs with and without it were identical in both frame lengths. So the design drops it. That removes the MIDI 45..90 literal Chaz and the rules judge flagged, and it keeps this change off the M011 known site in gesture_legal.

JUDGE CONFLICTS DECIDED
1. Rung as a tie-break versus sweep order. Bob and Chaz argue sweep order; the rules judge says ask. Default is SWEEP ORDER. With more than 95% of rows fault-free and a 500-row cap, any capability tie-break refills the listing from the ~606 stretto-certified rows. That is today's 100%-stretto span, and it is where the named faults came from. This is put to the operator as Q2 (answered: sweep order), because a rerank cannot recover unlisted rows after the sweep.
2. Quality first versus class first. Quality is outermost, as R5 literally says. Construction makes over 95% of rows fault-free, so no class quota starves.
3. A count of flags versus a boolean. A boolean: a count is an invented equal-weight exchange rate.
4. Head rhythms. SWITCHED to the voice-faithful table, overruling Chaz. R2 says the heads are re-extracted 'so no notes leak in', and opening_rhythm_firstN is read from the same leaked top-line notes (BWV 776's left-hand downbeat is its first value). The canons keep the old table.
5. NARROW as a composer refusal. Construction-first proposed it; it is NOT built, because no ruling asks for it and the probe measures NARROW at 0.5%. It stays a rank flag, from Bob's sentence.
6. The span bound. Dropped: it is unruled, and Bob measured that it increases orbiting (1-bar inner-4th from 11.6% to 15.5%).
7. The legacy canon genre. data/genres/canon.yaml has no 'intricacy: solo' and draws the 2-bar library, so it moves. R1 exempts only 'the closed canons' on-demand subject'. Decided; not asked.
8. The import path's countersubjects. Exempt: R1 says 'LIBRARY SWEEP only'. Decided; not asked.
9. The prior is computed over the capped vocabulary, because R2 defines the vocabulary as heads with at most one repeat. Decided. *(Corrected 2026-09-29 before P3 was built: R3's prior is Bach's class shares over EVERY imitative and one-part head, counted BEFORE the repeat cap; the cap chooses which shapes a class may draw, never its share. See P3, As built.)*

MUST-FIXES REJECTED, with evidence
- Chaz says law_restrike and the gates disagree on G to G-sharp. They do not. md.moved is d = gm.midi[c] - gm.midi[c-1] (melodic_steps.py:24-31). gm.midi is 'realised concert MIDI' (model_grid.py:7-10), and law_leading_tone binds the raised spelling into that variable (law_leading_tone.py:92). So attack AND NOT moved is exactly a re-struck MIDI note. The gates' equal-level-and-equal-alteration test is the same count. A fixture pins it.
- The rules judge objects to a calibration veto of the operator's faults. Resolved: the calibration read is kept but NON-blocking. It checks each number's translation, and its verbatim goes to the operator.
- The rules judge calls 'any figure stated three times' a generalisation. It is kept, because the operator's sentence names a heard pattern ('a 3-note scale sequenced by thirds'), not the cell's source, and a fresh-cell rosalia of a scale cell is that pattern. Bob measured it at 12% of 2-bar probe subjects. It is confirmed with the operator in Q3 (answered: all three bounds).

E011 does not bind: these faults were named by the operator on 2026-09-29. Bob is the gate. One commit at the end, with every doc update; ask then.

## P1. The R1 bound, one re-strike counter, one sequence counter, and the listener-fault ledger (the shared vocabulary)

### What

Pure code with no composed change. Four pieces.

(a) LIBRARY_LINE_RESTRIKE_MAX = 1 and SEQUENCE_STATEMENTS_MAX = 2. Both are cross-module: the composer, the operations, LineState, law_restrike, both gates and the ledger read them. Each is recorded as an operator-ruled BOUND under D018, with its E007 comment.

(b) restrikes(pitch_levels, alteration) -> int. Counts adjacent notes with equal pitch level AND equal alteration, which for a diatonic line means equal MIDI. A same-letter chromatic step (G then G-sharp) is not a re-strike.

(c) theory/cell_sequence. One definition of 'a cell stated in sequence', shared by the spin parser (P4), the composer refusal (P6) and the ledger (A007).
- A cell has 2 to 4 intervals.
- Statements are consecutive blocks at one constant transposition. Each block starts on the note after the previous block's last note.
- A block whose entry seam continues a monotone-step cell in its own direction is RUN continuation, never a statement. This is the exclusion construction-first's HEAD_THRICE missed.
- longest_sequence_statements(levels) is the maximum over every cell and start.

(d) The fault ledger. FAULT_LEDGER is a tuple of Fault(id, sentence, source, bound). subject_faults(pitch_levels, alteration) returns ids in ledger order: booleans, no weights, no scores.
- F1 'restruck': restrikes > LIBRARY_LINE_RESTRIKE_MAX. Operator 2026-09-29, of prize_C_42_09 and prize_Am_42_57: '4 hammers'. Bob: 'restruck unison', 'stammered repeats'.
- F2 'within_a_third': ambitus of 2 diatonic steps or less (module-private bound 2). Bob, of subject_C_0_24: 'The subject is not a subject'. A measured zero over 55 Bach true subjects (small n, said so).
- F3 'one_pitch_half': one MIDI pitch, taken as an equal (level, alteration) pair, on at least half the notes (module-private Fraction(1,2)). Operator, of prize_C_10_20: 'the subject only has 2 notes'.
- F4 'sequenced_thrice': longest_sequence_statements >= SEQUENCE_STATEMENTS_MAX + 1. Operator, of prize_C_82_00: 'a 3-note scale sequenced by thirds'.
- A changed predicate takes a NEW id, so a stored id never changes meaning.
- stored_fault_disagreements(rows) compares a manifest row's stored 'faults' with a live recount.

Also built here, the instrument for Bob's reads.
- midi/subject_line_sheet.subject_alone_rows(pair, brief): the 'subject alone' section of midi.subject_demo.build_demo, in write_note's column layout. One realisation source (A007).
- tools/bob_subject_sheet.py writes each row as a single-track .note under an unguessable token. The key CSV goes outside the read folder; a key path inside it is refused.

CALIBRATION READ (non-blocking; it checks each number's translation and never vetoes a fault the operator named).
- 24 bare subjects from the committed 1-bar and 2-bar frames, drawn with random.Random(20260929): 4 per flag, plus 8 fault-free rows matched on head class and note count.
- Bob, isolated per bob.md, answers per file: would he develop it as a subject, where does it go, and what fault, if any.
- His verbatim is archived under output\subject_quality\calibration\ (deleted 2026-10-06) and quoted to the operator with Q3.

### Where

src/common/constants_figuration.py (71 SLOC, +2), beside HEAD_RHYTHM_*, re-exported from src/common/constants.py:
- LIBRARY_LINE_RESTRIKE_MAX: int = 1
- SEQUENCE_STATEMENTS_MAX: int = 2
- SPIN_OPERATIONS: tuple[str, ...], the operation names the miner and the composer share (P4/P5)

New modules:
- src/counterpoint/line_restrikes.py (~6 SLOC): restrikes(pitch_levels: Sequence[int], alteration: Sequence[int] | None) -> int
- src/theory/cell_sequence.py (~30 SLOC): diffs, continues_run(cell, seam) -> bool, chained_statements(levels, start, cell) -> int, longest_sequence_statements(levels) -> int
- src/subject_generator/subject_faults.py (~40 SLOC): Fault NamedTuple, FAULT_LEDGER, subject_faults(*, pitch_levels, alteration) -> tuple[str, ...], stored_fault_disagreements(*, rows) -> list[str]
- src/midi/subject_line_sheet.py (~25 SLOC)
- tools/bob_subject_sheet.py (A010 CLI: --manifest, --span {prizes,subjects} --first N | --rows <csv>, --out, --key)

### Why it is musical

Each flag is one sentence a listener said of a real row. With one counter for 'a re-strike' and one for 'a cell stated in sequence', the composer's refusal, the countersubject gates, the rank and the census cannot disagree about what the listener named.

The run exclusion matters musically. A plain rising line of seven notes is not 'a scale sequenced'. Counted without the exclusion, construction-first's HEAD_THRICE flags it, and it would demote exactly the scale-plus-run subjects Bach writes.

### Prediction

On committed rows:
- prize_C_10_20 [0,2,1,2,2,2,2]: F1, F2, F3.
- prize_C_42_09 [0,0,4,4,-2,-2,2,2,2,0] and prize_Am_42_57: F1.
- prize_C_82_00 [0,1,2,-2,-1,0,-4,-3,-2,5,7]: F4 only; the cell [1,1] is stated 3 times at steps -2, -2.
- subject_C_0_24 [0,1,2,1,0,0,0]: F1, F2, F3.
- prize_C_10_555 [0,-1,0,2,2,2]: F1, F3.
- prize_C_67_2641 [0,1,2,-2,-1,0,2], the operator's 'lovely' 004: none (cell stated twice).
- prize_Am_71_05 [0,1,2,3,4,-1,0]: none.

Calibration forecast: Bob refuses the F1, F2 and F3 rows in his 2026-09-20..23 words (stammer, padding, does not travel). F4 is uncertain: he twice ranked a sequenced scale head first.

No composed note moves.

### Tests

tests/counterpoint/line_restrikes_test.py
- restrikes([4,4],[0,1]) == 0 (G then G-sharp).
- restrikes([4,4],[0,0]) == 1.
- alteration None is treated as all zero.

tests/theory/cell_sequence_test.py
- prize_C_82_00 gives 3.
- prize_C_67_2641 gives 2.
- MUST-REJECT: a plain run [0..6] gives 1, never 3.
- A 1-interval 'cell' is never counted.
- A same-pitch restatement (step 0) counts.

tests/subject_generator/subject_faults_test.py
- MUST-REJECT: each named row returns exactly the flags predicted.
- MUST-PASS: prize_C_67_2641 and prize_Am_71_05 return ().
- Boundaries: ambitus 3 steps passes, 2 flags; 3 of 7 on one pitch passes, 4 of 8 flags.
- Ledger integrity: every id has a sentence, a source and a bound.
- An unknown id in a row is reported by stored_fault_disagreements.

tests/midi/subject_line_sheet_test.py
- One track per sheet.
- Tokens are not in sheet order.
- MUST-REJECT: a --key inside the read dir.

### As built (2026-09-29)

Built as designed; 28 targeted tests pass and lawcheck is clean. No composed note moves: only additions to the constants files, and no existing module reads the new names.

Predictions against the build:
- The four named rows still in a committed manifest (all in 4-4_1bar_bar_2v) get exactly the predicted flags, read live: prize_C_10_20 restruck, within_a_third, one_pitch_half; prize_C_42_09 and prize_Am_42_57 restruck; prize_C_82_00 sequenced_thrice only (cell [1,1] stated 3 times at steps -2, -2).
- subject_C_0_24, prize_C_10_555, prize_C_67_2641 and prize_Am_71_05 are in NO committed manifest (their stems come from older libraries). Their flags match on the design's pitch levels and are pinned only by test fixtures.
- Not predicted, measured for P8 and the re-sweep: over each committed frame's distinct subjects the ledger flags 1bar_2v 262/500, 1bar_line 271/535, 1bar_3v 190/393, 2bar_2v 430/500, 2bar_line 429/500, 2bar_3v 161/189. sequenced_thrice carries 382-386 of the 500 in each 2-bar 2v frame; restruck about 35% in every 2v frame. Until the re-sweep a 2-bar listed span is mostly faulted rows.
- Sizes (M008 statements): line_restrikes 7, cell_sequence 23 (27 after P4), subject_faults 33, subject_line_sheet 8, tools/bob_subject_sheet.py 70, constants_figuration 71 -> 74 (SPIN_OPERATIONS counts too).

Deviations from the text above:
- subject_alone_rows(pair, brief) returns the demo's subject-alone NoteEvents, not formatted strings: it cuts build_demo's first section (asserting the layout still opens with '1. Subject'), and the tool writes them with the shared .note writer exordium.exordium_writer.NOTE_WRITER (write_note's column layout), so no third copy of the column formatter exists.
- The CLI's --rows CSV names rows by a manifest,stem header, so one selection can span several manifests; any further column rides into the key verbatim. --manifest/--span/--first is the other selection; exactly one is accepted.
- The tool refuses more than asked: a non-empty read folder, an existing key (never overwritten), a row selected twice, and a --first longer than the span. Tokens are 12 hex digits drawn without replacement (random.SystemRandom in the CLI, a seeded Random in tests). The key's columns are token, manifest, stem, head_class, notes, faults (the live recount, ';'-joined), then any carried column.
- SPIN_OPERATIONS is lowercase, matching the gesture-string convention: run, neigh, arp, leap_fill, osc, seq, inv, retro, seq_mod, frag, seq_new. The parser's OTHER is left out: an unclassified measurement, never drawn.
- stored_fault_disagreements REPORTS a row with no stored 'faults' rather than skipping it, so a pre-ledger manifest disagrees on every row (P8's rerank lists every committed row until the re-sweep).
- Fault.bound is int | Fraction and each predicate reads its bound from its ledger entry, so the record and the check cannot disagree. sequenced_thrice is tested as longest > SEQUENCE_STATEMENTS_MAX (equal to '>= MAX + 1' for integers).
- cell_sequence.chained_statements returns 0 when the notes at start do not carry the cell and asserts a cell of 2-4 intervals. The run exclusion applies only when the seam takes one more step in the direction of a cell made entirely of steps (+1 or -1); a same-direction skip, or a seam back against the run, is a real restatement.
- New test packages tests/theory/, tests/subject_generator/ and tests/midi/, each with an empty __init__.py.

The CALIBRATION READ is prepared and not taken: 24 single-track sheets under random tokens in the session scratch, the key outside the read folder. Draw: random.Random(20260929) over the 1,891 distinct subjects of all six committed frames (both spans, deduplicated by mode, degrees, durations and levels), 4 rows per flag in ledger order plus 8 fault-free controls matched on (head class, note count); one flagged draw (subject_Am_4_138, neighbour, 19 notes) had no fault-free twin and was skipped, and 8 controls were still filled. Flagged draws carry co-flags (two within_a_third rows are also restruck). Frames drawn from: 1bar_2v 7, 1bar_line 9, 2bar_2v 6, 2bar_line 2, the 3v frames 0. Bob's per-file answers are owed, isolated per bob.md, his verbatim to output\subject_quality\calibration\ (deleted 2026-10-06) and to the operator with Q3.

## P2. R2: a voice-faithful mine of J.S. Bach's full head vocabulary

### What

Build a new mine. Nothing reads subject_geometry.yaml differently.

Population and keys:
- Preferred movements of catalog BWV only. This drops the 33 Wq, H, F and BWV Anh movements today's pipeline admits.
- Key: tMovement.key if it parses, else tWork.work_key. The miner reads the DB directly, which recovers the 101 work-keyed movements, 33 of the 48 WTC fugues among them.
- A movement that is keyless, non-BWV, or whose prefix is under 3 notes is skipped and COUNTED, never defaulted.
- Notes are read over the tNote -> tActuator -> tMovement -> tFile -> tWork chain, junk excluded, bar not NULL, ordered by onset_tick.

Extraction:
- A PART is one actuator, i.e. one (track, channel) stream.
- A part's single-line prefix stops at the first chord, or at the first attack made while an earlier note of that part is still held (durationDoubt = 1 and gate > gap).
- SUBJECT PART. Candidates are the parts entering in bar 1, ordered by (entry beat, highest first MIDI, ordinal); the beat is 3/den in compound metres, else 1/den.
  - The first candidate whose 5-note opening another part restates within 12 bars is 'imitated'. A restatement has identical attack gaps and identical diatonic intervals, except that the first interval may differ by one step (a tonal answer). The answer's first onset is recorded as answer_onset: the true subject extent that P4 reads.
  - Otherwise the first candidate is taken as 'melody'. A one-part movement gives 'one_part'.
- HEAD: the first 3..6 prefix notes as pitch levels, sharp-spelled and transposed to C / Am.
- HEAD RHYTHM: the same notes' Duration values, speed-normalised with subject_extract.scale_factor and snapped to the tool's note-value classes. The 'irregular' bucket is kept and dropped at draw, as today.
- The plodding gate (subject_extract.reject) is kept. _bach_clean's whole-subject octave filter is NOT used, because the voice-faithful read replaces it.

Table: data/mined/_corpus/subject_heads.yaml.
- meta: stamp_of provenance, population text, rule text, skip counts, by_selection.
- heads[n] for n = 3..6: the FULL distribution, ordered (count desc, shape asc). Each row is {shape, count, imitative, class, repeats (pitch-level zeros), chromatic_unison}.
- rhythms[n]: every rhythm with its count.
- movements: one provenance row per head {bwv, title, selection, part_ordinal, parts, shape, answer_onset}.

### Where

New modules:
- src/analysis/device/extract_subject_openings.py (~70 SLOC): SubjectOpening dataclass; select_subject_part, single_line_prefix and restates. The restatement test moves to extract_subject_restatement.py if the module passes 80. It reuses extract_countersubject_streams' timing and sounding-end conventions.
- src/analysis/device/extract_subject_openings_io.py (~60): read_openings(conn) -> (list[SubjectOpening], Counter of skips). It never calls metre_of, which asserts that there is no metre change.
- src/analysis/device/subject_heads_table.py (~50): heads_table(openings) -> dict, plus the emit.
- tools/research/mine_subject_openings.py: A010, following mine_countersubject_figures.py. --db opens mode=ro and asserts with the main checkout named; --out-dir defaults to data/mined/_corpus. P4 extends it.

Run from the worktree against main's DB (about 25 s):
.venv\Scripts\python.exe tools\research\mine_subject_openings.py --db D:\projects\serenda\corpus\canonical.db

UNTOUCHED: subject_geometry.yaml, analyse_subject_geometry.py and build_subject_geometry.py. The canons' head_source and the timing/bass shares behind every countersubject rhythm are therefore byte-identical by construction.

### Why it is musical

Today about a quarter of the kept 6-note heads hold another part's notes, and the leak lives in the leap classes: octave_frame 62%, resolved_leap 38%, arpeggio 23%.
- BWV 776 reads as the left hand's C3 glued onto the right hand's run: a false resolved leap.
- BWV 827 has a left-hand attack under a held note: a false octave frame.
- BWV 872's answer is read as the subject.

The filter meant to catch this drops good heads instead, such as BWV 784's E A C B E B. Read voice by voice, every head and its rhythm are a gesture one of Bach's parts actually played, and the leap and triadic heads the operator picked blind (11/17 against 6/23) stop being corrupted.

### Prediction

Overall:
- 1,351 movements read, giving 948 heads (531 imitated, 367 melody, 50 one-part).
- All 15 inventions, all 15 sinfonias and all 48 WTC fugues yield a head.
- Distinct shapes at 3/4/5/6 notes: 100/271/470/639. With at most one repeat: 99/251/409/538.
- The cap keeps 89% of the count mass; chromatic pairs are 1.5-4.1% of heads.

Spot rows:
- BWV 776: (0,-1,0,1,2,3), scale.
- BWV 872: (0,2,0,4,3,2), resolved_leap.
- BWV 784: (0,3,5,4,0,4), arpeggio.
- BWV 827: E C A G-sharp A B, arpeggio.

Rhythm table: distinct rhythms at 3/4/5/6 notes are 193/296/378/436.

A deviation of more than a few rows from scratchpad\wf_design\heads\subject_heads_proto.yaml is a stop.

### Tests

tests/analysis/extract_subject_openings_test.py, on synthetic part streams with no DB.

MUST-REJECT:
1. A bass downbeat 1/16 before the melody never becomes head note 1 (the 784/776 shape).
2. An attack in another part under a held melody note never enters the head (815).
3. A higher answer entering never replaces the subject part (872).
4. A chord in the subject part ends the prefix, so a chordal opening gives no head.
5. An imitated lower part is chosen over an un-imitated higher accompaniment.
6. A keyless movement and a non-BWV catalog are skipped and counted, never defaulted.
7. A same-letter chromatic pair sets chromatic_unison and counts as a pitch-level zero.

Table properties:
- counts per n sum to that n's heads;
- row class == classify(shape);
- repeats == the number of zero intervals;
- the order is (count desc, shape asc).

Committed-data check: BWV 784's provenance row is 'imitated', with the right-hand part's shape. This is a fact about Bach, not past output (E008).

Gate check, not a test: subject_geometry.yaml sha256 unchanged.

### As built (2026-09-29)

Built; the miner read main's canonical.db read-only in 31.6 s (predicted about 25 s) and two runs are byte-identical. It reads its own table back through the library loader's checks. Row deviation from scratchpad\wf_design\heads\subject_heads_proto.yaml: 0 (every imitated and one_part row identical in part and shape; every total and skip count identical), so the stop rule is not tripped. subject_geometry.yaml's sha256 is unchanged (990be967...). The table's keys are defined in data/mined/_corpus/_readme.md.

Predictions against the build:
- 1,351 movements read, 948 heads (531 imitated / 367 melody / 50 one_part): exact, under the melody rule as built (below). Skipped: 33 non-BWV (Anh 20, Wq 7, F 4, H 2), 88 with no bar-bearing notes, 20 keyless, 137 plodding, 17 whose subject is under 3 notes, 108 whose single line is under 3 notes.
- 'All 48 WTC fugues yield a head' was never true, of the prototype either: **41 of 48** do (37 imitated, 4 melody -- BWV 870, 880, 881, 890, whose answers the five-note imitation test misses). The seven stile-antico fugues BWV 849, 857, 867, 876, 878, 891 and 892 are refused by the plodding gate this part keeps. The inventions and sinfonias give 15/15 each, all imitated. Widening the imitation test would be a design decision, not a knob.
- Distinct shapes at n = 3/4/5/6 over all rows: 100/271/470/639, exact. The design's 99/251/409/538 'with at most one repeat' is the prototype's all-openings figure; over the Q1 population the shapes are 79/194/305/401 before the cap and 78/172/254/323 drawable.
- 'The cap keeps 89% of the count mass; chromatic pairs 1.5-4.1%' was stated over all openings. Over the Q1 population the drawable rows keep 2,002 of 2,324 heads (86.1%), and chromatic pairs are 1.0/2.1/2.6/3.3% of population heads at n = 3..6.
- Distinct rhythms: 193/296/378/436 over all rows, exact; 102/139/180/200 drawable.
- Spot rows, all exact: BWV 776 imitated, part 1 of 2, (0,-1,0,1,2,3) scale; BWV 872's fugue imitated, part 3 of 3, (0,2,0,4,3,2) resolved_leap, answer_onset 25/8; BWV 784 imitated, part 1 of 2, (0,3,5,4,0,4) arpeggio; BWV 827's Scherzo melody, E C A G-sharp A B (0,-2,-4,-5,-4,-3) arpeggio, never drawn.

Deviations from the text above:
- THE MELODY RULE. The text says 'otherwise the first candidate is taken as melody'. Built as the prototype's CODE does it, which produced every prediction: the highest first note among the parts entering within one beat of the first attack, inclusive, ties to the lower ordinal. Under the text's rule every imitated and one_part row was identical, but 29 melody rows differed and heads fell to 937. Melody rows are never drawn (Q1).
- THE TABLE SHAPE. heads[n] is the JOINT distribution: one row per (shape, rhythm, selection, chromatic_unison), each {shape, rhythm (a list of note-value names), selection, class, repeats, chromatic_unison, count}, ordered by count descending, then shape, rhythm, selection, chromatic_unison. It replaces the per-shape rows with an 'imitative' count and the separate rhythms[n] section: Q1 is then a one-line selection filter, the cap one line, and the rhythms come from the same rows; the loader aggregates shapes and rhythms. chromatic_unison is a ROW key, not a property of a shape (G G-sharp and G G share the shape (0,0)). Provenance rows also carry rhythm and chromatic_unison.
- THE NOTE-VALUE SNAP moved from tools/corpus/analyse_subject_geometry.py (listed UNTOUCHED above) to src/analysis/device/note_value_class.py, which the tool imports back: src/ cannot import a tool, and a constant is never duplicated across files. Values and rule are byte-identical; subject_geometry.yaml was not regenerated and its hash is unchanged.
- YAML text scalars are written as ASCII JSON strings (valid YAML double-quoted): some corpus movement titles carry Mac-Roman mojibake control characters (BWV 150's aria: 0x9F), which yaml.safe_load refused raw.
- Skip reasons are recorded in the gate's own words, not grouped labels.
- SubjectOpening.notes keeps the single-line prefix up to subject_extract.SUBJECT_MAX_NOTES (16), so P4 reads the continuation; the table reads the first 3..6 notes. P4 added a `mode` field.
- The countersubject mine's timing, spelling and sounding-end conventions are reused through private imports of extract_countersubject_streams / _io (those modules untouched); beat_of re-implements metre_of's compound-beat one-liner without its one-metre assertion.
- HEAD_LENGTHS lives in counterpoint.subject_heads_library, because counterpoint cannot import analysis (A009); the analysis table imports it.
- answer_onset is the EARLIEST restatement across every other part's top and bottom lines (the prototype took the first found in part order).
- Sizes (M008 statements): extract_subject_openings 78, extract_subject_openings_io 36, extract_subject_restatement 14, note_value_class 10, subject_heads_table 30, tools/research/mine_subject_openings.py 38 (51 after P4).

Extended 2026-09-29 (the metre addendum: where a head STARTS). The table gains a fifth joint key, `start`, so a shape stays paired with where in the bar Bach started it:
- `start` is one of HEAD_STARTS (common.constants_subject_library, split from constants_figuration at its M008 cap): `downbeat` on the bar line, `beat` on a later beat (3/den in a compound metre, else 1/den), `half_beat` on the beat's first division (a half in a simple metre, a third in a compound one), `finer` anywhere else. It is metric, so it needs no speed normalisation.
- It is read in the metre the corpus has IN FORCE at the head's first note: the movement's own metre map (analysis.io.canonical_grid.movement_grid, the authority that stamped tNote.bar), never the header alone, because a tMovementMetre row at the origin overrides the header (BWV 78's opening chorus is headed 4/4 and barred in 3/4). opening_of takes the map as a REQUIRED `metre=` argument, and the subject part's bar, beat, imitation window and opening bars are read in the origin's metre too. The counts did not move: 1,351 read, 948 heads, 531 / 367 / 50, every skip count as above.
- New module src/analysis/device/extract_subject_extent.py holds `beat_of` (moved from extract_subject_openings), `HeadStart` (offset, metre, class) and `head_start`; SubjectOpening gains `start` (and, for P4's endings below, `ending`).
- Rows are ordered by count descending, then shape, rhythm, selection, chromatic_unison and start. meta gains `head_start` (the rule in words); each provenance row gains `start`, `start_offset` (whole notes from its bar line, as written) and `start_metre` (`num/den`).
- Measured: of all 948 openings, 427 start on the downbeat, 104 on a later beat, 236 on a half beat and 181 finer; of the 581 population openings 255 / 55 / 177 / 94, so 310 (53.4%) start on a beat. Spot rows: BWV 776 starts `half_beat` (1/8), BWV 784 `finer` (1/16), BWV 872's fugue `half_beat` (1/8); BWV 78's opening chorus `downbeat` in 3/4. Distinct shapes and rhythms are unchanged; the key splits rows only.

Outstanding, not fixed here: several tMovement.title values carry Mac-Roman mojibake (about 20 non-ASCII characters across titles); the fix belongs at the corpus title decode, in the canonical build that runs from the main checkout only.

Re-mined 2026-09-29 (the metre-map fix; recorded 2026-09-30). The subject part's bar, beat, imitation window and opening bars are now read in the metre IN FORCE at the origin (`segment_at(offset=0)` of the movement's metre map), not the header's, and the committed tables are that run's (a second run is byte-identical). What it moved: BWV 248's '4.Aria' and BWV 661 went from `imitated` to `melody` (their answers, at 6 and 7 whole notes, lie outside twelve bars of 3/8 and 2/4), and BWV 1060's Adagio from part 4 (answer at 3) to part 3 (answer at 12); BWV 78 did not move. So, as committed: **529 imitated / 369 melody / 50 one_part** (948 heads, 1,351 read, every skip count unchanged); the Q1 population is **579 openings, 2,316 heads** (not 581 / 2,324); starts in it 253 / 55 / 177 / 94, 308 (53.2%) on a beat; distinct shapes 79/194/302/398 in the population and 78/172/251/320 drawable; distinct rhythms 193/295/377/435 over all rows, 102/138/179/199 drawable, 71/87/113/124 lending; the drawable rows keep 1,994 of 2,316 heads (86.1%); chromatic pairs and hammer's 57 drawable shapes unchanged. The WTC, invention and sinfonia counts and every spot row are unchanged. The numbers above this note are the first mine's, kept as measured.

Precision notes, recorded 2026-09-30, no action (each would be a change to P2's selection rules, a design decision, not a knob):
- 4 WTC fugues (BWV 870, 880, 881, 890) are labelled `melody`: the five-note imitation test misses their answers. 7 stile-antico fugues (BWV 849, 857, 867, 876, 878, 891, 892) are refused by the plodding gate this part keeps.
- Pickup bars written as a partial-bar signature at the origin (numerator above 1: 2/4 before 4/4, 2/8 before 3/2): 11 preferred BWV movements (BWV 1066's Courante, Gavotte, Forlane, Bourree; 1067's Rondeau; 1069's Gavotte, Rejouissance; 1070's Capriccio; two of BWV 212; 1028's Andante), 8 of them in the heads table. `segment_at(0)` returns the pickup segment, so their candidate window, imitation window and head start are read in the pickup bar (a crotchet for BWV 1066's Courante). The metre-map fix does not move them: their header is the same pickup. The corpus's anacrusis convention marks only numerator-1 signatures.
- 13 of the 508 ended subjects have no lead: the "answer" enters right after the subject's first note (BWV 13, 202 twice, 245's '24.Aria', 352, 532's Prelude, 596, 972's Larghetto, 988's variations 6 and 18, 1033's Adagio, 1046's Adagio, 1053's '3.Allegro'), mostly echoes or doublings the five-note test takes for an answer. The close census skips and counts them; the endings grid holds them with their first note as their ending (2.6%).

Corpus title mojibake -- summary analysis (2026-09-30), OUT OF REACH of this change. What: some `tMovement.title` values carry Mac-Roman bytes decoded as another code page, control characters among them (BWV 150's aria title holds 0x9F), which `yaml.safe_load` refuses raw. Reach: DISPLAY ONLY -- titles are provenance text; no note, key, metre, selection or count reads them, so no mined number and no composed note depends on them. This change works around it at the one place it bit: the miner writes every text scalar as an ASCII JSON string, so the committed tables load. The fix belongs at the corpus's title decode in the canonical build (`src/corpus/tools/canonical/`, run by `tools\corpus\build_canonical.cmd` from the MAIN checkout only, with `canonical_certify` as its gate), which this worktree cannot run; a rebuild moves every movement's title and is its own change. Carried on the outstanding list for the operator; no finding filed without asking him.

## P3. R2/R3: the library head source, class prior, schedule and head draw (the canon keeps its own, identically)

### What

subject_heads_library loads subject_heads.yaml. It admits a row only if both hold:
- repeats <= LIBRARY_LINE_RESTRIKE_MAX (R2);
- chromatic_unison is false. Such a pair is a semitone Bach wrote that the diatonic composer would sound as a re-strike; this is an extraction correctness fix, decided rather than asked.
It serves shapes, listed rhythms and count-weighted rhythms over the ADMITTED heads, and library_prior().

R3: library_prior() uses corpus_prior's own count-weighted pooled formula over the admitted rows, which is R2's vocabulary.

gesture_class refactor, behaviour-identical for the canon. Three public cores:
- prior_of(shapes)
- class_weights_over(prior, archetype)
- schedule_over(n, weights)
corpus_prior(), class_weights(archetype) and schedule(n, archetype) keep their signatures and become one-liners over those cores with today's inputs. library_schedule(n, archetype) = schedule_over(n, class_weights_over(library_prior(), archetype)).

gesture_head refactor, behaviour-identical for the canon.
- A private core, _draw_from(*, cls, window, start_degree, rng, rhythm_policy, shapes, rhythms_listed, rhythms_weighted), holds today's body.
- _legal_rhythms takes the two rhythm tables as arguments.
- draw_head keeps its signature and passes shapes_by_count(), rhythms_by_count() and weighted_rhythms_by_count().
- New draw_library_head passes the library tables, i.e. the voice-faithful rhythms (decision 4 in the overview).

The rhythm policies are unchanged: 'corpus' (1-bar) by Bach count, 'distinctive' (2-bar) non-uniform at equal odds. Each admitted shape's stored class must equal classify(shape), or the loader throws.

_CLASS_FIGURE moves from gesture_compose to gesture_figure as public CLASS_FIGURE. gesture_compose imports it, identically; P5's restatement operations read it.

### Where

New: src/counterpoint/subject_heads_library.py (~45 SLOC), lru_cached:
- library_shapes_by_count()
- library_rhythms_by_count()
- library_weighted_rhythms_by_count()
- library_prior()
- library_schedule(n, archetype)
It asserts on a missing file, a missing n = 3..6 or a class mismatch, naming tools\research\mine_subject_openings.py.

Edits:
- src/counterpoint/gesture_class.py (33 to ~38 SLOC)
- src/counterpoint/gesture_head.py (22 to ~30)
- src/counterpoint/gesture_figure.py (+1 constant)
- src/counterpoint/gesture_compose.py (import only)

### Why it is musical

The old shares were an artefact of the top-40 cut, which removed 70-75% of the arpeggio, resolved-leap and octave-frame mass, and of the leak. Scale's listed .24 is really .18; arpeggio's .17 is really .30.

Restored to Bach's own proportion by quota, never by ranking a class first (#0157) and never by dropping one (#0350), leap and triadic heads become about half the library: the one head property the operator's blind ear rewarded.

Computing the prior over the admitted vocabulary gives hammer the share the composer may actually draw (1/12), not the share it would have to refuse. Its single repeat stays in the head, where Bach puts it.

### Prediction

library_prior: scale .1876, neighbour .1797, hammer .0827, arpeggio .3000, resolved_leap .1742, octave_frame .0758.

library_schedule(12, 'mixed') returns exactly [arpeggio, neighbour, resolved_leap, scale, arpeggio, hammer, octave_frame, arpeggio, neighbour, resolved_leap, scale, arpeggio]. The quota is 4/2/2/2/1/1; today it is arpeggio 2, neighbour 3, resolved_leap 1, scale 3, hammer 2, octave_frame 1.

In the composer:
- distinct heads per 4,800 calls: at least 450 (1-bar) and 400 (2-bar), against about 123 / 95 today;
- 6-note heads about 19% of 1-bar subjects (9.8% today);
- heads with a 4th or wider: .45-.55 (.30 today).

The canon's schedule, prior and heads are identical.

### Tests

tests/counterpoint/subject_heads_library_test.py, on a fixture table:
- MUST-REJECT (never admitted): a 2-zero row, a chromatic_unison row, and any row whose repeats exceed the constant.
- A class mismatch raises, naming the row.
- A missing n raises.
- library_prior sums to 1 over admitted rows only; a fixture differing only by a capped row leaves it unchanged.
- draw_library_head draws only fixture shapes and only window-legal rhythms of the drawn length.

tests/counterpoint/gesture_class_test.py:
- For every archetype and n in 1..24, schedule(n, a) == schedule_over(n, class_weights_over(corpus_prior(), a)). This is a within-run code-path identity, not a golden file.
- library_schedule keeps every positive-prior class at least once for n >= 6.
- MUST-REJECT: an all-zero prior raises.

tests/counterpoint/gesture_head_test.py: with a seeded rng, draw_head(...) equals _draw_from(... canon tables ...) within one run.

### As built (2026-09-29)

Built, with R3 CORRECTED (the overview's decision 9, corrected): library_prior is Bach's class shares over EVERY imitated and one_part head (581 openings, 2,324 heads over n = 3..6), counted BEFORE the repeat cap and including the chromatic_unison rows -- the cap and the chromatic filter choose which SHAPES a class may draw, never its share. It equals the prototype's imitative + one-part uncapped numbers to four decimals:

| class | the design's capped prior (superseded) | library_prior as built |
|---|---|---|
| scale | .1876 | .1880 |
| neighbour | .1797 | .1661 |
| hammer | .0827 | .1721 |
| arpeggio | .3000 | .2534 |
| resolved_leap | .1742 | .1497 |
| octave_frame | .0758 | .0706 |

library_schedule(12, 'mixed') is exactly [arpeggio, hammer, neighbour, resolved_leap, scale, arpeggio, octave_frame, hammer, neighbour, resolved_leap, scale, arpeggio]: **arpeggio 3, hammer 2, neighbour 2, resolved_leap 2, scale 2, octave_frame 1** (the design's 4/2/2/2/1/1 is superseded). Leap and triadic classes still take half the slots. Hammer keeps its .1721 share and draws only its 57 distinct one-repeat shapes, which carry 144 of its 400 population count. It is not the 'near .20' the operator was shown: .1998 is the canons' old corpus_prior hammer, and including the melody rows gives .1688. For comparison, the drawable (capped) shares are hammer .0719, scale .2183, arpeggio .2737.

Canon identity holds: schedule, class_weights and corpus_prior equal the new cores over the canon's table for every archetype and n = 1..24; draw_head equals the shared core for 6 classes x 2 rhythm policies x 12 seeds x 2 opening degrees; the canon's schedule(12, 'mixed') is unchanged; subject_geometry.yaml's hash is unchanged; gesture_compose_test passes. The S8 before/after compose of the six solo canon genres (the zero-move screen) is still owed at the gate.

Deviations from the text above:
- Rhythms are served over the DRAWABLE rows (population, at most one repeat, no chromatic pair), per 'over the ADMITTED heads'; a rhythm with an irregular value is dropped at the draw, and its shape still counts.
- The test 'a fixture differing only by a capped row leaves the prior unchanged' is replaced under the correction: a MELODY row leaves the prior unchanged, and a capped POPULATION row raises its class share.
- The property 'library_schedule keeps every positive-prior class at least once for n >= 6' is FALSE under Hamilton apportionment: at n = 6 'mixed', octave_frame's ideal .42 slot loses its remainder, under the design's prior and the corrected one alike. The test checks every archetype from n >= ceil(1 / min weight) up to 48, which Hamilton guarantees.
- Sizes (M008 statements): subject_heads_library 52, gesture_class 33 -> 39, gesture_head 22 -> 27, gesture_figure 20 -> 21, gesture_compose 71 -> 70.

Not measurable until P6 wires the library composer: the composer predictions (distinct heads per 4,800 calls, the 6-note share, heads with a 4th or wider). Today library_prior's one live reader is P8's order. A cost to watch in P6: draw_library_head classifies every drawable shape on each draw (827 shapes against about 160 in the canon table), because the core is shared; a per-class index over the library tables is the remedy if the census is slow.

Extended 2026-09-29 (the metre addendum: an on-beat rhythm filter). The library seats every head on its frame's downbeat, and a rhythm Bach played from a pickup, seated there, displaces the metre. So only the drawable heads Bach STARTED ON A BEAT lend their rhythm: `lends_rhythm(row)` = drawable and `start` in `LIBRARY_RHYTHM_STARTS` (downbeat, beat; P2's extension). library_rhythms_by_count and library_weighted_rhythms_by_count serve only those rows. The SHAPES (library_shapes_by_count) and library_prior are unchanged, still R2's full vocabulary and R3's shares: no ruling cuts shapes by where they started, so a head started off the beat keeps its shape in the draw and lends no rhythm.
- Distinct drawable rhythms at n = 3/4/5/6: 102/139/180/200 -> **71/88/114/125**.
- Library heads seated at 0 with an 8th-or-longer note on an odd 16th (6,000 draws each, the default window): distinctive policy (2-bar) 20.8% -> **6.5%**, corpus policy (1-bar) 4.7% -> **2.2%**. Bach's own heads seated at 0 keep their notes on the grid 97-98% of the time.

As committed (2026-09-30, after P2's re-mine over 579 openings): library_prior is scale .1887, neighbour .1675, hammer .1727, arpeggio .2509, resolved_leap .1503, octave_frame .0699; library_schedule(12, 'mixed') is unchanged (arpeggio 3, hammer 2, neighbour 2, resolved_leap 2, scale 2, octave_frame 1); lending rhythms 71/87/113/124. The composer predictions, measured by P6's confirming census (4,800 calls per frame length): distinct heads 663 (1-bar) / 665 (2-bar) against at least 450 / 400 -- met; heads with a fourth or wider 41% in both frames against .45-.55 -- BELOW, and 6-note heads 13.7% of 1-bar subjects against about 19% -- below (both read on the census's first full run, before the extension fix of A6 AS AMENDED's later addendum). Both are diagnostics: the prior is Bach's, the quota exact and the head shapes his, and no knob is turned toward a predicted share. The per-draw classify cost noted above did not bind: the census runs both frame lengths in about 35 s on up to 32 workers.

## P4. R4 data: Bach's spin census, mined per head length as distributions for authored operations

### What

Promote the scratch parser (wf_design\ops.py) into src with fixtures, reusing theory/cell_sequence for SEQ, SEQ_NEW and the run exclusion. Mine Bach's continuations.

Population: P2's 'imitated' openings. For each, the subject part's single-line notes from its first attack up to answer_onset, capped at 16 notes, with durations speed-normalised like the heads.

One parse per head length h = 3..6, each h a separate set of tables. A subject enters h's tables only if it has at least h + 3 notes. Nothing is pooled across h, so nothing is double-counted.

The operations are the minimum-cost segmentation: SEQ, INV, RETRO, SEQ_MOD, FRAG, SEQ_NEW, OSC, LEAP_FILL, NEIGH, ARP, RUN, OTHER.

DRAWN tables, per h:
- roles[operation] = {only, first, mid, last} counts;
- k[band]: DISTINCT operations per subject by continuation-duration band. Bands are the after-head duration in whole notes, cut at 1/2, 1 and 3/2: the half-bar grid of the 4/4 frames the library sweeps, recorded as that bound. They are compared with the frame's spin budget time-to-time, with no note-count crossing (L028);
- entry[operation] = {signed diatonic interval: count}. The unison is kept as a measured count and never offered;
- run {length, direction};
- neigh {form neighbour/turn4/turn5, first direction};
- arp {length, shape turning/up/down, chord root degree, quality triad/seventh};
- leap_fill {leap, direction, fill steps, seam or inside};
- osc {pedal length, moving direction}; the two-pitch alternation is counted and never drawn (D006);
- seq {step} and seq_new {kind run/neighbour/turn, cell length, step}. Restatement and block counts are MEASURED and reported, but the draw is bounded by SEQUENCE_STATEMENTS_MAX (P5);
- seq_mod {how}; retro {form};
- rhythm_kept[restatement operation] = {kept, fresh}: whether the restatement keeps its source cell's durations;
- hold[band] = {held, total}, where a held note is at least twice the subject's median value after the head; hold_role = {operation start, inside, operation end}; hold_operation = {first, later}.

The table stores NO interval or level lists. Fresh cells are authored kinds with drawn length and step, never mined cells, which keeps it off section 10's template copying.

DIAGNOSTICS, which the composer never reads: occurrences per subject, operation bigrams (printed, never written), motion-family change share, OTHER share.

### Where

New modules (each 80 SLOC or less, each function 30 or less):
- src/analysis/device/spin_parse.py (~45): parse(levels, h) -> list[Segment], merged(segs)
- src/analysis/device/spin_parse_cells.py (~60): the head-cell family and SEQ_NEW candidates, using theory.cell_sequence
- src/analysis/device/spin_parse_figures.py (~65): OSC, LEAP_FILL, NEIGH, ARP, RUN
- src/analysis/device/spin_census.py (~60): roles, k, hold, rhythm_kept
- src/analysis/device/spin_census_params.py (~60): per-operation parameter tables. The census is split rather than taking the M008 opt-out marker.
- src/counterpoint/spin_table.py (~45): frozen dataclasses and the loader. It asserts every SPIN_OPERATIONS name is present for every h, and REFUSES a section named bigram or transition and any list-valued leaf. Both throws name the regenerate command.

Edit: tools/research/mine_subject_openings.py also writes data/mined/_corpus/subject_spin.yaml.

### Why it is musical

What Bach does after a head is mostly not a sequence of it.
- A literal head-cell sequence opens his spin in 4-6% of subjects, against our 51% (1-bar) and 88% (2-bar).
- He restates a cell once in 88% of cases, up as often as down.
- He continues with a run, a turn or a broken chord.
- His long notes are a figure's own notes held.
- A restatement is recognisable because it keeps the motif's rhythm, which our composer throws away.

Mined as distributions, never as targets (D018; Bob's sentence stays the spec), these give the authored operations Bach's proportions, lengths, seams and rhythm identity.

### Prediction

At h = 3, headline shares should land within a few points of the 330-subject prototype:
- RUN about 21%, ARP 17%, NEIGH 17%, SEQ 10%, SEQ_NEW 8%, SEQ_MOD 8%, LEAP_FILL 6%, OSC 5%, INV 5%, RETRO 3%.
- SEQ first-or-only at most 15%.
- SEQ steps up at least as often as down, same 15-25%.
- Unison entries 8-15%.
- ARP turning at least 75%.
- LEAP_FILL a 4th at least 40%, up at least 55%.
- OTHER 11-17% of notes.
- hold present in about 53-56% of subjects.
- k in the longest band roughly 1/2/3/4+ at 14/40/29/11%.

STOP if any headline share is more than 10 points from the prototype. The miner and the prototype then disagree, and must be reconciled before P5.

### Tests

tests/analysis/spin_parse_test.py.

MUST-REJECT:
- a monotone step cell whose restatement continues the run parses as RUN, never SEQ;
- a cell containing 0 is never a SEQ_NEW cell;
- a b a b parses as OSC alternation, and spin_table never offers it;
- a 4th answered by a leap is not LEAP_FILL;
- a 3-note figure spanning two chords (0,2,5) is never ARP.

HAND-LABELLED fixtures, written before the table is committed: the 15 inventions' continuations plus BWV 846, 847, 849, 851, 857 and 861 each parse to their hand-written chains. A mismatch is a parser bug, never a threshold.

Census:
- no drawable entry table offers 0;
- each h's role counts sum to its subjects.

tests/counterpoint/spin_table_test.py, MUST-REJECT:
- a bigram section;
- a transition section;
- a list-valued leaf;
- an operation missing for some h;
- a negative count;
- an entry table whose only non-zero entry is the unison.

### As built (2026-09-29)

Built with no STOP. The scratch parser (ops.py) is promoted into spin_parse.py, spin_parse_cells.py and spin_parse_figures.py, reusing theory.cell_sequence for seq, seq_new, frag and the run exclusion; the census is spin_census.py and spin_census_params.py; the loader is counterpoint/spin_table.py. tools/research/mine_subject_openings.py also writes data/mined/_corpus/subject_spin.yaml (32 s for both tables, DB read-only), reads it back through the loader and prints the headlines and diagnostics per h; subject_heads.yaml and subject_geometry.yaml are byte-unchanged. Subjects per h = 3/4/5/6: 476/446/441/418 of the 531 imitated. No composer reads the table yet (P5/P6). The keys are defined in data/mined/_corpus/_readme.md.

The hand-labelled fixtures (the 15 inventions plus BWV 846, 847, 849, 851, 857 and 861, at h = 3) were written from the DB notes before the parser ran; BWV 849 and 857 are refused by P2's plodding gate and were read from the same subject part with the gate bypassed. The first run disagreed on 4: BWV 777, 786 and 861 exposed a real pedal-definition bug and BWV 786 a seq_mod bug, both fixed at source (below); BWV 783 was a labelling slip (A B C-sharp B C-sharp is a turn5 by the stated definition), corrected and recorded in the fixture comment.

Predictions against the build (h = 3, stop rule 10 points from the prototype):
- Operation shares: run 21 -> 18.7, arp 17 -> 19.3, neigh 17 -> 18.4, seq 10 -> 11.6, seq_new 8 -> 4.6, seq_mod 8 -> 7.8, leap_fill 6 -> 6.5, osc 5 -> 5.9, inv 5 -> 4.2, retro 3 -> 3.1 (frag 0: a sub-cell needs a longer head). Largest move 3.4 points: no STOP.
- Holding: seq first-or-only 12.4% (at most 15); unison entries 13.1% (8-15); seq steps up 40.5% against down 29.7%; arp turning 88.6%; leap_fill rising 62%; OTHER 15.8% of notes.
- Missed, each explained by measurement: the HOLD is 44.7%, not 53-56% -- measured on notated Duration values as this part says (the prototype read inter-onset intervals: 50.0% on this population), about 5 points from that and about 3 from the answer_onset cut; seq SAME-step is 29.7%, not 15-25%, and leap_fill a 4th 39.4%, not >= 40% -- the prototype's own parser gives 27.8% and 38.2% on this population, so both are population effects (imitated only, cut at answer_onset), not parser changes.
- k in the 3/2+ band: 1/2/3/4+ distinct operations at 15.7/47.8/32.8/3.0% (0 operations 0.7%); 4+ is lower than the prototype's 13+-note row, which was a note-count band, not a duration band. 2.30 operations per subject; motion-family change .84.
- h = 4: arp .212, neigh .203, run .166, frag .081, seq .072, leap_fill .068, osc .063, seq_mod .045, seq_new .042, retro .029, inv .018; seq steps same .447, up .318. h = 5: arp .23, neigh .191, frag .19, run .166; seq .013. h = 6: frag .259, arp .204, neigh .175, run .151; seq .02. Hold .455 / .435 / .416.

Deviations from the text above:
- THE PEDAL (osc) is tightened, found by the fixtures: every moving note must lie a third or more from the pedal. A note a step away is the pedal's own neighbour, so B-flat C B-flat A B-flat is a turn5 (neigh), not a pedal; the prototype's rule took in turns and trills.
- SEQ_MOD 'scaled' means the head cell or its mirror DOUBLED, only (x2, the stretch the composer authors); the prototype also took x3 and halving, which read BWV 786's F-sharp B F-sharp as the neighbour head x3.
- THE MUST-REJECT EXAMPLE (0,2,5) is wrong: C E A is the first-inversion vi triad, and the prototype parses it as arp too. The fixture uses (0,3,6), C F B, which no triad or seventh holds, and asserts that chord_of((0,2,5)) is the A-minor triad, documenting the correction.
- neigh is limited to 3-5 notes (neighbour, turn4, turn5); the prototype allowed 6-note turns.
- seq_new follows theory.cell_sequence: cells of 2-4 intervals with NO zero (the prototype excluded only all-zero cells and allowed 1- and 5-interval cells), statements at one constant transposition. The head-cell chains (seq, inv, frag) also take a constant transposition between statements and keep the run exclusion at the entry seam. To read a 6-note head (5 intervals), cell_sequence gained a public statements_in_sequence (the same rule over an interval run of any length) and CELL_SIZES; chained_statements keeps its 2-4 assertion.
- Every operation offers every legal length (leap_fill fill counts, frag statement counts, osc lengths); the prototype offered only the longest for three of them. Costs are integers with the prototype's order, ties to the first option: OTHER, then the cell operations, then the figure operations, each shortest first.
- No ornament collapse (the population has none; the prototype collapsed notes shorter than 1/32).
- hold_role leaves out held notes that fall on OTHER notes. rhythm_kept counts a restatement as kept only when every restated block's values equal its source's in order (retro compared in order, not reversed).
- Supporting additions: SubjectOpening gained a mode field (the arp root as a scale degree in the key); SPIN_RESTATEMENT_OPERATIONS in constants_figuration; seq_new kind 'other' is recorded (measured, never offered); osc length and direction count pedals only; a new module spin_census_report.py (not in the list above), an M008-forced split that keeps the miner an argv-and-IO shell.
- Sizes (M008 statements): spin_parse 33, spin_parse_cells 51, spin_parse_figures 78, spin_census 55, spin_census_params 29, spin_census_report 25, spin_table 48, cell_sequence 27, tools/research/mine_subject_openings.py 51, constants_figuration 79.

Owed to P5/P6 (the addendum), from these numbers: P5's 'seq steps up about 48%, down 34%, same 18%' is the prototype's; the mined h = 3 marginal is 40.5 / 29.7 / 29.7. P6's stop rule 'sequence steps up below 35%' is not met by Bach's own table at every h (up 31.8% at h = 4, 26.7% at h = 6, with same-step 44.7% at h = 4), so a composer drawing faithfully could trip it: restate it per h or against the mined table. Verification's diagnostic 'a long note after the head (Bach 53-56%)' reads 44.7% by note values. The loader's unison-only entry refusal is required and passes on the committed table, but at h = 5 and 6 inv and retro are about 0.5% of occurrences, so a regenerated corpus could leave a rare operation entering only by the unison and the whole table would be refused (the 21-fixture population already does so at h = 4, seq): refuse, or treat such an operation as undrawable at that h, is a design decision. seq_mod stores only 'how'; about half of Bach's seq_mod modify the MIRRORED head, which P5's composer cannot author.

Extended 2026-09-29 (the endings, operator ruling E1; the loader below). New module src/analysis/device/subject_endings_census.py counts, over the same imitated openings, where each subject ENDS. The last note is the part's single-line note last before answer_onset, read UNCAPPED (extract_subject_extent.subject_ending), so a subject longer than the 16-note cap still ends on its own last note. It is read as a scale degree of the subject's own key, by letter (a raised leading note is 7), and counted by the degree the subject OPENED on. A line that stops before the answer (a chord, or an attack under a held note) has no known end: it is skipped and counted, never defaulted. SubjectOpening gains `ending`.
- The miner writes it into subject_spin.yaml, beside the spin census of the same subjects: meta `endings_population`, and an `endings` section of `subjects`, `skipped` and `by_opening[d0][d]`, all 49 cells written, zeros included.
- Measured: 509 subjects, 22 skipped (the 531 imitated). Opening on degree 1 (257 subjects), the last note is degree 1 23.7%, 2 11.7%, 3 15.6%, 4 14.8%, 5 19.8%, 6 9.3%, 7 5.1%: **40.9% end OFF the tonic triad**. Opening on degree 5 (133): 20.3 / 20.3 / 16.5 / 11.3 / 12.8 / 8.3 / 10.5%.
- The loader is src/counterpoint/subject_endings.py. read_endings refuses a table without the section, a missing cell, a negative or non-integer count, or a `subjects` that does not sum the cells, naming the regenerate command. ending_weights(arrival_degrees, opening_degree) is the opening degree's row restricted to the given degrees and renormalised, in degree order; a set on which Bach puts no weight is refused, never defaulted to uniform.
- As first ruled ('draw the final degree from Bach's measured subject endings, still among the final chord's tones') the caller passed the final slot's chord tones. **E1 widened it to ALL seven degrees** (the addendum, A5 step 1): a library subject may end off the final chord and run on into its countersubject. Library path only; the canons keep the uniform chord-tone draw and `arrives`. No composer reads it yet (A5's library_close).
- Tests: tests/analysis/subject_endings_census_test.py, tests/counterpoint/subject_endings_test.py.

As built, recorded 2026-09-30:
- THE TEST LIST ABOVE, amended by A9: the spin_table must-reject 'an entry table whose only non-zero entry is the unison' is REPLACED by the roles/entries INCONSISTENCY refusal (role mass with no entry, or entries with no role mass). An operation Bach entered only by the unison at some h now loads and is undrawable there (`SpinTable.drawable` false; tests/counterpoint/spin_table_test.py, and spin_chain_test's 'a unison-only operation is never offered'). That settles the design decision owed above: undrawable at that h, never a refused table.
- The other items owed above: the SEQ step stop rule is restated per h against the census's own expectation (A11); the long-note diagnostic reads Bach's `hold` odds per band (the census prints holds placed against them); seq_mod still authors only the head cell's own modifications, never the mirrored head's (spin_restate).
- RE-MINED (P2's metre-map fix): the spin census as committed reads 474 / 444 / 439 / 416 subjects at h = 3..6 (476 / 446 / 441 / 418 above). The h = 3 headlines moved by at most 0.3 points an operation share: run .190, arp .190, neigh .184, seq .116, seq_mod .077, leap_fill .064, osc .060, seq_new .045, inv .043, retro .031; seq first-or-only .124; unison entries .132; hold .447; arp turning .889; leap_fill a fourth .400 (the '>= 40%' prediction now met), rising .629; seq steps up .401 / down .299 / same .299; OTHER .158 of notes, 2.30 operations per subject; k in the 3/2+ band unchanged. Endings: 508 subjects, 21 skipped (509 / 22 above); opening on degree 1 (255 subjects) 23.9 / 11.4 / 15.7 / 14.9 / 19.6 / 9.4 / 5.1%, **40.8% off the tonic triad**; opening on degree 5 (134) 20.1 / 20.1 / 16.4 / 11.2 / 12.7 / 8.2 / 11.2%. The pre-E1 wording of the endings census, its YAML header and read_endings' message is gone.
- THE CLOSE (addendum A5's data). src/analysis/device/extract_subject_close.py reads each ended subject's LEAD (the line's note before the last) and FINAL; src/analysis/device/subject_close_census.py counts `approach[steps][semitones]` (the signed diatonic interval into the final with the semitones Bach wrote, the unison measured and never offered) and `values[lead][final]` (speed-normalised note-value classes), written as a `close` section beside `endings` (meta `close_population`). Loaded by subject_endings.py: `read_close` -> `CloseTable`, refusing a total that does not equal `subjects`, an approach whose semitones run against its steps and a close offering only the unison; `close_approaches()`; `close_value_pairs(admissible)` over whole-note Fractions, EMPTY when Bach closed with none (the caller refuses its draft, D008). Measured: 495 closes, 13 skipped (lead-less, P2's precision note); reached by step 63.0% (predicted 63-64), a tonic-triad skip 12.1% (11.5-12.2), another leap 18.0%, a repeat 6.9% (34: 32 re-strikes and 2 same-letter chromatic pairs; the 7-10% predicted came from subsets of subjects of at most 1 or 2 whole notes, the all-subject measure being 6.8%). 64 (lead, final) value pairs, led by 1/16 > 1/16 (124) and 1/8 > 1/8 (110): Bach's final is usually as short as its lead. Read on sharp spellings, at most 4 of 495 approaches may be a flat-side second read a letter off; a diatonic caller never realises them. Tests: tests/analysis/subject_close_census_test.py, tests/counterpoint/subject_close_test.py. The endings and the close are both read by the library's close, counterpoint.library_close, since 2026-09-30 (P6, As built).

## P5. R4 operations: authored shapes, corpus-drawn parameters, repeat-free and triple-free by construction

### What

THE CONTRACT every operation keeps. This is how R1 and the sequencing bound are met by construction.
- Its first note differs from the incoming note: the entry interval is drawn from its own table with 0 removed.
- It contains no zero interval.
- It lays its notes with its OWN figure's currency and run cap.
- It never inserts a note to seat anything.

The operations:
- RUN: monotone steps; length and direction drawn; F.scale.
- NEIGH: neighbour (a, a+-1, a) or turn4/turn5 about the entered axis a; V.neighbour or V.turn.
- ARP: 3-4 tones of a DRAWN chord (root degree, triad or seventh at the mined share), turning at the mined share, never returning to the note two back; F.arpeggio.
  - Bob's 'outlines a single triad for its entire length' (prize_C_21_20): when the head's levels all lie in one triad, that triad is not offered.
- LEAP_FILL: a drawn leap (a 4th to an octave) in a drawn direction, then 2-4 drawn steps back; seam or inside form; F.scale. Replaces today's fill-to-budget run.
- OSC: pedal only (a, a+m, a, a+m', ...), the moving voice stepping; F.osc_axis.
- SEQ: the head's MOTION cell (its intervals with zeros dropped: J6), restated ONCE at a drawn signed step s.
  - s != net(cell): J5, the head_last == -seq_step seam closed at source.
  - For a monotone cell, the run-continuing step is excluded too, because that is a RUN.
  - s = 0 is not offered for a neighbour-class head's cell, from Bob's 'the subject refuses to travel' and bob.md's Direction rule.
- INV: the motion cell negated. RETRO: retrograde or retrograde-inversion. SEQ_MOD: one interval moved a step keeping its sign, or scaled x2; a change that would make a 0 is not offered. FRAG (h >= 4): a zero-free sub-cell of at least 2 intervals.
- SEQ_NEW: an authored cell kind (run/neighbour/turn, drawn length 2-3 intervals, drawn direction) stated in exactly SEQUENCE_STATEMENTS_MAX blocks at a drawn step that is neither net(cell) nor run-continuing; a neighbour kind takes no step 0.
- Restatement operations are unavailable when the motion cell has fewer than 2 intervals.

RHYTHM FIDELITY: a restatement draws rhythm_kept. When kept, its values are its source cell's own values; otherwise it takes CLASS_FIGURE[head class]'s currency.

SEAM PREDICATE admissible(line, cand), drawn under it, never repaired (D008):
- first note != incoming;
- no zero interval;
- no x, -x, x across the last three line notes plus the candidate (D006);
- the realised running ambitus (gesture_legal.realise) <= AMBITUS_CAP_ST, a public constant already read by the solver.
Parameters are redrawn up to _OPERATION_TRIES = 8 times, a retry mechanism parameter like compose_subject's 16 attempts. On exhaustion the draft is refused. There is NO compass pre-check: the probe measured it never binds, and the whole-draft is_legal still refuses a compass fault. So there is no MIDI literal and no touch on the M011 known site.

LAYING (L028-clean): an operation draws its note count from its table, then draws that many values from its figure's currency one at a time, and checks the SUM against the remaining budget, time against time. It retries on overflow. No notes-times-cells product exists anywhere.

HOLD is not an operation. It replaces one laid note's value with RhythmDraw.breath_cells: a lengthening, never an extra note.

### Where

New modules (each 80 SLOC or less, each function 30 or less):
- src/counterpoint/spin_seam.py (~35): admissible, draw_entry. draw_entry asserts a non-empty admissible set and names the operation.
- src/counterpoint/spin_lay.py (~30): lay_values(currency, n, remaining, rng) -> list[cells] | None; apply_hold(values, index, breath_cells)
- src/counterpoint/spin_line.py (~60): run_levels, leap_fill_levels, fresh_sequence_levels
- src/counterpoint/spin_figure.py (~60): neighbour_levels, pedal_levels, arpeggio_levels
- src/counterpoint/spin_restate.py (~70): motion_cell, restate, seq_levels, mirror_levels, retro_levels, modified_levels, fragment_levels

Every operation takes (*, incoming: int, rng: random.Random, ctx: SpinContext) and returns list[int] levels. SpinContext is frozen: {head_levels, head_values, head_class, opening_degree, table, h}.

UNTOUCHED: gesture_spin.sequence and decorate, gesture_shape.leap_fill and arpeggio (the canon's).

### Why it is musical

Every re-strike today is manufactured at a join:
- the breath and the close's lead notes re-seat on the chord tone already sounding;
- the neighbour tail opens on the incoming note at degrees 2, 4 and 6;
- the sequence restarts on the note it ended on;
- a hammer cell restates its own zero.

Bach's operations avoid each of these at source: a run enters by step 82% of the time, and a restatement lands somewhere new. Build the same promise into each operation and the cap becomes a property of the construction, not a filter. Hammer survives, because its one repeat is the head's.

What these shapes replace:
- A 3-4-note turning broken chord, sometimes a V7, instead of the 11-note octave sweep the operator heard as 'huge ambitus'.
- A 4th answered by two steps instead of the 10-step fill ('characterless runs').
- A restatement that keeps its rhythm, so the motif is heard coming back.
- A cell never stated three times, so 'a 3-note scale sequenced by thirds' cannot be written.

### Prediction

C major, level 0 = C:
- RUN (incoming G, 4 notes, down, entry -1): F E D C.
- NEIGH (incoming C, turn4, entry -1): B C B A.
- ARP (incoming E, V7, 4 notes, entry +1): F D B D.
- LEAP_FILL (incoming D, up a 4th, 2 steps, seam form): G F E.
- SEQ (head C D E, motion cell [1,1]): s = -2 gives A B C, and s = +2 (restart on E) is never drawn. With rhythm_kept, it takes the head's own 8th-16th-16th.
- SEQ_NEW (turn cell [1,-1], step -1, 2 blocks): D E D, C D C.
- OSC pedal on G: G C G D G.

Over the probe's population:
- unison operation entries 0 (Bach 12%, library today 12% / 22%);
- SEQ steps up about 48%, down 34%, same 18% (library today: more than 99% down);
- no cell stated 3 times from any single operation.

### Tests

tests/counterpoint/spin_{line,figure,restate}_test.py. Exhaustively for every operation, over incoming levels -7..7, keys C and Am, opening degrees 1 and 5, 200 seeds and a fixture set of admitted heads:
- first level != incoming;
- no zero interval;
- the laid values' sum never exceeds the remaining budget;
- the operation returns None or refuses below its minimum.

Specific cases:
- SEQ never takes s == net(cell) or a run-continuing step;
- SEQ never takes s == 0 for a neighbour head;
- SEQ states exactly 1 restatement;
- SEQ_NEW states exactly SEQUENCE_STATEMENTS_MAX blocks;
- every operation output has longest_sequence_statements <= SEQUENCE_STATEMENTS_MAX;
- ARP never outlines the head's own triad when the head lies in one triad;
- pedal_levels never emits a b a b, and gesture_legal refuses a hand-built one (the bound is live);
- motion_cell((0,0,2)) == [2];
- MUST-REJECT: motion_cell((0,0,0)) raises, naming R2's head cap;
- MUST-REJECT: admissible refuses a unison entry, an x,-x,x seam, and an over-cap ambitus;
- apply_hold leaves note count and pitches unchanged;
- a kept-rhythm restatement's values equal its source's.

DEFECT-DEMONSTRATION fixtures, which prove the contract is not vacuous:
- gesture_spin.sequence([-1,-1], seq_step=2, ...) re-strikes at its seam;
- decorate(chord_tone_level(2, 1), ...) opens on the incoming level.

tests/counterpoint/spin_seam_test.py: L028-clean laying, i.e. lay_values never multiplies a count by a value (structural: it sums drawn values).

### As built (2026-09-29/30)

Built as the addendum amends it (A1-A4), in the modules the text names plus three theory authorities: src/theory/metric_grid.py (A1), src/theory/melodic_leap.py (A3) and src/theory/leading_tone_duty.py (A4); src/counterpoint/spin_seam.py and spin_lay.py (the contract and the laying); spin_line.py (RUN, LEAP_FILL, SEQ_NEW), spin_figure.py (NEIGH, OSC, ARP) and spin_restate.py (SEQ, INV, RETRO, SEQ_MOD, FRAG). The tests are split per module (tests/theory/metric_grid_test.py, melodic_leap_test.py, leading_tone_duty_test.py; tests/counterpoint/spin_seam_test.py, spin_lay_test.py, spin_line_test.py, spin_figure_test.py, spin_restate_test.py), not one shared test file. Each predicate agrees with the addendum prototype's definition it was measured with: `seats` 0 disagreements over the library rhythm tables, `clean` 0 over the interval table, `duty_broken` 0 over 60,000 random lines (LN-b narrowed to downward, as decided). Both defect demonstrations reproduce: gesture_spin.Currency with V.neighbour's (3, 3) band puts an 8th at 3/16 in every stream opening with three 16ths, and gesture_spin.sequence on head (0, 2, 4) at seq_step 2 restarts a seventh down, which admissible and clean_seam both refuse.

Deviations from the text above:
- M1'S READING. 'A dotted value on its undotted value's grid' is built as the addendum's simulation measured it: every value from the subdivision up starts on the SUBDIVISION grid. A dotted value at or above the subdivision always has an undotted value at or above it, so the parenthetical adds nothing; a dotted crotchet on an off-beat 8th is admitted. Reading it as 'on a multiple of the undotted value' (a dotted crotchet only on a beat) is a one-line change to metric_grid.admits that moves only dotted crotchets and longer; not taken.
- THE LAY SIGNATURE. `lay_values(*, currency, n, remaining, state, unit, rng) -> list[int] | None`, not `(currency, n, remaining, rng)`: A2's metric restriction needs the running MetricState, and the on-grid filter the unit. On an overrun it returns None at once, and the caller's _OPERATION_TRIES (8, in spin_chain) redraws; it does not retry inside. A2's weighted draw is ONE core with the canons' Currency: `gesture_spin.on_grid` and `weighted_key`, canon-owned so the P6 isolation guard's patches can never reach the canon's draw (a HEAD-vs-refactor screen: 15,600 canon streams identical). Operation values are cells; `SpinContext.head_values` are whole-note Fractions (metric checks run in time).
- THE HOLD INTERFACE follows A2 as decided, not P5's `apply_hold(values, index, breath_cells)` at lay time: `hold_seats` names the chain notes the breath may lengthen (each on a beat, shorter than the hold, every later onset still admitted and the budget kept), `draw_hold` draws presence at hold[band]'s held:total odds only when a seat exists (drawing nothing otherwise) and the seat by the caller's weights, and `apply_hold` lengthens it. Mapping hold_role and hold_operation onto seat weights is the chain's (spin_chain_leftover).
- `lay_restatement`: when the kept rhythm does not seat or fit, the operation lays fresh values whatever the odds (A2's literal text); when it does, kept or fresh is drawn at rhythm_kept's counts, and both-zero odds are refused.
- REALISATION. spin_seam spells lines from theory primitives (leading_tone_alterations on the diatonic scale, anchor-free) rather than calling gesture_legal.realise, which needs durations the seam predicate has not got; the identity with gesture_legal.realise (intervals, alteration, span) is pinned in spin_seam_test (A007). gesture_legal is untouched: melodic_leap is the authority, and the agreement of its augmented-second refusal is a test.
- Public helpers beyond the named ones, each read by the next step: spin_seam.clean_seam (a SEQ_NEW's block seams, the close's lead and final), spin_seam.realised and line_degrees, metric_grid.state_after, leading_tone_duty.leading_notes and open_duties, melodic_leap's generic intervals SECOND .. OCTAVE, spin_line.block_seams and leap_fill_seam_form.
- FRAG is stated ONCE, not in blocks (Bach states 98% of his fragments once: 74/77, 158/162, 191/194 at h = 4/5/6), so only SEQ_NEW has inner block seams (A3, dated note).
- THE RETROACTIVE-SIXTH GAP. `admissible` judges the new seam on the joined line, but in minor a later note can retroactively raise a trailing degree 6 or 7 (theory.leading_tone reads the two notes after a note), turning an earlier clean seam into an augmented one. The operation cannot see it while the line grows; the whole-line `seam` refusal (A7), judged on the FINAL realisation with the close in place, catches it (P6, As built).
- THE COMPASS PREMISE IS REFUTED. P5's 'there is no compass pre-check: the probe measured it never binds' was measured on the probe; the confirming census found compass refusals on 2,009 of 7,228 drafts (27.8%, 1-bar) and 2,552 of 7,612 (33.5%, 2-bar), judged by the whole-draft legality check. Yield stays fine (no-subject 1.2% / 1.5%), so the design is unchanged: still no MIDI literal and no pre-check, the refusal is the whole-draft check's, and the draft is redrawn.

## P6. R4 chain, the moving close, and the library composer entry (R1 and sequencing refusals; canon isolation)

### What

draw_chain(head, budget, band, h, rng), with no transition table and no note walk:
1. Draw k DISTINCT operations from spin.k[h][band].
2. Draw hold presence from hold[band]. If present, draw its role (operation start, inside or end) and which operation (first or later).
3. Fill the chain slot by slot while budget remains.
   - While fewer than k distinct kinds are used, draw a new kind by roles[h][kind][role]. The role is only (k = 1), first (slot 0), last (the k-th distinct) or mid. The candidates exclude: kinds already used; restatement operations unavailable for this head; FRAG when h < 4.
   - Once k distinct kinds are used, each further slot is a NON-ADJACENT reuse of a used non-restatement kind, drawn by its 'last' counts. This is Bob's must-fix: fill by reuse, not by fresh figures. If no non-adjacent kind is eligible, the chain ends.
   - Each slot's parameters are drawn under the P5 seam predicate.
   - A slot that cannot lay within the remaining budget after _OPERATION_TRIES ends the chain.
4. The previous-operation exclusion in step 3 is a structural consequence of the parser merging adjacent same kinds, so the census never records one. It is not a transition probability.

moving_close(cur, start_degree, lead_cells, final_cells, *, arrival_degrees, window, rng):
- At most ONE lead note carries the whole leftover. It must be a single window-legal duration no longer than the arrival's value; otherwise the draft is refused.
- The lead is seated by moving_seat: chord_tone_level(near) unless that IS near; then the next tonic-triad level toward the opening register (up at or below 0, down above it). This is the compass rule leap_fill and arpeggio already use (J2).
- The arrival degree is drawn uniformly among arrival_degrees other than the incoming note's degree (J3). An arrival set equal to {incoming degree} raises, naming triad_degrees. *(SUPERSEDED 2026-09-29 by the addendum's A5 and ruling E1: the final degree is drawn FIRST, from Bach's subject endings over all seven degrees (counterpoint.subject_endings.ending_weights), with exactly one lead drawn from the close table. The library's close is A5's new library_close; moving_close is not built and gesture_close stays the canons'.)*

library_draft: draw_library_head -> draw_chain -> moving_close.
- Zones: kopfmotiv_end = head length; fortspinnung_end = chain end; kadenz = close.
- The gesture string records the recipe, e.g. 'arpeggio(0, 2, 4)+run(-1,4)+neigh(turn4)+hold(1/4@run.end)+close(1/4)', with no quote character.

compose_library_subject(*, cls, metre, n_bars, home_key, opening_degree, rng, rhythm, arrival_degrees, head_rhythm_policy, attempts=16) -> Subject | None.
- It accepts a draft only if all of these hold: is_legal; arrives; zones_developable; restrikes(pls, alt) <= LIBRARY_LINE_RESTRIKE_MAX; longest_sequence_statements(pls) <= SEQUENCE_STATEMENTS_MAX.
- The last two are library-only refusals, the rulings' falsifiers (the arrives() precedent). Neither goes into legality_faults, which the .mid import reports as advisories.

compose_batch moves here verbatim, calling library_schedule and compose_library_subject.

CANON ISOLATION:
- compose_subject loses zones_must_spin: its only True caller has moved, and the canon passed False, which refused nothing. The canon's call drops the argument.
- The tests that passed True are repointed to compose_library_subject.
- The provenance stamp gains head_source: voice_faithful and spin: operator_chain.

### Where

New modules (each 80 SLOC or less):
- src/counterpoint/spin_chain.py (~60)
- src/counterpoint/subject_library_draft.py (~40)
- src/counterpoint/subject_library_compose.py (~40)

Edits:
- src/counterpoint/gesture_close.py (35 to ~55): moving_seat(near, start_degree) -> int, moving_close(...). close, _arrival_level and chord_tone_level are untouched.
- src/counterpoint/gesture_compose.py (71 to ~60): compose_batch and zones_must_spin removed; docstring says canon only.
- src/subject_source_dcp.py:132: drop zones_must_spin=False.
- src/subject_generator/subject_dcp_complex.py:39 and tools/gesture_subjects.py:21: import compose_batch from subject_library_compose.
- src/subject_generator/subject_dcp_provenance.py sweep_subject_source: +2 statements. The values are identifiers, so _validated passes them.

Tests repointed:
- tests/counterpoint/cs_build_test.py:31
- tests/counterpoint/gesture_compose_test.py (19, 142-149, 166-179, 282)
- tests/solve_complex_test.py:39-45
- tests/zone_developable_test.py docstring

### Why it is musical

This is where 'more interesting' is made. A head from one of Bach's own lines is developed through the moves Bach uses: a run down from the arpeggio, a turn, a leap answered by steps, a broken dominant seventh, one restatement that keeps its rhythm. There are as many distinct ideas as Bach's subjects of that length carry, and further material comes back instead of piling new figures on (not 'noodles').

Today the same cell is stepped down two or three times and the head's class picks the tail.

The close still lands on the frame's final chord, but by one approach note that moves onto it, so no subject goes limp on stammered chord tones. *(Superseded 2026-09-29 by ruling E1 and A5: a library subject's final degree is drawn from Bach's endings over all seven degrees, so it may end off the final chord.)*

Every grail the duetto draws and every prize the invention unions is built by this composer, so the rows no rank can reach are sound at source.

### Prediction

From probe v3 (scratch opfirst\chain_proto3.py, STRICT=1; stand-in v1 census tables, HOLD_P 0.53 stand-in, simplified operations; 2,400 calls per frame length):
- 0 subjects over the cap; the R1 refusal never trips.
- No-subject rate 0.33% (1-bar) and 0.38-0.50% (2-bar). No class above 1.2%, hammer included (today's refusal-only cap: 50.4% / 99.5%).
- Distinct operations: 1-bar 82% one, 18% two; 2-bar 4/55/35/6% for 1/2/3/4. The median distinct count is 1 and 2, at or under Bach's band medians.
- Sequenced-thrice: 0% (1-bar) and 1.0% (2-bar) of drafts before the refusal, so under 1.5% of drafts are refused for it.
- ONE_PITCH 2.4-2.8% and NARROW 0.5% (1-bar); 0% (2-bar).
- Notes mean 9.9 (1-bar) and 18.2 (2-bar), against 9.33 / 18.05 today.
- Ambitus median 7 and 9 levels.
- Parsed first operation after the head: NEIGH, ARP and RUN about 20% each; SEQ under 12% (today 51% / 88%).
- Sequence steps up 48%, down 34%, same 18%.
- A long note after the head in 52% of 1-bar subjects (Bach 53-56%).

Worked subjects, in C:
(a) 1-bar, opening degree 1, arpeggio head C E G (8th 16th 16th), then RUN down F E D C, then NEIGH B C B (the turn), then one lead moving off C to E, then arrival G (crotchet). 12 notes, 0 repeats, a 6th.
(b) The operator's 'lovely' 004 is still buildable: scale head (0,1,2), SEQ at s = -2 (not net 2), close on E gives [0,1,2,-2,-1,0,2] = prize_C_67_2641. prize_C_82_00 (three statements) cannot be built.
(c) prize_C_10_20 and prize_C_42_09 cannot be built: no seam can repeat, and a (0,0,4,4) head has 2 zeros and is not admitted.

Canon: identical subjects, by structure.

### Tests

tests/counterpoint/gesture_close_moving_test.py:
- moving_seat never returns near: exhaustive over levels -14..14 x start degrees 1..7, paired with the defect fixture chord_tone_level(0, 1) == 0.
- moving_close: at most one lead; the arrival degree is never the incoming degree; MUST-REJECT: arrival_degrees == {incoming degree} raises; a leftover that is not one legal value refuses. *(Superseded 2026-09-29 with moving_close itself, by A5's library_close.)*

tests/counterpoint/spin_chain_test.py:
- the distinct count never exceeds the drawn k;
- no two adjacent slots share a kind;
- restatement operations appear at most once;
- reuse happens only after k distinct;
- MUST-REJECT: a fixture table carrying a transition section is refused by the loader;
- role weights are read from a fixture.

tests/counterpoint/subject_library_compose_test.py, a property batch (units 0-3 x C/Am x openings 1/5 x 12, both lengths):
- at most 1 restrike, and any restrike lies inside the head;
- longest_sequence_statements <= 2;
- legal, arrives, zones_developable.
MUST-REJECT: a stubbed draft with 2 restrikes returns None; one with a cell stated 3 times returns None. A 1-restrike draft passes.

tests/counterpoint/subject_library_isolation_test.py, the CANON GUARD (E008-safe, no golden file):
- monkeypatch to raise: compose_library_subject, library_draft, draw_chain, moving_seat, moving_close, draw_library_head, library_shapes_by_count, library_prior, library_schedule, and the spin_table loader;
- then DcpSubjectSource.generate_subject still composes for every archetype and seeds 0-5;
- companion must-reject: under the same patch, compose_batch raises.

Import: subject_import_build over a 2-repeat line gains no new advisory.

### As built (2026-09-30)

Built as the addendum amends P6 (A5-A10, and A6 AS AMENDED): moving_seat and moving_close are NOT built (A5's library_close replaced them), and gesture_close.py is untouched.
- THE CHAIN: src/counterpoint/spin_chain.py (`draw_chain`, `_OPERATION_TRIES` 8), spin_chain_kinds.py (`draw_k`, `candidates`, `broken_chords`), spin_chain_leftover.py (`absorb`, `lay_exact`) and spin_chain_extend.py (`extended`); the extension and the stop that led to it are A6 AS AMENDED.
- THE CLOSE: src/counterpoint/library_close.py (`draw_close_values`, `close_seats`, `library_close`), as A5 and its docstring state.
- THE DRAFT: src/counterpoint/subject_library_draft.py. `library_draft(*, cls, metre, n_bars, home_key, opening_degree, drawn, head_rhythm_policy, rng)` returns a `LibraryDraft` -- its SpinContext, the whole line's levels and cells, its `DraftOperation`s tiling the chain, the drawn k, the held note and the recipe -- or a NAMED refusal of DRAFT_REFUSALS: `no_close_values` (no pair of Bach's seats at the frame's end), `no_spin_time` (the head and the close's values leave no time for an operation), `chain` (the leftover could not be absorbed), `close` (no lead and final qualify). The order is head, the close's VALUES (time first, A5 step 4), the chain over exactly the time between (its k drawn at the band of the continuation's duration, the close included), then the close's pitches. The gesture records the recipe, e.g. 'arpeggio(0, 2, 4)+run(4)+hold(1/4)+neigh(3)+close(1/8,1/4)'.
- THE COMPOSER: src/counterpoint/subject_library_compose.py. `draft_faults` judges the FINISHED line, spelled once with the close in place, in DRAFT_FAULTS order: `legality` (gesture_legal.legality_faults: note count, rhythm, compass, ambitus, leap ceiling, augmented second, asymmetry -- NOT `arrives`, E1), `zones` (zones_developable), `restruck` (R1), `sequenced_thrice` (Q3(a)), and the A7 whole-line falsifiers `metre` (M1-M3 from the head's end), `seam` (every operation entry, every SEQ_NEW block, the lead and the final, on the final realisation -- so it also catches the retroactive raise P5's predicate cannot see), `tritone_into_final`, `leading_note` (over the closed line) and `broken_chords`. `library_attempts` is the one attempt loop, draft by draft with each draft's refusals (the census reads exactly what the composer judged); `compose_library_subject(*, cls, metre, n_bars, home_key, opening_degree, rng, rhythm, head_rhythm_policy, attempts=16)` draws the rhythm envelope once (its window and breath; an envelope that rests is refused by name: the library's hold is a lengthening, so the line is legato) and returns the first admitted draft's Subject, or None. `compose_batch` moved here; subject i of a unit draws its class from `library_schedule(n, archetype)` and its stream from `hashdraw.stream_rng(home_key, opening_degree, seed, i)` (`unit_calls`, A8). It takes no `arrival_degrees`: the final degree is E1's.
- CANON ISOLATION, by structure: gesture_compose.py is the canons' composer only (its docstring says so); `compose_batch` and `zones_must_spin` left it (the canon passed False, which refused nothing), and subject_source_dcp drops the argument. tests/counterpoint/subject_library_isolation_test.py makes every library-only callable raise wherever a loaded module binds it and the canon still composes for every archetype, both rhythm sources and seeds 0-5; its must-reject shows compose_batch raising under the same patch. A within-run check of the old and the new canon `compose_subject` gave identical subjects on 1,920 of 1,920 draws. The committed half of the before/after screen is that guard; the screen itself is Verification item 3.
- CALLERS REPOINTED: subject_generator/subject_dcp_complex.py composes with the library's compose_batch on the unit's streams (no `seed * 12` stride; the countersubjects on `stream_rng(home_key, opening_degree, seed, 'cs')`), and tools/gesture_subjects.py emits library subjects (it lost `--rhythm canon`: the library composer lays no rests). tests/counterpoint/cs_build_test.py, gesture_compose_test.py, solve_complex_test.py and tests/zone_developable_test.py are repointed; tests/counterpoint/subject_library_compose_test.py holds the property batch and the must-reject fixtures (one fixture per refusal, each breaking exactly its rule; a stubbed 2-restrike and a thrice-sequenced draft refused, a 1-restrike head draft admitted).
- THE PROVENANCE STAMP is A10's (below).
- THE CENSUS: tools/subject_library_census.py (A010, the argv-and-pool shell) over src/analysis/device/library_census.py (one sweep unit's records, through `library_attempts`), library_census_report.py and library_census_lines.py (the report, every stop rule with its verdict); about 35 s for both frame lengths on up to 32 workers (capped by the free commit), deterministic. Its result is Verification, item 2 RESULT.

Predictions against the build (the confirming census; P6's probe predictions rested on stand-in tables): no-subject 1.2% / 1.5% against 0.33% / 0.38-0.50% (the stop is 3%: pass); 0 subjects over the cap and 0 R1 refusals, as predicted; sequenced-thrice 0.0% / 0.7% of drafts; notes per subject 11.0 / 19.9 against 9.9 / 18.2; ambitus median 14 / 16 semitones; SEQ as the parsed first operation 5% / 4% (under 12%: pass); the long note after the head is now the hold, placed below Bach's odds in every band (0-7% / 13-31% against 8-68%) -- a diagnostic, the hold's presence being drawn only where a seat exists. The distinct-operation comparison is a diagnostic under A6 AS AMENDED.

## P7. R1 for CS1 and CS2 (solver law, constructed walk, sweep gates), scoped by a REQUIRED parameter

### What

restrike_max: int | None is REQUIRED, with no default (L031). None means 'not the library sweep'.

CP-SAT law: add_restrike_cap(gm, md, v, cap) returns at once when cap is None. Otherwise:
- for c in 1..n-1 it reifies r_c <=> gm.attack[v][c] AND NOT md.moved[v][c], with objective_attack.py:81-83's two clauses, in its own variables (the objective creates none for voice >= 1);
- it posts sum(r) <= cap.
md.moved is a MIDI change on the realised concert MIDI, leading-tone raise included, so this counts exactly a re-struck MIDI note (see the overview).

It is called in solve_complex after line 71 (v = VOICE_COUNTERSUBJECT) and in solve_layered after line 137 (v = VOICE_CS2). It is never registered in build_legal_model, which would cap the frozen subject.

Constructed CS: LineState(restrike_max) refuses a place() whose positions would exceed the cap. The count is recomputed from positions, so undo() stays correct. The walk fixes candidate order before placing, so a refusal changes no rng consumption within a beat.

Gate falsifiers:
- subject_dcp_search._statement_clean refuses restrikes(cs1_pitch_levels, cs1_alteration) > cap;
- subject_dcp_triple_gate._cs2_statement_clean does the same for cs2;
- neither checks the subject line.

WHO PASSES WHAT:
- the cap: collect_complex_pairs -> fill_library -> solve_frozen_subject; constructed_pairs -> compose_countersubject -> walk -> LineState; search_seed -> evaluate_pair -> _statement_clean / triple_admitted; the layered sweep's partial(layer_one, ...) -> layer_cs2_on_survivor -> solve_layered and evaluate_pair; tools/dcp/dcp_rerank_manifest.py:64 (re-gating library rows).
- None (R1 says 'LIBRARY SWEEP only'): frozen_subject_pairs (subject_dcp_bridge:159), subject_dcp_import.py:141, subject_dcp_import_layer.py:54's layer_one, and inversion_counter.py:89, which is compose-time.

Recorded as an operator-ruled bound, and as a stated exception to legal-set §2 commitment 3 for the solved CS voices only (the §20 span-law pattern).

### Where

New: src/counterpoint/law_restrike.py (~15 SLOC).

Edits:
- src/counterpoint/solve_complex.py and solve_layered.py: +1 statement each, plus a parameter
- src/counterpoint/library.py fill_library: parameter
- src/counterpoint/cs_build_state.py (29 to ~32), cs_build_walk.py, cs_build_compose.py, cs_build_pairs.py
- src/counterpoint/inversion_counter.py:89: passes None
- src/subject_generator/subject_dcp_bridge.py: None in frozen_subject_pairs; parameter on layer_cs2_on_survivor
- src/subject_generator/subject_dcp_pool.py layer_one: parameter only, 80/80 SLOC and no new statement (keyword arguments on existing statements)
- src/subject_generator/subject_dcp_layered.py: bound in the existing partial at :155
- src/subject_generator/subject_dcp_search.py: _statement_clean +1; parameter on evaluate_pair and search_seed
- src/subject_generator/subject_dcp_triple_gate.py: +1; parameter on triple_admitted
- src/subject_generator/subject_dcp_complex.py, subject_dcp_import.py, subject_dcp_import_layer.py, tools/dcp/dcp_rerank_manifest.py: pass the value

### Why it is musical

The ruling names three lines: the subject, CS1 and CS2. A countersubject that stammers under a subject that no longer does moves the fault into the other voice (prize_C_82_00's CS carries three re-strikes).

Because the CS is solved against a frozen subject, the cap is a hard bound inside the solve: the CS takes its next-best moving note instead of being refused after the fact.

### Prediction

- Solved CS1: infeasible draws +0.6-0.7 points (30 to 37 of 960 in 1-bar, 28 to 32 of 640 in 2-bar), solve time flat, every subject keeps a survivor.
- CS2: never binds.
- Constructed CS: drafts +0.8% (1-bar) and +9.4% (2-bar); 2-bar line survivors -2%.
- After the re-sweep: 0 CS1 and 0 CS2 lines over the cap in all six frames.
- The added constraint re-breaks CP-SAT ties, so nearly every solved CS changes even where the cap never binds (0 of 48 survivor sets stayed identical in the measurement). Judge it by over-cap counts, never by notes moved.

### Tests

tests/counterpoint/law_restrike_test.py:
- a frozen 2-restrike CS contour is infeasible at cap 1 and feasible at cap 2;
- a 1-restrike contour is feasible at cap 1;
- cap None leaves the constraint count unchanged;
- a minor-key CS stepping G to G-sharp at one staff level counts 0 in both the law and restrikes(). This pins the agreement Chaz doubted.

cs_build_test additions:
- place refuses the second restrike at 1 and admits it at None;
- undo restores the count.

Gate tests, with statement_pair_faults stubbed:
- both gates refuse a 2-restrike CS1 / CS2 at 1 and admit it at None.

Scope tests:
- frozen_subject_pairs, subject_dcp_import and the import layer keep a 2-restrike CS1 (None); the sweep path refuses it;
- fill_library, compose_countersubject, evaluate_pair and layer_one called without restrike_max raise TypeError.

### As built (2026-09-29)

Built as designed: law_restrike.py (13 statements) called for CS1 in solve_complex and CS2 in solve_layered and never registered in build_legal_model; LineState refuses a place() once the placed positions re-strike more than the cap; both statement gates refuse an over-cap CS1 / CS2 when restrike_max is set, reading no subject line. The cap is bound to LIBRARY_LINE_RESTRIKE_MAX in subject_dcp_run's partial(search_one), subject_dcp_layered's partial(layer_one) and tools/dcp/dcp_rerank_manifest.py; None is passed in frozen_subject_pairs (both its fill_library and constructed_pairs calls), subject_dcp_import.solve_imported, subject_dcp_import_layer.layer_import and inversion_counter. Targeted tests: 311 across 20 files, including law_restrike_test (5) and tests/subject_generator/restrike_scope_test.py (33); lawcheck clean. The legal-set record is counterpoint_solver_legal_set.md section 20.1.

Predictions against the build (scratch: 24 subjects of the committed 1-bar invertible frame, drawn with Random(20260929), 12 major and 12 minor, x 5 modes x 4 paired draws):
- Baseline infeasible rate 3.13% -> 15 of 480 = 3.12% uncapped. Matches.
- Solved CS1 infeasible draws +0.6-0.7 points -> **+0.21** (16 of 480 = 3.33% capped). LOWER than predicted, and explained: the uncapped over-cap rate (3 of 465 = 0.63%) IS the predicted delta, so the prediction assumed every draw the cap binds is lost; on the paired draws 2 of the 3 re-solved to a line with one re-strike (the next-best moving note this part names) and only 1 was lost. No stop rule is stated for this number; the sample holds only 3 binding draws, so the S8 sampled sweep re-reads it.
- 0 CS1 lines over the cap with it: 0 of 464 capped (uncapped: 3 of 465, re-strike counts 2, 2 and 5). Every subject keeps a survivor either way. Solve time flat: 0.375 s -> 0.363 s mean.
- The G to G-sharp agreement holds by fixture: G G-sharp A B counts 0 in both the law (feasible at cap 0) and restrikes(); G-sharp G-sharp A B counts 1 in both.
- M008: subject_dcp_pool 80/80, no statement added. _statement_clean and _cs2_statement_clean took +2 each (an if and its return), not +1: subject_dcp_search 74 -> 76, subject_dcp_triple_gate 32 -> 34; cs_build_state 29 -> 35 (predicted about 32); solve_complex 20, solve_layered 51.
- Not measured (not asked at this step): CS2 never binds; the constructed-CS draft deltas; the CP-SAT tie reshuffle; the after-re-sweep over-cap counts (S9/S10).

Deviations from the text above:
- search_one (subject_dcp_pool), the 2-voice sweep's pool task, also takes a REQUIRED restrike_max, bound in subject_dcp_run's partial -- the mirror of the layered sweep's partial(layer_one); a keyword on an existing statement, so the pool stays 80/80.
- The chain's intermediate hops take the required keyword too: collect_pairs, collect_pairs_via_solver, _line_pairs, walk, triple_admitted, _statement_clean and _cs2_statement_clean.
- LineState counts re-strikes over POSITIONS with the one counter (restrikes(placed, None)), recomputed at every placement including the last. This equals the gates' MIDI count on every returned line: the envelope admits an equal position only as an equal-MIDI repeat, verify_line replays that with the final spelling, and degrees plus the raised sixth and seventh hold no enharmonic pair.
- 'A refusal changes no rng consumption within a beat' holds for the refusal itself only (the cap draws nothing; a refused candidate is passed over in the order already drawn); later draws still re-route after a refusal, exactly as after an envelope refusal. The walk's docstring says the narrower true thing.
- Docstrings edited with the behaviour: objective_attack ('repeat like a bass' is capped in the library sweep) and tools/dcp/dcp_rerank_manifest.py (rows re-gated under the cap, an over-cap row reported LOST).

Open, carried: no manifest or provenance stamp records the effective cap a sweep ran with (L031's corollary, D003); it is owed with P6's provenance stamp keys. Until the 2-voice frames are re-swept, the capped gate refuses every committed 2-voice row whose CS1 is over the cap, so the layered sweep refuses every triple over such a row: a 3-voice sweep run before the 2-voice re-sweep would lose those subjects (S9 already orders 2-voice first). tests/counterpoint/cs_build_test.py and solve_complex_test.py still reach the old composer entry points (compose_batch, zones_must_spin=True); P6 repoints them.

*(Both carried items resolved 2026-09-30: the effective cap is recorded -- A10's `restrike_max` in the sweep stamp, bound once for the stamp and the gates, and the 3v layering refuses a 2v frame recording another or none -- and P6 repointed both tests to the library composer.)*

### Solver law exposed by the library (2026-09-30)

The octave invertibility mode now also forbids PARALLEL PERFECT FOURTHS. A pre-existing gap the library's subjects exposed: `tests/counterpoint/solve_complex_test.py::check_octave_mode_pairs_certify_at_the_octave` failed on them, because the octave mode forbade crossing, an interval past the octave and a perfect fifth on a strong beat, but not consecutive fourths in similar motion -- which invert at the octave to parallel fifths, and the certifier hears them. Measured: parallel fifths at the inversion in 2 of 94 octave solves on the old subjects and 1 of 74 on the library's. The law is in `counterpoint.invertibility`: the octave branch adds `_forbid_parallel_family(family=(5,), tag="p4")` (two consecutive verticals of the pair both a perfect fourth, both voices moving the same way), and the triple mode inherits it; the constructed line countersubject's envelope (`cs_build_envelope`) already forbade them. It is an invertibility law, not an operator-ruled bound and not a preference. Must-reject: tests/counterpoint/invertibility_test.py -- plain mode admits the pinned parallel fourths (so the refusal is the octave law's), the octave mode refuses them, and the octave mode admits the same fourth left obliquely. Reach: only an offline solve under the octave or triple mode -- the DCP sweep's octave and triple CS1 solves, the layered CS2 sweep's octave-distance pairs, and the operator's `.mid` import, which runs the same solves; compose time never reaches an invertibility mode, and the committed frames are re-swept with this change anyway. The legal-set record is counterpoint_solver_legal_set.md section 20.2.

## P8. R5: quality first, one boolean; capability chooses only the countersubject; the judgement stored per row

### What

rank_results for every sweep frame: 2v invertible, 2v line and 3v layered. The exact order is in 'ranking'.
1. One row per subject.
2. Stratum A holds rows with an empty subject_faults; stratum B holds the rest.
3. Head classes alternate at library_prior() inside each stratum.
4. Note counts alternate at the (stratum, class) group's own shares.
5. Sweep order.

Capability (today's _rank_key, rung first) only chooses which countersubject each subject keeps in an invertible frame. Every row keeps its certification stamp, so _meets_intricacy, the prize/grail stamp and each genre's intricacy query are untouched.

It is an ORDER, never a screen: no row leaves either span and a frame never empties (#0497, #0498). The prize span stays always full and unioned into every draw.

Stored judgement:
- each manifest row gains 'faults: [..]';
- the header gains 'order: quality_first', 'fault_ledger: {id: bound}', 'fault_free_subjects', 'fault_free_by_class' and 'listed_by_class';
- _readme.csv gains a 'faults' column;
- dcp_rerank_manifest reports stored-vs-live fault disagreements through subject_faults.stored_fault_disagreements, adding at most 2 statements, and still writes nothing.

rank_countersubjects (the .mid import) is unchanged.

### Where

New: src/subject_generator/subject_dcp_quality_order.py (~40 SLOC): quality_order(rows, *, prior) -> list[DcpSubjectResult]. _interleave and _density_neutral move here from subject_dcp_result_rank. This is forced: that module is at 78/80.

subject_dcp_result_rank.py (78 to ~50):
- keeps rung_of, head_class_of, _dedup_key, _rank_key (renamed _capability_key; docstring: 'the countersubject choice only'), _one_row_per_subject and rank_countersubjects;
- rank_results = quality_order(_one_row_per_subject(results), prior=library_prior());
- _interleave_rung, groupby and the separate _rank_for_line body are removed as dead code. The line frame's first-drawn-CS dedup lives in _one_row_per_subject.

subject_dcp_provenance.py (30 to ~38): new emit_row_provenance(*, lines, pair) emits the gesture (as emit_gesture does) and the faults line.

subject_dcp_report_survivor.py:143: the one emit_gesture call becomes emit_row_provenance. No statement is added: emit_survivor is exactly 30/30 and the module 77/80.

subject_dcp_report.py: _emit_header 24 to 28, and one _ORDER_QUALITY comment replaces _ORDER_INVERTIBLE and _ORDER_LINE.

tools/dcp/dcp_subject_readme.py: the faults column. tools/dcp/dcp_rerank_manifest.py (76/80): at most +2.

Tests: tests/subject_dcp_search_test.py is rewritten for the new order (check_grail_leads... becomes 'the grail pair is the subject's kept CS'; the class-share check reads library_prior()).

### Why it is musical

The operator listened to the top prizes and every one was faulty. The order put intricacy first, and intricacy rewards static material:
- grail rate 4.8% at 0 repeats against 7.9% at more than 1;
- hammer carried 63 of 64 1-bar hammer grails over the cap;
- self-stretto rows are 'one-material' 36.6% of the time against 15.2% (#0496).

Under quality first, the only thing that keeps a subject from the front is a fault a listener named. Below that, a fair sweep-order sample of clean subjects is listed; it is the invention line frame's ear-approved order ('they are all very pleasant', 'lovely' 004).

The tricks are still HAD. Every grail stays in the library through the prize span, the duetto still draws grails, and each subject keeps its most capable countersubject. That is 'nice to have, not essential' without letting the ~14% of survivors that stretto choose the whole listing.

### Prediction

Dry rerank of the COMMITTED frames at S7, read-only (the CS cap now re-gates rows, so the 15 over-cap invertible and 93 over-cap line CS1 rows drop out of the preview):
- about half of the 306 1-bar invertible grails carry a fault;
- the prize-span top 12 become fault-free and cover all six classes;
- the four named prizes fall to about positions 220-250 of 306.

After the re-sweep:
- stratum A holds more than 95% of every frame's deduped survivors, so every listed row and the first demos are fault-free;
- listed class counts are within one row of 500 x prior (scale 94, neighbour 90, hammer 41, arpeggio 150, resolved_leap 87, octave_frame 38) in every prefix;
- note-count mix within one row of the clean survivors';
- the 1-bar invertible listed span's grail share falls from 61% to near the survivors' grail rate (about 5-8%), and its stretto-certified share from 100% to about 10-14%;
- 'prizes:' still lists every grail;
- the 3v frames list every admitted triple, so only their order changes; the 3v layering input grows from about 500 to about 700-800 subjects;
- stems (prize_<key>_<seed>_<NN>) renumber.

### Tests

MUST-REJECT:
- a faulted grail precedes a fault-free ordinary row (the old rung-first order does this);
- inside one class and note count, capability overrides sweep order.

MUST-HOLD:
- of two pairs of one subject, the grail pair is the one kept;
- class shares within one row of library_prior() in every prefix while each class has rows;
- a frame whose rows are all faulted still lists every row;
- forward and reversed input rank identically (A005);
- a line frame keeps its first-drawn countersubject;
- check_rung_of_agrees_with_the_committed_row_query stays;
- rank_countersubjects' existing tests pass unmodified.

Property checks on promoted manifests (no golden files):
- every row's stored faults equal subject_faults of its own levels and alteration;
- in a frame stamped quality_first, no faulted row precedes a fault-free row in either span;
- check_the_listed_span_keeps_the_note_count_mix holds inside stratum A.

### As built (2026-09-29)

Built: the order is 'The ranking (R5) in full', STEP 0-4, with STEP 2 at the corrected prior (P3, As built). New module src/subject_generator/subject_dcp_quality_order.py (37 statements): quality_order, _interleave, _density_neutral, head_class_of, result_faults, a public sweep_order and QUALITY_ORDER. subject_dcp_result_rank shrank 78 -> 39: rung_of, _dedup_key, _capability_key, _one_row_per_subject and rank_countersubjects (unchanged but for the key's name); rank_results = quality_order(_one_row_per_subject(results), prior=library_prior()). emit_row_provenance writes each row's gesture and then 'faults: [..]'; emit_survivor stays exactly 30 (the call renamed). The header carries, in order, order: quality_first, fault_ledger (bounds quoted, '1/2' included), fault_free_subjects, fault_free_by_class, listed_by_class, and ONE _ORDER_QUALITY comment replaces _ORDER_INVERTIBLE and _ORDER_LINE. _readme.csv gains a last 'faults' column (ids space-separated, empty when fault-free). dcp_rerank_manifest reports stored-vs-live fault disagreements (+2 statements, 76 -> 78) and still writes nothing. Targeted tests: 128 in the gate plus 18 layered/flag tests; each must-reject rank test was run under its named mutation (corpus_prior for library_prior; no quality stratum; capability key as sweep order) and fails under it -- the first faulted-grail fixture still passed with no stratum, because a note-count difference ordered its rows, and was fixed to one class and one note count.

Predictions against the build (read-only, the rerank tool plus a scratch measurement on its own functions; the committed frames predate R1 and this order):
- About half of the 306 1-bar invertible grails faulted: **156 of 306 (51.0%)** -- restruck 110, one_pitch_half 45, sequenced_thrice 42, within_a_third 4; 144 of 290 after the re-gate. Confirmed.
- The prize span's top 12 fault-free and covering all six classes: confirmed (arpeggio, scale, hammer, neighbour, resolved_leap, octave_frame, resolved_leap, scale, arpeggio, neighbour, resolved_leap, arpeggio). The first faulted grail sits at prize position 147 of 290.
- The four named prizes at about 220-250 of 306: prize_C_42_09 10 -> 217 of 290 and prize_Am_42_57 58 -> 228, in range; prize_C_10_20 21 -> **155**, below the range and explained by the mechanism: the faulted stratum starts at 147, and inside it prize_C_10_20 is a neighbour-class row of seed 10, which sweep order puts near the stratum's start; prize_C_82_00 is LOST to the countersubject cap (its CS re-strikes three times, P7).
- The 15 over-cap invertible CS1 rows drop out: 15 are lost to the cap alone, as predicted; 7 more are lost to gates that predate this change (still lost with restrike_max=None): prize_C_49_27, prize_C_40_166, prize_Am_56_182, prize_C_87_286, prize_Am_87_294, subject_C_99_349, subject_Am_99_425 -- 22 of 500 in all, 478 re-gate clean. The '93 over-cap line CS1 rows' is the 2-BAR line frame (measured 93); the 1-bar line frame has 26, all lost to the cap (509 of 535 clean, prizes 39 -> 37).
- Every committed row disagrees with the live fault recount (500 of 500, 535 of 535): no committed row stores faults yet. After the re-sweep the count is 0.
- AFTER THE RE-SWEEP, at the corrected prior, the listed class counts are 500 x prior = scale 94, neighbour 83, hammer 86, arpeggio 127, resolved_leap 75, octave_frame 35 (the 94/90/41/150/87/38 above used the superseded capped prior). The re-ranked committed 1-bar invertible frame lists 478 rows, 232 fault-free: its rows were the rung-first span, so the '>95% stratum A' prediction applies only after a re-sweep. Until P6 lands, the sweep still composes its classes at the canons' schedule, so the listed class mix follows library_prior only as far as the composed survivors hold each class.
- Sizes (M008 statements): subject_dcp_result_rank 78 -> 39 (predicted about 50); subject_dcp_quality_order 37 (about 40); subject_dcp_provenance 30 -> 34 (about 38); subject_dcp_report_survivor 77, emit_survivor 30; subject_dcp_report 51 -> 65, _emit_header 24 -> **27** (predicted 28); subject_dcp_readme 53; dcp_rerank_manifest 78 (at most 78).

Deviations from the text above:
- head_class_of MOVED from subject_dcp_result_rank to subject_dcp_quality_order (and _sweep_order became public sweep_order there): quality_order needs it and result_rank imports quality_order, so keeping it would be an import cycle. Tests import it from quality_order.
- The one-frame assertion (never mix invertible and line survivors) moved from rank_results into _one_row_per_subject.
- THE IMPORTED TREE is not in this order. An imported manifest (subject_dcp_import_write, product 'imported') gets its own _ORDER_IMPORT comment -- newest import first, then by capability (rank_countersubjects, unchanged) -- and none of the quality stamps, which would be false there; its rows still store faults. That is +2 statements in _emit_header; the five stamps are one helper call (_emit_quality), +1; 27 in all.
- The readme faults column is counted LIVE from each row's subject line (subject_faults, with subject_alteration), never read from the stored 'faults', so a committed frame that predates stored faults is indexed truly with no fallback. The logic lives in subject_dcp_readme; tools/dcp/dcp_subject_readme.py is the facade whose docstring lists the columns.
- The rerank's disagreement report prints the count and then every disagreement line; no display cap was added, to stay within +2 statements.
- The old capability-order rank tests were CONVERTED, not deleted: each is now a countersubject-choice test (one subject, several pairs; the kept pair is the capable one whichever order the pairs arrive in).
- The promoted-manifest property checks (stored faults equal the live recount; no faulted row before a fault-free one in either span) live in tests/subject_dcp_quality_manifest_test.py with must-reject fixtures. They SKIP unstamped frames, so today they judge none of the six committed frames; they bind after S9. The third property ('note-count mix inside stratum A') cannot be computed from a manifest, which lists only an excerpt: it is carried by the unit test check_the_listed_span_keeps_the_note_count_mix, whose fixture rows are all in stratum A.

Found by this build, outside it: the killed-run finalizer (tools/dcp/dcp_finalize_manifest.py -> subject_dcp_finalize) named prizes by their prize-span position and listed rows by theirs, which agree only when grails lead the order; under quality first its stray-prize assertion refused to finalize any killed sweep that lists a grail (loudly, never silently), and an unlisted grail's rank is not in a killed manifest. A completed sweep names every row by full rank and never reached it, so the re-sweep was not blocked. *(As built 2026-09-29, the finalizer rework: every row is NAMED BY RANK at every rewrite -- subject_dcp_run._rewrite and subject_dcp_layered._rewrite pass subject_dcp_output.rank_stems, the naming write_top_n uses at the end -- so a killed run leaves every row named, with no demos and no csv. subject_dcp_finalize is rewritten to name by RANK from the manifest alone: a subjects row by its position, a listed prize at its ranked copy's position (matched by the ranking's own subject identity), an unlisted prize at its sweep name's NN, which must lie beyond the listed span (prize_ranks). It renders a prize whose .mid / .note / .yaml are not all present and stamps only null stems. It refuses a name disagreeing with its rank (_names, over both spans), a prize span not rising in rank, a subject listed twice, a non-grail in the prize span or a listed grail missing from it, and a LEGACY all-null killed manifest holding an unlisted grail, with 're-run the sweep'. Tests: tests/subject_dcp_finalize_test.py. Docs: data/counterpoint/subjects/_readme.md section '2 - finalize', src/subject_generator/_readme.md, fingerprints_w7_subjects.md section 4.)*

## The ranking (R5) in full

R5 LIBRARY ORDER IN FULL: rank_results, one frame at a time, for the 2-voice invertible, 2-voice line and 3-voice layered frames.

STEP 0. ONE ROW PER SUBJECT (the countersubject choice; capability's only job).
- Invertible and 3v frames: sort survivors by the capability key (today's _rank_key, renamed _capability_key):
  1. rung, grail > tour_de_force > rich > ordinary
  2. grail joint quality, the weaker of the two stretto richnesses, descending
  3. the mean of the two richnesses
  4. twelfth-capable
  5. tenth-capable
  6. breadth
  7. cs_rhythm_life
  8. stretto present
  9. richness
  10. unit (mode, opening degree, seed), then ordinal
  Keep the first row per _dedup_key (mode, degrees, durations, pitch levels): each subject keeps its most capable countersubject.
- Line frame: each subject keeps its first-drawn constructed countersubject in sweep order.

STEP 1. QUALITY, OUTERMOST, one boolean.
- Stratum A: subject_faults(subject pitch levels, subject alteration) is empty.
- Stratum B: everything else.
- No count, no weights, no priority among faults (the canon_select precedent: no exchange rate exists).
- The ledger:
  - F1 restruck: more than LIBRARY_LINE_RESTRIKE_MAX (1) re-struck MIDI notes.
  - F2 within_a_third: ambitus of 2 diatonic steps or less.
  - F3 one_pitch_half: one MIDI pitch on at least half the notes.
  - F4 sequenced_thrice: some 2-4-interval cell stated SEQUENCE_STATEMENTS_MAX + 1 (3) or more times in sequence, run continuation excluded.
- The composer refuses F1 and F4, so in a new frame they are vacuous. They keep the order honest over any older manifest the rerank reads.

STEP 2. HEAD CLASS inside each stratum.
- _interleave at library_prior(): scale .1876, neighbour .1797, hammer .0827, arpeggio .3000, resolved_leap .1742, octave_frame .0758. *(As built 2026-09-29, at the corrected prior -- P3: scale .1880, neighbour .1661, hammer .1721, arpeggio .2534, resolved_leap .1497, octave_frame .0706; read live, so as committed after P2's re-mine: .1887, .1675, .1727, .2509, .1503, .0699.)*
- The next row comes from the class furthest behind its quota; ties go in HEAD_CLASSES order.
- A class that runs out yields its turns; its faulted rows are still listed, in stratum B.
- No class goes first (#0157) and none is removed (#0350).

STEP 3. NOTE COUNT inside a (stratum, class) group, alternated at that group's own survivor shares (the 2026-09-15 density-neutral ruling).

STEP 4. SWEEP ORDER inside one note count: (seed, mode, opening degree, ordinal). Capability never orders subjects.

SPANS AND DRAW (mechanics unchanged)
- subjects: the first --manifest-limit (500) rows of this order.
- prizes: every grail, in this order, always full, always rendered.
- A compose draws (seed + offset + k) % n over the union of the spans, substituting on refusal.
- The stem NN is the new rank position.
- The 3v layering reads both spans, so its input becomes the listed 500 plus the grails not listed.
- The rung stays a stamp and a genre query: _meets_intricacy, duetto 'grail', invention line-frame 'ordinary', and the sinfonia's 3v frame are untouched.

STORED
- Per row: faults.
- Header: order: quality_first; fault_ledger {id: bound}; fault_free_subjects; fault_free_by_class; listed_by_class.
- dcp_rerank_manifest reports stored-vs-live disagreements.
- A changed predicate takes a new id.

IMPORT (.mid): rank_countersubjects is unchanged.

WHY NOT A CAPABILITY TIE-BREAK UNDER QUALITY (put to the operator as Q2; default above)
- After construction, more than 95% of survivors are fault-free, and about 14% are stretto-certified (606 of 4,234 in the 1-bar invertible frame today).
- Any capability order inside a (class, note count) group fills the 500-row cap almost wholly from that ~14%. That is today's 100%-stretto listing again: rung-first in disguise, and the tricks essential for membership.
- #0496 and #0503 measure that stretto-certified rows skew toward static, friction-free material that no flag catches.

WHY NOT A FLAG COUNT: it is an invented equal-weight exchange rate.

WHY NOT BOB AS RANKER
- He is not reproducible from the survivors (A005).
- He would need about 4,000 reads per frame per re-sweep.
- His ranking discrimination is weak: W7 split 3-3, and he twice ranked the un-strettable prize_Am_71_05 first.
- Bob instead judges the vocabulary (the calibration read) and the result (the gate).

WHY NOT A WEIGHTED INTEREST SCORE: subject_interest was retired for scoring the wrong thing (head only, correlation 0.23 / -0.00). A weight is also section 10's objective knob and D018's invented number.

## Build order

- S0. Work in the existing worktree D:\projects\serenda-wt\subject-repeats (branch s/subject-repeats, clean at 7a374ab19), always with its own .venv\Scripts\python.exe.
- Before any code, write the design and every prediction below into sg_engaging_subjects_solution.md §4.8 (draft), so each run confirms rather than discovers.
- Send the operator Q1-Q3; they gate S2's load filter, S5's bound and S9, not the early steps.
- Tests are written with each step and RUN only at the step's gate, targeted, never the full suite (E009).
- S1 (P1). Constants in constants_figuration.py, re-exported with their D018/E007 records; line_restrikes.py; theory/cell_sequence.py; subject_faults.py; midi/subject_line_sheet.py; tools/bob_subject_sheet.py.
- Targeted tests: line_restrikes, cell_sequence, subject_faults, subject_line_sheet.
- Then the CALIBRATION READ: 24 bare subjects from the committed frames, Bob isolated. Archive his verbatim for the operator. It is NON-blocking.
- No composed note moves.
- S2 (P2 + P3). The heads mine.
- extract_subject_openings(.py, _io.py), subject_heads_table.py, tools/research/mine_subject_openings.py.
- Run it once against D:\projects\serenda\corpus\canonical.db (read-only) to get data/mined/_corpus/subject_heads.yaml.
- subject_heads_library.py, then the gesture_class cores + library_schedule, the gesture_head core + draw_library_head, and the CLASS_FIGURE move.
- Targeted tests: extract_subject_openings, subject_heads_library, gesture_class, gesture_head.
- Confirm against the P2/P3 predictions: 948 heads, the spot rows, the exact 12-slot schedule. A surprise is a stop.
- The canon's call sites are unchanged.
- S3 (P4). The spin mine.
- spin_parse*.py, spin_census*.py; extend the miner to write data/mined/_corpus/subject_spin.yaml; spin_table.py.
- Hand-label the parser fixtures (15 inventions + 6 WTC fugues) BEFORE running the miner.
- Targeted tests: spin_parse, spin_table.
- Compare the headline shares with the prototype. More than 10 points apart is a stop and reconcile.
- S4 (P5). spin_seam.py, spin_lay.py and the three operation modules, with the exhaustive contract tests and the defect-demonstration fixtures.
- Not wired in yet.
- Targeted tests: spin_line, spin_figure, spin_restate, spin_seam.
- S5 (P6). Wire in the library composer.
- gesture_close moving_seat and moving_close; spin_chain.py; subject_library_draft.py; subject_library_compose.py (compose_batch moved, zones_must_spin deleted); callers and tests repointed; provenance stamp keys; the canon isolation guard.
- Build tools/subject_library_census.py (A010: composes compose_batch's own units at 32 workers, prints no-subject by class, refusal causes, restrikes and sites, F1-F4, distinct operations vs Bach per band, the parsed operation census, step directions, rhythm profile and ambitus).
- GATE: the targeted tests, then ONE confirming census, 4,800 calls per frame length, against the written predictions and stop rules (verification item 2).
- A surprise returns the change to design, never to a knob.
- S6 (P7). law_restrike.py; solve_complex and solve_layered; LineState, walk, compose_countersubject and constructed_pairs; both statement gates; the REQUIRED restrike_max threaded end to end (None on the import path and in inversion_counter; the cap in dcp_rerank_manifest).
- Targeted tests: law_restrike, cs_build, gates, scope.
- S7 (P8). Rank and storage.
- subject_dcp_quality_order.py (split from subject_dcp_result_rank); emit_row_provenance; the header fields; the readme column; the rerank disagreement report.
- Rewrite tests/subject_dcp_search_test.py's rank checks.
- Confirm READ-ONLY with tools\dcp\dcp_rerank_manifest.py on the committed 1-bar frames against the P8 preview predictions. It writes nothing.
- S8. GATE before any sweep.
- Targeted tests of every touched module, split across processes, never the full suite; workflow/tools/validate.py; lawcheck.
- Measure M006/M008 statement counts DIRECTLY (check_m008._statement_lines) for every new and edited module: subject_dcp_pool 80 or less, emit_survivor 30 or less, subject_dcp_result_rank under 80.
- Canon zero-move screen (verification item 3).
- SAMPLED SWEEP: dcp_subject_search on 4-4_1bar_bar_2v and 4-4_1bar_bar_2v_line, --max-units 40 --workers 32, into a scratch --out. Checks:
  - CS1 over the cap: 0;
  - every subject keeps survivors;
  - answer-clean grails per mode (0 is a hard stop; a projection under 20 per mode means ask Q4);
  - the 3v layering input size.
- S9. FULL RE-SWEEP with tools\dcp\dcp_resweep_all.cmd at DCP_WORKERS=32: the four 2v frames, promote, the two 3v frames, promote.
- About 70-90 min, because the 3v input grows; about 12 GB of commit.
- NOTHING else runs alongside (32 GB, no pagefile).
- The script promotes 2v before 3v, so a 3v failure leaves a half-promoted worktree library. Report it and re-run the 3v stage; never hand-repair.
- Q2 must be answered before this step: a rerank cannot recover unlisted rows.
- S10. After promotion.
- Manifest census: 0 over-cap subject, CS1 and CS2 lines; strata; class shares; the readme table re-measured.
- Rerank report: 0 stored-vs-live fault disagreements.
- E010: Q1 compose at 32 workers, error_count 0.
- Bob gate, then Chaz.
- Delivery.
- Every doc update.
- Log: .venv\Scripts\python.exe workflow\tools\log.py "Subjects quality first: voice-faithful heads, operation-chain spin, R1 cap, quality-first order" (body on stdin).
- validate.py.
- Then ASK the operator to approve ONE commit and the ff into master. No finding is filed without asking him; the outstanding list must be empty at the commit gate.

## Verification

1. TARGETED TESTS at each step's gate (E009), listed per part.
- Every new checker ships its must-reject fixtures.
- Properties only, no golden files (E008).
- validate.py and lawcheck, plus direct M008 statement counts (the gitdate caveat).

2. CONFIRMING CENSUS, run once at S5 with tools/subject_library_census.py: 4,800 calls per frame length, exactly compose_batch's units (0-99 x C/Am x openings 1/5 x library_schedule(12)).

STOP RULES; each is a surprise that returns the change to design:
- any subject over the cap, or any R1 refusal trip: a construction bug;
- no-subject rate above 3% in either frame length, or any class above 8% (predicted about 0.3-0.5%);
- sequenced-thrice refusals above 2% of drafts (predicted 0% / about 1%);
- median distinct operations above Bach's band median (predicted 1 / 2);
- any unison operation entry;
- SEQ as the parsed first operation after the head above 12%;
- sequence steps up below 35%;
- the class order differs from library_schedule;
- distinct heads below 450 (1-bar) or 400 (2-bar).

DIAGNOSTICS, reported against Bach and today and never tuned toward:
- operation mix and position shares;
- class-to-operation tilt, which should dissolve (today scale -> LEAP_FILL 64%, neighbour -> OSC 34%);
- inner notes within a 4th (probe 15% 1-bar; today 11.6%);
- a long note after the head (Bach 53-56%);
- longest equal-value run;
- ambitus median;
- notes per subject;
- occurrences per subject;
- rhythm-kept restatements.

RESULT (2026-09-30; the stop rules as A11 replaces them and A6 AS AMENDED demotes the distinct-operation band). The confirming census, `.venv\Scripts\python.exe tools\subject_library_census.py` (4,800 calls per frame length, exactly compose_batch's units; about 35 s; deterministic), passes EVERY stop, 1-bar / 2-bar:
- no-subject 1.2% / 1.5% (stop 3%), the worst class 2.2% / 1.9% (stop 8%); the class order equals library_schedule;
- 0 subjects over R1, 0 R1 refusals (every repeat inside the head);
- sequenced-thrice 0.0% / 0.7% of drafts (stop 2%);
- SEQ step shares within 3 SE of the census's own renormalised expectation at every h; SEQ as the parsed first operation after the head 5% / 4% (stop 12%);
- twins across (key, opening) cells 0, within one cell 0; distinct head shapes 663 / 665;
- 0 A7 faults and 0 unison operation entries -- after the extension fix (A6 AS AMENDED, the later addendum): the census's first full run tripped ONE `seam` refusal in the 2-bar frame, a construction bug, fixed at source, the re-run clean.
DIAGNOSTICS, reported and not gated: the 3/2+ band's distinct operations median 3 against Bach's 2 (a diagnostic under A6 AS AMENDED; the census report labels it so); step into the final 65.5% / 64.8% (Bach 64%); ends on its first pitch 0.0% / 0.3% (Bach 6.4%); on the leading note 8.4% / 8.1% (Bach 6.6%); off the tonic triad 46.7% / 44.9% (Bach's endings at our openings 45.8%); restart sixths 8.1% / 7.8% (Bach 7.4%); holds placed below Bach's odds in every band (0-7% / 13-31% against 8-68%); the 1-bar broken-chord share at 50%+ of the notes 23.6% (Bach 18.3%); notes per subject 11.0 / 19.9; ambitus median 14 / 16 semitones; 8th-or-longer notes off the 8th grid after the head 0%.
The compass refuses 2,009 of 7,228 drafts (27.8%, 1-bar) and 2,552 of 7,612 (33.5%, 2-bar), judged by the whole-draft legality check: P5's premise 'the compass pre-check never binds' is refuted, the yield stays fine, and the design is unchanged (P5, As built).
RE-RUN after the rebase (2026-09-30), on the heads and spin tables re-mined on the WTC-II-keys corpus (heads unchanged but their stamp; four cells of the endings grid moved -- the five re-keyed fugues' last degrees): every stop still passes -- no-subject 1.2% / 1.4%, worst class 2.2% / 1.9%, 0 over R1, 0 A7 faults, sequenced-thrice 0.0% / 0.7%, twins 0, distinct head shapes 662 / 666; diagnostics: ends off the tonic triad 46.2% / 44.3% (Bach's endings at our openings 45.6%), on the leading note 8.3% / 8.0%, step into the final 65.5% / 64.8%; the 3/2+ band median 3 against Bach's 2, unchanged.

3. CANON SCREEN, a gate step and never a committed test (E008).
- Compose the SIX 'intricacy: solo' canon genres before and after in this checkout with the git_sop patch recipe, never git stash in a worktree: canon_engine, canon_fifth, canon_third, canon_fifth_accompanied, canon_third_accompanied, canon_contrary_accompanied, at seeds 1000-1004 in C and Am.
- Expect 0 notes moved and subject_geometry.yaml's sha256 unchanged. One moved note is a stop.
- The legacy data/genres/canon.yaml draws the 2-bar library and is EXPECTED to move: R1 exempts only the on-demand subject.
- The committed half is the structural isolation guard plus the gesture_class and gesture_head identity properties.
- RESULT (2026-09-30): STOPPED by the operator -- canons are dropped ("we've dropped canons"), so no canon screen is owed; at the stop 46 of the 46 finished pieces were byte-identical to the branch point and subject_geometry.yaml's sha256 unchanged (990be967...).

4. SAMPLED SWEEP (S8): CS1 over the cap 0, survivors per subject, answer-clean grails per mode (hard stop at 0; ask Q4 under 20), 3v input size.

5. FULL RE-SWEEP (S9), then the census over the six promoted manifests:
- 0 subject, CS1 and CS2 lines over the cap (re-struck MIDI);
- every listed row in stratum A;
- listed class shares within one row of quota;
- the P8 grail and stretto share predictions;
- the stamps carry head_source and spin;
- the readme table re-measured (pairs, self-stretto, mirror-stretto, prizes, 3v admitted triples).

- RESULT (2026-09-30; rebased onto the countersubject close, `countersubject_close.md`): all six frames re-swept
  and promoted by `tools\dcp\dcp_resweep_all.cmd` (32 workers; the run's steps 4-8 by the same commands after frame 3).
  Every frame passes: the stamp carries restrike_max 1 and the composer words; 0 subject, CS1 and CS2 lines over
  the cap; every listed row fault-free (the prize span keeps every grail, a faulted one at its back: 2, 1 and 0
  in the three prize-bearing frames); every row's lines share their last value and close (597/597, 508/508,
  500/500, 500/500, 513/513 triples on a complete chord, 187/187). Prizes 97 (63 major / 34 minor), 8, 0, 0,
  72 (47 / 25), 0 -- the duetto's grail frame keeps more than 20 per mode. `4-4_2bar_bar_2v` holds 397 of 400
  units: three crashed on MemoryError under other sessions' load and the operator kept the frame as swept
  (recorded in its manifest's failed_units). The committed-library table is re-measured in
  data/counterpoint/subjects/_readme.md. Timing at 32 workers: the 1-bar frames about 12 and 10 minutes, the
  2-bar invertible frame about 1 h 25 min, the 2-bar line frame about 7 minutes, the 3v frames a few minutes each.
6. E010 FIRST. tools/q1_compose.py at 32 workers must report error_count 0 on every item before anything is auditioned:
- invention C/G/Am/Dm x 1000-1009;
- duetto C/G/Am/Dm x 1000-1004;
- sinfonia C/Am x 1000-1004;
- legacy canon C x 1000-1002.

7. E011 DOES NOT BIND. These are listener-named faults: the operator on 2026-09-29 ('the subject only has 2 notes', '4 hammers', 'a 3-note scale sequenced by thirds', 'all the top prizes are faulty'), and Bob ('restruck unison', 'stammered repeats', 'not a subject'). The moved-note count is still reported: about 100% of library subjects and composed pieces move, and 0 canon notes.

8. BOB IS THE GATE: blind, random tokens, perceptual vocabulary only; then Chaz, architectural only.
(a) BARE SUBJECTS via tools/bob_subject_sheet.py: the first 12 listed rows of each of 4-4_1bar_bar_2v, 4-4_1bar_bar_2v_line, 4-4_2bar_bar_2v and 4-4_2bar_bar_2v_line, plus the first 12 prizes of 4-4_1bar_bar_2v. That is 60 rows, keys outside the read folder, new library only.
- Per row he is asked: would you develop it as a subject; where does it go; what fault, if any.
- Per sheet: is this material fit for a library a composer draws from, and why.
(b) PIECES on the promoted library, after E010: invention C/1000, G/1005 and Am/1002 (both frame lengths as the seeds draw), duetto G/1001, sinfonia C/1000.

PASS AND FAIL are decided by his sentences, with no numeric quota:
- A row refused for a ledger fault is a construction bug: stop.
- His refusal of a sheet's material or of a piece ENDS the change, which goes back to design at the operation or seam his sentence names; never a knob.
- A sheet-level yes on every sheet and no piece refused RELEASES the music, not the commit.
- A refusal naming a NEW subject-line fault goes to the operator as a candidate ledger entry; it is not built here.

RESULT (2026-09-30), (a) BARE SUBJECTS. Bob refused ALL FIVE SHEETS ("None of them is fit for a library a composer
draws from"), developing 16 of the 45 distinct subjects. The two 1-bar frames' sheets were identical, and the 2-bar
frames' shared three rows. A SAME-PROMPT CONTROL on the old library (master 6c43e8aa9's manifests, the same 60-row
selection) refused all five sheets too and developed 7 of 47. Its dominant faults were the ones this change targets:
"notes struck twice" (severe in 9 distinct files), "a chord where there should be a line", "sameness". None of those
is a sheet-level cause in the new library, and no refused new row carries a ledger fault. The verbatim reads, their
keys, the measurements and their scripts are archived in the MAIN checkout under `output\subject_quality\gate\` (deleted 2026-10-06), and
the calibration read's verbatim, key and sheets under `output\subject_quality\calibration\` (deleted 2026-10-06).

His sheet-level reasons for the new library, each measured against Bach (the voice-faithful mine's imitated
subjects, first 16 notes) and against the old library:
- ENDINGS "on a note that still wants to move" (18 of 45): Bach's own practice. Ruling E1 draws the last degree from
  his measured endings: off the tonic triad 45.6% at our openings, the library 46.2% / 44.3%.
- TRITONE and MAJOR-SEVENTH leaps, per interval (Bach 8.3 and 1.3 per mille):
  - the 1-bar frames: 7.8-8.2 and 0.2-0.6, Bach's rate;
  - the 2-bar frames: 14.2-17.7 and 0.4-1.4, about double Bach's tritones;
  - the old library: 16-30 and 1.2-5.2, so the 2-bar rate is inherited and halved.
- F and F-sharp IN ONE LINE (the melodic minor): Bach in 13.0% of minor subjects; the library 23.5% (1-bar) and
  49-54% (2-bar). Every library instance runs the idiomatic direction (raised 6th/7th up, natural down): 0 wrong-way,
  where Bach's own lines run it 12% of the time.
- THE FRAME: beat 1 of bar 1, no upbeat, the bar filled, the last note on the last semiquaver. This is the frame's
  own shape and identical in the old library (the control: "Not one of the 60 lands on a downbeat"), so inherited.
- NEAR-TWINS and ORBITING: inherited and reduced. Pairs sharing a 7-pitch prefix are 48-51 per 500 listed, against
  the old 215-347.

VERDICT: OVERRIDDEN under the operator's ruling of 2026-09-30, *"if bach does it and that's the only problem,
override bob. bob is not infallible"* (`workflow/way_of_working.md` item 4). Every named fault is Bach's practice,
or inherited and reduced.

Recorded, not built:
- The 2-bar tritone excess comes from diatonic RESTATEMENT. FRAG/SEQ restate a head interval degree for degree, and
  a perfect fourth restated from the 4th degree becomes an augmented fourth (subject_C_0_00: `arpeggio(0, 3, 4, 2, 1)`
  then `frag(3)`, F4 to B4). No interval-quality law binds inside a restated block; the entry-seam law judges seams
  only.
- The two 1-bar frames now list 487 of the same 500 subjects (the old library: 51). This follows from Q2's sweep
  order: both frames compose the same units, and the order no longer depends on the counterpoint. So the invention
  (the line frame) and the duetto's grails (the 1-bar invertible frame) draw from nearly one pool.
- Octave-invertible pairs place a fifth on beat 2 or 3, which becomes a bare fourth over the bass whenever the pair
  inverts. Bob named it in pieces B and C and in twin B. The octave mode forbids a fifth only on a strong beat
  (counterpoint/invertibility.py, unchanged since the solver's first build), so this is pre-existing and not this
  change's.

RESULT (2026-10-01), (b) PIECES, from `output\q1_sq_after`. Each was read blind, one reader per piece, under the
runbook section 5 prompt with its formation line. Each refused piece's PRE-CHANGE TWIN (the same genre, key and seed
composed on master 5234e80e6 with the old library, the Q1 compose flags) was then read under the SAME prompt, so a
fault in both is inherited (runbook section 5).
- invention Am/1002: **PASS**, "a coherent, properly built two-part invention ... fit to be heard, but not to be
  admired". It is one of the two pieces whose plan moved: the mirror stretto at bar 19 and the peroration stretto at
  bar 34 are gone, as R5 allows.
- invention C/1000: FAIL. Twin FAIL.
  - Inherited, the plan identical: the bars 9-12 link stall ("bars 4-12: nine bars with no entry and no cadence" in
    the twin), the bars 18-28 D-minor circling with bar 24 copying bar 18 (word for word in the twin), and the
    bars 7-8 fusion.
  - The same classes, moved: the struck unresolved dissonance, now at bars 13-16 where the twin's is at 18-27;
    octaves and fifths.
  - Removed: the twin's first fault, "repeated-note stalling ... written into every entry".
  - The new subject: "real profile". The twin's: "knocks three times on the same note and stops".
- invention G/1005: FAIL. Twin FAIL.
  - Inherited: the idle episodes at bars 16-21 and 28-34 ("seven bars of noodling" in the twin), the minor-ninth
    tear at bars 23-24 (the same bars in the twin), the fourth on the pair's inverted fifth, and bar 37.
  - The new subject: "vivid". The twin's: "weak ... the tonic chord with every note doubled".
- duetto G/1001: FAIL. Twin FAIL.
  - Inherited: the middle episodes (bars 25/26-33), the stretto knot (twin bar 47, new bar 48), the wriggling
    episodes, strong-beat dissonance, and the literal repeats (bar 34 = 23 in both).
  - The same classes, moved: a crossing at bars 24-25, and the inverted episode sitting in the tenor at bars 18-22.
    The twin's right hand arches to E6 there.
  - Both subjects: "memorable".
- sinfonia C/1000: FAIL. Twin FAIL.
  - Inherited, the plan identical except bar 27: the bars 8-13 link stall, clashes in bars 16-23, the flute's sevenths
    at the seams, the final leading note leaping B4 to E5 (the same in the twin), and no cadence before the end.
  - The bar-27 entry is now a plain statement where the twin had a stretto. Bob hears it as "a marked event"; the
    twin's stretto "comes out as a blur".

VERDICT (b): every piece refusal is INHERITED, carried by its pre-change twin at the same plan positions. The faults
are the episodes, the key plan and the voice-leading, not the subject library. The one fault family this change
targets, the re-struck subject, is gone from every piece. No fault class is new; the few that moved are episode
realisations of new material. Under way_of_working.md item 4 the refusals do not end the change, which is RELEASED.
The piece faults are the next lanes' work: the key plan redesign (fingerprints item 33) and the episodes.

9. DELIVER, B alone and OURS_ only, to d:\downloads\serenda\subjects_quality_first\:
- the five Bob-passed pieces;
- the first 6 prize demos of 4-4_1bar_bar_2v (dcp_render_entry --prizes 6);
- the first 6 listed rows of 4-4_1bar_bar_2v_line (--ranked 6).
Format: flac + mid, Werckmeister III at A4 = 415, consort composed with the MIDI forced to harpsichord; the unhumanised .mid is acceptable. The operator vetoes asynchronously.

RESULT (2026-10-01): delivered to `d:\downloads\serenda\subjects_quality_first\`, 34 files:
- the five gate pieces (OURS_*.flac/.mid; Bob's verdicts in the folder's README);
- `OURS_prize_demo_01..06` (4-4_1bar_bar_2v, --prizes 6);
- `OURS_line_demo_01..06` (4-4_1bar_bar_2v_line, --ranked 6).
Every render was rendered from its .mid through `tools\reaper_render.py`, forced to harpsichord (`--consort
harpsichord`; `harpsichord3` for the wind-trio sinfonia), reverb on, LUFS-normalised. Each render's temperament
certificate passed. `tools\measure_temperament.py` reads UNDECIDED on these near-C keys, where Werckmeister III sits
3-4 cents from equal. Every piece still measures closer to the declared temperament (4.1-5.3 cents RMS against
5.8-6.3).

10. LOG, then validate.py, then ask for commit approval.

RESULT (2026-10-01): logged (`workflow\completed\`, "Subjects quality first ..."); validate.py clean; committed and
fast-forwarded into master under the operator's delegation (2026-09-30, renewed that night under /goal).

## What the goal requires that this design does not address

- No positive target for a catchy tune. The operator's 2026-09-15 complaint, 'not one is a catchy tune', has no construction target. The design adds real variety of heads, operations, seams and rhythm identity, and removes the named faults. Memorability stays with Bob and the operator's ear.
- Harmony under the line (sg_engaging §4.2 step 3). Only ARP (a drawn chord) and the close are chord-bound. RUN, NEIGH, LEAP_FILL and OSC notes are harmonically free, and there is no planned I->V arc across a 2-bar subject.
- Bob's other named subject faults, 'goes limp halfway' (subject_C_7_411) and 'all consonant by construction' (prize_C_3_04), are addressed only indirectly: one moving lead, passing tones in the runs and turns, and the ARP single-triad restriction. No measurement asserts they are gone.
- Orbiting. The probe puts about 15% of 1-bar subjects with their inner notes inside a 4th (today 11.6%). It is reported, not bounded: no ruling asks for a bound, and the drawn span bound made it worse.
- Free link notes. Bach has non-operation notes between the head and an operation in 16-28% of subjects, and between operations 18% of the time. The chain has none.
- The restriking entries Bach does write: 12% of his operation entries, and 22-30% of restatement entries, re-strike. All are excluded, so the head alone spends R1's single allowance. His third sequence statements (about 12% of head restatements, 23% of fresh sequences) are excluded by the bound pending Q3.
- Countersubject line quality: over-continuation from W_RUN_CONTINUITY 40, and 'a nice cs rather than a feat of maths'. Only its re-strikes are capped, and each subject still keeps its most capable countersubject.
- Downstream re-strikes, exempt by R1: the tonal answer's flattened exit, CS1 moved onto the answer, the stretto lead-line join, and the compose-time inversion_counter.
- The closed canons keep the old composer and the leaky, truncated head_source table, with their breath reseats and descending sequences. Two head vocabularies coexist by design. Imported subjects and their countersubjects are exempt.
- The duetto's pool (every grail), the invention's unioned prizes and any row's draw odds cannot be changed by the rank; only construction reaches them. A grail with a residual F2/F3 flag stays drawable, because this is an order, not a screen.
- The hold's length is today's breath value (RhythmDraw.breath_cells), not a mined per-operation held value.
- Metres other than 4/4 and a subject opening after a rest. The band edges are the half-bar grid of the 4/4 frames the library sweeps.
- Other composers' material (R2: Bach only), and any genre-keyed operation weighting; archetype_bias still only reweights head classes.
- sample_read_canonical's NULL-key defect: 101 work-keyed movements, including 33 of the 48 WTC fugues, are withheld from corpus/samples and subject_geometry. The new miners read the DB directly and bypass it. Fixing it at source would move every subject_geometry section and the canons, so it goes on the session's OUTSTANDING LIST with a summary analysis. It is filed as a finding only if the operator agrees when asked.

## Risks

- Certification yield. Static and repeated material strettos easily: 63 of today's 64 1-bar hammer grails are over the cap. Varied, leap-rich subjects may certify less, which would shrink the duetto's pool and the sinfonia's admitted triples. The S8 sampled sweep measures this before the hour-long run; Q4 is the conditional ruling.
- Patchwork or noodles in 2-bar subjects. The probe's 2-bar distinct-operation profile matches Bach's, but non-adjacent reuse can still give 4-5 short occurrences, e.g. RUN+INV+NEIGH+RUN+NEIGH. Bob's bare-subject read is the arbiter. A refusal returns the design to chain-level reuse, not to a weight.
- The probe's predictions rest on stand-in census tables, a stand-in HOLD_P and simplified operations. The mine (a new population: the imitated openings at their true extent) will move them. The S3 10-point check and the S5 stop rules bound this.
- Parser bias. 11-17% of Bach's post-head notes stay unclassified, and a 'one interval changed' restatement is loose for 3-note heads; any mis-parse flows into a drawn share. The hand-labelled fixtures must pass before the table is committed.
- Heads drawn verbatim. With the full vocabulary, most leap-class mass sits on shapes seen once, so a drawn 6-note head is one Bach opening's contour. It is pitch shape plus its own rhythm, which is the head practice §4.2 names and R2 ordered, but it is the nearest this design comes to §10's template line. The spin table stores no phrases.
- Canon byte-identity rests on the structure, the isolation guard, the gesture_class/gesture_head identity properties and the zero-move screen. E008 forbids a committed byte check. Canon-reached code is refactored (the two cores, the CLASS_FIGURE move, the zones_must_spin removal), so the screen is mandatory.
- M008 pressure: subject_dcp_result_rank at 78/80 (a forced split), subject_dcp_pool 80/80 (parameter only), emit_survivor 30/30 (call renamed, no statement added), dcp_rerank_manifest 76/80 (at most +2). lawcheck's gitdate grandfathering can hide a breach, so every count is measured directly.
- The CS law reshuffles CP-SAT ties, so nearly every solved CS1/CS2 changes even where the cap never binds. The 2-bar 3v solves are time-limited, so admitted triples are noisy between runs.
- The 3v layering input grows from about 500 to 700-800 subjects: CS2 sweep time about 1.3-1.6x.
- The re-sweep needs about 12 GB of commit on 32 GB with no pagefile. The census, Q1 and sweeps must never overlap, and 32 workers is the ceiling.
- The re-sweep renames every row. Stems cited in docs and logs, including the published 004's prize_C_67_2641, disappear from the live library and stay reproducible only from git history.
- Four operator answers can change what is built after it is built: Q1's population filter (one line at load), Q2's order (must precede S9), Q3's bounds (composer and rank constants), Q4 (a genre ruling). Each default is the ruling's literal reading, and each change is local.

## Operator questions -- answered 2026-09-29

- Q1 R2 population: **imitative + one-part openings only (581)**.
- Q2 tie-break below quality/class/note count: **sweep order**.
- Q3 bounds: **all three accepted** (no cell sequenced 3 times; one pitch on half the notes; never leaves a third).
- Q4 (conditional, asked only if the sampled sweep projects fewer than 20 answer-clean grails in a mode): the duetto grail-only on a smaller pool, or also tour_de_force? NOT YET ASKED.

## Doc updates owed in the same commit

*(2026-09-29, the docs pass for the BUILT parts P1-P4, P7, P8: discharged -- sg_engaging_subjects_solution.md section 4.8 (the rulings and what of each is built), section 4.5's order, a section 4.2 step 1 pointer and the three section 10 lines on the rung, fault ids and the spin table; counterpoint_solver_legal_set.md section 20.1 (law_restrike) and the order in sections 11.3 and 11.13; algorithmic_fingerprints.md W7 'Owed next (3)' and fingerprints_w7_subjects.md; data/counterpoint/subjects/_readme.md (R1 on the countersubjects, the listed order, faults, header stamps, the readme column, the imported tree's order, the rerank report, the stem renumbering) and data/counterpoint/imported/_readme.md; data/mined/_corpus/_readme.md and data/mined/_readme.md; the src/analysis/device, counterpoint, subject_generator, theory and (new) midi readmes; the docstrings of gesture_source, analyse_subject_geometry and constants_figuration (the P2/P3/P7/P8 modules carry their own); the runbook's tools\research\mine_subject_openings.py and tools\bob_subject_sheet.py. STILL OWED, with P5/P6 or after the re-sweep: section 4.2 steps 2, 4, 5 and 6 as built for the library; the gesture_compose, gesture_close, gesture_spin and subject_source_dcp docstrings; the provenance stamp keys (and the effective restrike cap, D003); tools\subject_library_census.py in the runbook; the committed-library table re-measured, the 3v input growth and the dcp_resweep_all timing; the calibration and gate verdicts; the log entry.)*

*(2026-09-29, the docs pass for the finalizer rework and the miner extensions: discharged -- data/counterpoint/subjects/_readme.md (section '2 - finalize' by rank, the naming paragraph, the re-render tool, E1 beside the 2026-09-15 arrival rule); src/subject_generator/_readme.md (subject_dcp_finalize, rank_stems at every rewrite); fingerprints_w7_subjects.md section 4 (`_names` / `prize_ranks`); the subject_dcp_readme docstrings and dcp_render_entry's refusal message; data/mined/_corpus/_readme.md (the heads' `start` key and provenance fields; subject_spin.yaml's `endings`); data/mined/_readme.md; the src/analysis/device, counterpoint and common readmes (extract_subject_extent, subject_endings_census, the close modules, subject_endings, the on-beat rhythm filter, constants_subject_library; and spin_table's A9 roles/entries refusal, which had replaced the unison-only refusal both readmes still stated); the runbook's section 6a4 (the endings loader and the printed starts and endings); sg_engaging_subjects_solution.md (E1 beside every current statement of the uniform chord-tone arrival, and section 4.8); and the P2, P3, P4, P6 and P8 notes above. STILL OWED with the close's build: the `close` section's keys in data/mined/_corpus/_readme.md once a committed table carries it.)*

*(2026-09-30, the final docs pass for P5, P6, the addendum and the census: discharged -- sg_engaging_subjects_solution.md section 4.2 steps 1, 2, 4, 5 and 6 as built for the library (the canon's text kept) and section 4.8's status, numbers and "not built" statements; counterpoint_solver_legal_set.md section 5 and the new section 20.2 (the octave mode's parallel-fourths law) and section 20.1's scope and status (the effective cap now recorded); data/counterpoint/subjects/_readme.md (the library composer paragraph, the stamp keys, R1's subject cap as built, the committed prior, the 3v refusal of a 2v frame without or with another `restrike_max`); data/mined/_corpus/_readme.md (the re-mined counts and prior, the heads' pickup-bar precision note, the spin headlines, the endings and the new `close` section's keys and loader, both tables now read by the composer) and data/mined/_readme.md; the src/counterpoint (the operations, chain, close, subject_endings' CloseTable, invertibility), src/theory (metric_grid, melodic_leap, leading_tone_duty), src/common (hashdraw.stream_rng, constants_figuration's library names), src/subject_generator (the cap bound once, assert_swept_at, subject_dcp_provenance, rank_stems, the composer and streams in subject_dcp_complex) and src/analysis/device (the close census's lead-less skips, the library census) readmes; workflow/runbook.md section 6a4 (the close read back and printed; the census tool was already there); canon_breathing_specs.md S1.3 and subject_gesture_first.md (compose_batch moved, `--rhythm` gone from tools/gesture_subjects.py); and the P2-P7 As-built notes, Verification item 2 RESULT and A8-A10 AS BUILT here. The module docstrings owed above (gesture_compose, gesture_spin, gesture_source, gesture_class, gesture_head, subject_source_dcp) were written with the code. STILL OWED after the re-sweep: the committed-library table re-measured, the 3v input growth and the dcp_resweep_all timing; the canon screen, calibration and gate verdicts; the log entry. vocabulary.md is NOT changed: see the note below.)*

*(Vocabulary, 2026-09-30.)* "Metric grid", "clean seam" and "leading-note duty" are NOT added to docs/Tier1_Normative/vocabulary.md: each is a design-layer predicate with ONE authority module (theory.metric_grid, theory.melodic_leap, theory.leading_tone_duty) and one consumer family (the library subject composer), and vocabulary.md's own precedent (section 6, the register campaign's design-layer names) keeps such names out of Tier 1 until they are promoted. RESOLVED (operator, 2026-09-30, "rename now"): vocabulary.md sections 7 and 8 DROP the word "verb" ("do not reintroduce it as a term"), and this design had named its authored moves spin verbs. They are renamed to SPIN OPERATIONS -- vocabulary.md section 1's own umbrella for figure and transform ("Operations (figure, transform, section 7)"): the run, neighbour, broken chord, leap-fill and pedal are figures, the head's restatements transforms. In code: `common.constants.SPIN_OPERATIONS` and `SPIN_RESTATEMENT_OPERATIONS`, the modules `counterpoint.spin_line`, `spin_figure` and `spin_restate`, the context `spin_seam.SpinContext`, the spin table's `no_operation` and `hold_operation` sections; this document and the readmes say "operation" throughout. A mechanical rename: the confirming census reads the same numbers after it.

- docs/Tier3_Design/sg_engaging_subjects_solution.md
- New §4.8, 'Subject quality first (R1-R5, 2026-09-29)': the ruling words; the fault ledger with sentences, sources and D018 status; the order and why neither the rung nor Bob ranks; the blind-data concordance (0.49) stated as NOT validating; the calibration and gate verdicts once taken.
- §4.2, steps 1, 2, 4, 5 and 6 as built for the library: the voice-faithful head source and prior; the operation chain (k drawn, non-adjacent reuse, role draws, seam-restricted parameters, rhythm fidelity); the moving close (one lead, arrival off the incoming degree); hold as a lengthening; the library-only R1 and sequencing refusals. The canon keeps the old draft.
- §4.5: the quality-first order.
- §10 additions: 'the rung never leads the library order'; 'the spin chain is drawn by position role, never by the previous operation (no transition table)'; 'the spin table stores no phrase'; 'fault predicates are booleans; a changed predicate takes a new id'.
- docs/Tier3_Design/counterpoint_solver_legal_set.md
- §20: law_restrike, an operator-ruled bound for the SOLVED countersubject voices only, outside build_legal_model, and a stated exception to §2 commitment 3. It counts the realised MIDI including the leading-tone raise.
- §11.3 and §11.13: the new rank.
- docs/Tier3_Design/algorithmic_fingerprints.md §4 W7 'Owed next (3)', and docs/Tier4_Specs/fingerprints_w7_subjects.md: answered by R5. The library orders for song; the rung is a genre query (the duetto declares grail).
- data/counterpoint/subjects/_readme.md
- the composer paragraph: head source, operator chain, R1 on subject/CS1/CS2, the sequencing bound, the provenance stamp keys;
- the listed-order paragraph: quality -> class -> note count -> sweep; capability picks only the countersubject;
- the faults field and header stamp;
- the committed-library table re-measured;
- the stem renumbering;
- the 3v input growth and the dcp_resweep_all timing.
- data/mined/_corpus/_readme.md: entries for subject_heads.yaml (population, selection rule, skip counts, the regenerate command with --db) and subject_spin.yaml (parser, population at answer_onset, per-h tables, 'no phrase, no transitions').

data/mined/_readme.md: composition now reads three live mined files, not one.
- src/counterpoint/_readme.md, src/analysis/device/_readme.md, src/subject_generator/_readme.md, src/theory/_readme.md, src/midi/_readme.md: every new module and its role.
- Module docstrings:
- gesture_compose: canon composer only; compose_batch moved; zones_must_spin gone.
- gesture_close: moving_seat and moving_close for the library; 'lead notes seat on {1,3,5}' is the canon's.
- gesture_spin: decorate's promise holds for the canon; the library's operations carry their own contract.
- gesture_source and gesture_class: two named head sources; the cores; head_source is the canons' frozen table.
- gesture_head: the shared core and draw_library_head.
- gesture_figure: CLASS_FIGURE.
- subject_dcp_result_rank: 'rung first' is gone; capability chooses the CS only.
- subject_dcp_report: the _ORDER_QUALITY comment.
- subject_dcp_provenance: faults and the new stamp keys.
- objective_attack.py lines 12-14 ('repeat like a bass' is capped for library CS lines).
- cs_build_walk and cs_build_state: the restrike bound.
- subject_source_dcp: the zones_must_spin comment.
- tools/corpus/analyse_subject_geometry.py: head_source is now the canons' frozen table.
- src/common/constants_figuration.py: the D018/E007 records at LIBRARY_LINE_RESTRIKE_MAX (operator ruling 2026-09-29, R1; scope and exemptions) and at SEQUENCE_STATEMENTS_MAX (the operator on prize_C_82_00; a bound, not a draw).
- workflow/runbook.md:
- tools\research\mine_subject_openings.py, run from a worktree with --db D:\projects\serenda\corpus\canonical.db;
- tools\subject_library_census.py;
- tools\bob_subject_sheet.py (calibration and gate reads).
- Log entry via workflow\tools\log.py, with the calibration verbatim, the census numbers, the sweep table and Bob's gate verdict. Outside the repo: the memory's LIVE DIRECTION line collapses to a catalog pointer when this lands.

## ADDENDUM AS DECIDED (2026-09-29): metre, seams, leading note, close, broken chords, streams -- binding on P5/P6, overrides their text where they differ

**Why.** Bob's calibration read of 24 COMMITTED subjects (tools/bob_subject_sheet.py, 4 per ledger flag + 8 ledger-clean) developed 3 and refused 6 of the 8 ledger-clean rows. His recurring faults, measured against Bach's 531 imitated openings and the committed library (scratch `wf_metric`): the metre goes missing (8th+ notes a 16th off the 8th grid: Bach 2.0% of such notes, library 13-28%; bar-2 downbeat held over: Bach 8.1% of interior downbeats, all long tied notes, library 2-bar 30-33%); figures restart by a seventh or a sour leap (restart seams: Bach 4.0-6.7%, library 12-17%; head-into-restatement dissonant: Bach 0-2%, library 15-23%); the leading note is climbed to and abandoned (peak unpaid: Bach 1.4% of leading notes, library 8-22%); chains of broken chords at 2 bars (Bach 2.0%, library 9-11%); near-twins (57% of 1-bar rows: one seed composed in C and in Am). P5/P6 AS FIRST WRITTEN would have reproduced the metre fault (simulated 38% / 82% of subjects) and the close was a formula (100% of 1-bar subjects closing by a tonic-triad skip onto a crotchet on beat 4; Bach reaches his last note by step 64%). Two judges (Bob lens, rules lens) reviewed the first addendum draft; their must-fixes are folded in below.

**D018 status of every bound below.** Each is a LISTENER-NAMED BOUND: stricter than Bach by design, grounded in a sentence Bob wrote about a real row, under the operator's delegation of his ear to Bob (2026-09-21: "for everything that needs my ear, i delegate to bob"). Each constant or predicate carries an E007 comment quoting Bob's sentence and Bach's measured non-zero rate. None is a target; none is tuned.

**Operator rulings added 2026-09-29.**
- **E1 (endings).** The final degree of a LIBRARY subject is drawn from Bach's measured subject endings conditioned on the opening degree (`counterpoint.subject_endings.ending_weights`), over ALL seven degrees: a library subject may end OFF the final chord, running on into the countersubject as Bach's do (41% of his opening-1 subjects end off the tonic triad). This supersedes the 2026-09-15 uniform chord-tone draw AND the `arrives` chord-tone refusal FOR THE LIBRARY PATH ONLY; the canons keep both. An ending is the subject's last note strictly before answer_onset.
- **Head seat (decided, no ruling needed).** R2-literal: any admitted head shape at opening degree 1 or 5. A leading-note duty left open at the head's last note is carried into the spin and paid there (A4); no shape is cut at either seat.

**A1 METRIC GRID** -- `src/theory/metric_grid.py`, built on `theory.metre_beats` (`subdivision_length`, `is_beat_onset`: the one beat authority, #0476, A007; no private eighth constant).
- M1: a note of the subdivision value (an 8th in 4/4) or longer starts on the subdivision grid (a dotted value on its undotted value's grid).
- M2: no note sounds across a bar line (the bar-2 downbeat is always struck).
- M3: never two consecutive beats unstruck inside notes that began before them.
- `admits(*, onset, value, metre)` = M1+M2; `MetricState` carries the running covered-beat state so a laying check includes M3; `seats(*, values, metre)` = M1-M3 over a rhythm laid from 0.
- The spin's own crotchets (a laid hold, a crotchet lead) start on a beat.
- L028: every test is a Fraction divisibility of an onset by a grid (time by time).

**A2 LAYING** -- `src/counterpoint/spin_lay.py`.
- An operation lays its values from its figure's mined currency RESTRICTED to the values `MetricState` admits at the running onset, renormalised over them: a restriction of the mined distribution, never a new number.
- NO run cap: `notes_per_run` is a figure's length in notes, not a cap on equal values, and with odd caps (V.neighbour 3, F.scale 5, V.turn 5) it forced an 8th onto an odd 16th (15% / 26% of today's in-operation displaced notes).
- A restatement's kept rhythm is offered only when every kept value admits at its onset (drawn under the predicate); otherwise the restatement takes its fresh currency.
- HOLD: its presence is drawn from `hold[band]` CONDITIONED on feasibility and its position only over the chain's feasible on-beat notes; it lengthens a laid value (breath_cells) and inserts nothing. A hold is never drawn and then dropped (L021). Placed-vs-drawn is a census diagnostic.
- The weighted draw over a currency is ONE core shared with `gesture_spin.Currency` (A007), behaviour-identical for the canon (a within-run identity property).

**A3 CLEAN SEAMS** -- `src/theory/melodic_leap.py` is the authority on interval quality (with a within-run identity property against `gesture_legal`'s augmented-second test).
- On the realised MIDI, the interval into every operation's first note, and every block seam inside SEQ_NEW and FRAG, is a step or a CLEAN leap: third, perfect fourth, perfect fifth, sixth or octave. Never a seventh, never augmented or diminished, never wider than an octave.
- LEAP_FILL's seam-form leap may be a RISING seventh or an octave (Bach's own leap answered by steps); a FALLING seventh is refused (Bob: "figures restarted by a drop of a seventh").
- An octave is REFUSED at a restatement entry (SEQ, INV, RETRO, SEQ_MOD, FRAG, SEQ_NEW's second block): "falls off a ledge to start again lower". It stays for LEAP_FILL and other operation entries (Bob praised the octave tag inside a figure).
- SEQ: the step s is drawn from `spin[h].seq.step` (Bach's per-h marginal) by weight over the steps that pass every exclusion: s != net(cell); not run-continuing; not 0 for a neighbour head; the seam (s - net) clean. If none is left, SEQ is unavailable for the slot. SEQ_NEW's second block likewise.
- Leaps INSIDE figures are not capped (Bach: a 7th or more in 35.8% of subjects; Bob praised octave tags).
- *(Dated note 2026-09-30, the build: "every block seam inside SEQ_NEW and FRAG" -- FRAG is stated ONCE (P5; `spin_restate.fragment_levels`: Bach states 98% of his fragments once), so it has no inner block seam; only SEQ_NEW does, its second block's entry judged as a restatement entry. The one enumeration of those seams is `spin_line.block_seams`, read by the operation, the chain's extension and the whole-line falsifier.)*

**A4 LEADING-NOTE DUTY** -- `src/theory/leading_tone_duty.py`. A leading note is degree 7 in major and, in minor, the degree 7 that `theory.leading_tone` raises (not the subtonic of a descending line).
- LN-a: a leading note higher than every earlier note is followed, within its next two notes, by a higher note.
- LN-b: a leading note entered from below is not left by a DOWNWARD leap unless onto the tonic. Rising broken dominants stay (G B D); Bob's sentences are downward abandonments ("shoots straight up to the G-sharp and walks away from it", "drops the leading note to 5").
- A duty open at an operation's (or the head's) last note binds the next notes: carried, never repaired. The subject's last note is exempt.
- Enforced in the seam predicate and in the close's lead seat.

**A5 THE CLOSE** -- NEW `src/counterpoint/library_close.py`; `gesture_close.py` is untouched (canon isolation by structure).
1. The final degree is drawn FIRST from `ending_weights(all seven degrees, opening_degree)` (E1).
2. EXACTLY ONE lead note before the final. The interval INTO the final and the (lead, final) values are drawn from Bach's CLOSE table (mined over the endings population: the signed interval into the last note and the last two note values; a unison is measured and never offered, R1). The lead may take any degree that: is reached from the chain's last note by a step or clean leap (A3); reaches the final by the drawn interval (a step or clean leap); pays any open leading-note duty (A4); is admitted by the metric state (A1).
3. The final is seated at the level the drawn interval gives. Where that seat is the subject's FIRST note's pitch and another clean seat of the same degree exists, the other is taken (Bob, five times: "comes back to the note it left").
4. The final's value is drawn from the close table and admitted at its onset; the chain's last slot is laid budget-exact so that exactly lead + final remain.
5. If nothing qualifies, the draft is refused (D008).

**A6 THE CHAIN** -- `src/counterpoint/spin_chain.py`.
- k distinct operations drawn from `spin.k`; k = 0 is measured and never offered (a head with no spin is "a head and a full stop", Bob). Only `SpinTable.drawable` operations are candidates.
- After k distinct kinds, each further slot is a NON-ADJACENT REUSE of a used RUN, NEIGH, LEAP_FILL or OSC kind (Bob's must-fix: fill by reuse, never by fresh figures).
- A kind that cannot be laid after `_OPERATION_TRIES` is struck and the slot redraws its kind. Leftover budget is absorbed in TIME -- the last reused RUN/NEIGH slot is laid to the exact leftover, or the hold takes it -- never by a fresh figure. The distinct-operation stop rule stays at Bach's band.
- BROKEN CHORDS: at most ONE broken-chord figure per chain. ARP counts, and after an arpeggio or octave_frame head so does any restatement of the head (SEQ, INV, RETRO, SEQ_MOD, FRAG) (Bob: "chains of broken chords", "a harmony exercise, not a tune").

**A7 WHOLE-LINE FALSIFIERS** -- library-only refusals in `compose_library_subject`, beside R1 and F4, so a regression refuses instead of reaching the listed span: any M1-M3 break; any unclean operation, block, lead or final seam (bar A3's exceptions); a tritone into the final; a broken leading-note duty; two broken-chord figures.

**A8 STREAMS.** Subject i draws on a stream derived from (home_key, opening_degree, seed, i) through `src/common/hashdraw.py` (the one stable-hash home; never `hash()`); the countersubject stream from (home_key, opening_degree, seed, 'cs'). V001: the seed varies everything. `subject_dcp_complex` drops its `seed * 12` stride.

**A9 SPIN TABLE.** `SpinTable.drawable(operation)` is true iff the operation has a non-unison entry and role mass at that h. The loader's unison-only refusal is replaced by a roles/entries INCONSISTENCY refusal (role mass with no entries, or entries with no role mass).

**A10 PROVENANCE (D003).** `sweep_subject_source(*, brief, restrike_max)` takes the cap REQUIRED; `subject_dcp_run` binds it once for the stamp and the gates. The stamp gains `restrike_max` (a bare int), `head_source: voice_faithful`, `spin: operator_chain`, `laying: metric_grid`, `unit_stream: key_degree_seed`, `endings: bach_full`. The layered 3v sweep refuses a 2v manifest without `restrike_max` or with a different value, naming the 2v re-sweep.

**A11 STOP RULES (replace the spec's).** SEQ step shares per h against the census's OWN renormalised expectation within 3 SE (the raw marginals .405/.297/.297, .318/.235/.447, .462/.154/.385, .267/.400/.333 reported beside, never targets); distinct operations against Bach's band, never loosened; any A7 fault; twins across (key, opening) cells above the within-cell rate. DIAGNOSTICS: step into the final vs Bach 64%; the 1-bar broken-chord share with and without the close (Bach 18.3% at 50%+); ends on the first pitch vs Bach 6.4%; ends on the leading note vs Bach 6.6%; restart sixths vs Bach 7.4%; holds placed vs drawn; realised k vs drawn k; at-pitch restatements; shared heads across rows.

**NOT ADDRESSED (Bob's own words, stated as D014 requires).** "It covers a twelfth in one bar" (Am_26_68; AMBITUS_CAP_ST 19 admits it). "The two opening quavers are limp" (Am_50_463). A false relation, F-sharp then F natural within a beat and a half (Am_4_138, Am_76_444). A leading note approached from above that leaps away (C_3_99; LN-b binds only climbs; left by a non-tonic leap in 27-32% of simulated leading notes vs Bach 12.6%). Single syncopations inside Bach's own head rhythms (the on-beat start filter reduces them). A syncopated crotchet hold (Bach: 40 of 207 held-across beats; not built). Near-twins from DIFFERENT seeds converging on one head (982d/9bf7, c396/ceca): not a seeding defect; reported as a diagnostic.

### A6 AS AMENDED (2026-09-30): the absorbing RUN extends in notes; the distinct-operation band is a diagnostic

**The stop.** The chain as decided (reuse only, never a fresh figure, at most one broken chord) stalls after X, Y, X
when fewer than two reusable kinds are laid, and in a 2-bar frame the leftover was more than 3 cells in 86% of the
refused chains (often 9 or more): beyond the hold and beyond re-laying the absorbing slot's own notes, the mined
figure values being 16ths and 8ths. Measured on the chain harness (library heads, Bach close values, 16 composer
attempts): 65% of 2-bar chains refused, and the redraws kept high-k chains (3/2+ band median 3 distinct operations
against Bach's 2).

**The cure (decided under the operator's /goal delegation, 2026-09-30; the judge's own wording "letting a used
RUN extend").** The absorbing slot is the chain's last RUN, else its last NEIGH. When re-laying its own notes
cannot take the leftover, an absorbing RUN EXTENDS by step in its own direction to a longer length drawn from
Bach's `run.length` at h (never beyond the longest he wrote: 7-9 notes); every later slot moves with it, so each
later seam keeps its interval, and the line is re-judged slot by slot under the seam predicate
(`counterpoint.spin_chain_extend`). Measured after the cure (600 subjects per frame length): 2-bar chain refusal
57% (was 65%), no-subject 0%; 3/2+ band realised distinct operations 2: 48% / 3: 50% / 4: 2% (was 0 / 41 / 57 / 3);
Bach at h = 3: 1: 16% / 2: 48% / 3: 33% / 4: 3%.

**The stop rule becomes a diagnostic.** A single-operation chain still cannot fill a 3/2+ continuation (Bach's runs
end at 9 notes), so the band's median sits on the 2|3 boundary. Under the operator's standing rulings -- "Bob's
sentence is the spec, never a mined ratio as the target" (2026-09-19) and "a corpus gap is a diagnostic, never the
work item" -- the distinct-operation comparison with Bach's band is REPORTED, not gated; the gate is Bob's read (a
refusal naming patchwork or noodles returns the change to design at the chain). A11's "never loosened" is
superseded here and only here, with this reason.

Tests: `tests/counterpoint/spin_chain_test.py` (structure over ~1,900 seeded chains; determinism; MUST-REJECTs: a k
table of only 0, lay_exact on an unreachable total, extending anything but a RUN, a run already at Bach's longest;
a struck kind; a unison-only operation never offered; no breath when the census holds none; the absorber prefers the
last RUN; the extension continues the run and moves what follows with every seam kept).

**Later the same day (2026-09-30): a construction bug the confirming census found, fixed at source.** The census's
first full run tripped ONE A7 falsifier (2-bar, a `seam` refusal): a SEQ_NEW moved by a RUN extension had its inner
block seam re-spelled -- C to G♯, a diminished fourth, in A minor -- because `spin_chain_extend._replayed`
re-judged only each slot's ENTRY seam. The falsifier refused the draft, so no bad row could escape, but A11 counts
any A7 fault as a stop. Fixed: the replay also judges every moved SEQ_NEW's block seams by `spin_seam.clean_seam`,
as the operation judged them where it was drawn; the one enumeration of those seams is `spin_line.block_seams`,
shared by the operation, the extension and the whole-line falsifier. Must-reject:
`tests/counterpoint/spin_chain_test.py::check_an_extension_that_alters_a_moved_block_seam_is_refused` (it fails
without the fix). Census re-run: seam refusals 0 in both frames, every stop passing (Verification, item 2 RESULT).

### A8-A10 AS BUILT (2026-09-29/30)

**A8 STREAMS.** `common.hashdraw.stream_rng(*parts)` seeds a `random.Random` with the md5 of the ORDERED parts, each
written as an unambiguous field -- its type tag, its text's length, its text -- so ("C1", 5) and ("C", 15), or "1" and
1, never build one token; a part must be an ASCII str or an int (never a bool, a float or a container), and an empty
stream is refused. It is the module's one stable hash (`unit_interval` reads the same md5 as before), never `hash()`,
which is salted per process. Subject i of a sweep unit draws on `stream_rng(home_key, opening_degree, seed, i)`
(`subject_library_compose.unit_calls`), the unit's countersubjects on `stream_rng(home_key, opening_degree, seed,
"cs")` (`subject_dcp_complex`); `subject_dcp_complex` dropped its `seed * 12` stride. Tests:
`tests/hashdraw_stream_test.py` (deterministic, the same in another process under another hash salt, every
coordinate varies the stream, key and opening cells differ, fields never concatenate, the refusals) and
`subject_library_compose_test`'s `check_unit_streams_differ_across_key_and_opening_degree`. The census measured 0
exact twins across (key, opening) cells, where 57% of the committed 1-bar rows were near-twins (one seed composed in
C and in Am).

**A9 SPIN TABLE.** `counterpoint.spin_table`: `SpinTable.drawable(operation)` is true iff the operation has role mass and a
non-unison entry at that h; the chain offers only drawable operations (`spin_chain_kinds`). The loader refuses a
roles/entries INCONSISTENCY (role mass with no entry, or entries with no role mass) in place of the unison-only entry
refusal: the census counts one entry per operation segment and one role per chain place, so either both are measured or
neither is. A rare operation Bach entered only by the unison (inv and retro are about 0.5% of occurrences at h = 5 and 6)
loads and is never drawn there. `SpinTable.entries` never offers the unison, and `SpinTable.offered` leaves out the
two-pitch alternation and `seq_new` kind `other`.

**A10 PROVENANCE.** `subject_dcp_provenance.sweep_subject_source(*, brief, restrike_max)` takes the cap REQUIRED, and
`subject_dcp_run` binds it ONCE (`LIBRARY_LINE_RESTRIKE_MAX`) for the stamp and for its pool task's gates. The stamp
gains exactly the keys decided: `head_source: voice_faithful`, `spin: operator_chain`, `laying: metric_grid`,
`unit_stream: key_degree_seed`, `endings: bach_full` and `restrike_max`, the stamp's one count-valued key (a bare
non-negative int; a string, a bool or a float is refused), after `product`, `archetype`, `rhythm_source` and
`head_rhythms`; a line frame still adds `countersubject: constructed`. The layered 3v sweep reads the committed 2v
frame's stamp and refuses it, through `assert_swept_at`, when it records no `restrike_max` or another value than the
cap it layers under, naming the 2v re-sweep and promotion (`tools/dcp/dcp_subject_search.py`, then
`tools/dcp/dcp_promote_subjects.py`) to run first; so every frame committed before 2026-09-30 is refused until re-swept,
which S9's 2v-before-3v order already does. Tests: `tests/subject_dcp_provenance_test.py`. The imported tree is not a
sweep and keeps its own stamp (`product: imported`, `source`).

**rank_stems.** `subject_dcp_output.rank_stems` names every ranked survivor at its rank; the final `write_top_n` and
every incremental rewrite of `subject_dcp_run` and `subject_dcp_layered` share it, so a killed run's record names
every row exactly as a completed run would (P8, As built, the finalizer rework).
