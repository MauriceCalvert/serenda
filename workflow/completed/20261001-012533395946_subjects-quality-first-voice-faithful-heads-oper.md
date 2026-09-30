## 2026-10-01 (01:25) — Subjects quality first: voice-faithful heads, operation-chain spin, R1 cap, quality-first order -- re-swept, E010 clean, Bob gate overridden on Bach precedent, landed

Subjects quality first (operator rulings R1-R5, Q1-Q3, E1; spec docs/Tier3_Design/subject_quality_first.md):
the DCP library's subjects are composed from Bach's own heads (voice-faithful re-mine), spun by a drawn chain of
authored operations with Bach's spin census behind every parameter, closed onto Bach's endings, capped at ONE
re-struck note (subject, CS1, CS2), and listed SUBJECT QUALITY FIRST.

Session 2026-09-30 (af1ab0dd), resuming the handoff:
- Wiring verified. Two stops fixed at source, each with a must-reject that fails without it: (1) a RUN
  extension moved a later fresh sequence onto an altered block seam (C to G-sharp in A minor) -- the replay now
  judges moved block seams (spin_line.block_seams, one enumeration shared with the operation and the falsifier);
  (2) the octave invertibility mode admitted parallel fourths, which invert to parallel fifths (pre-existing,
  exposed by the library subjects) -- the law is added (invertibility, tests/counterpoint/invertibility_test.py).
- Confirming census: every A11 stop passes, 0 A7 faults; the 3/2+ distinct-operation band is a diagnostic
  (A6 as amended) and the report now labels it so.
- Canon zero-move screen STOPPED by the operator ("we've dropped canons") at 46/46 finished pieces identical.
- Vocabulary: "verb" renamed "operation" on the operator's word (vocabulary.md section 7): spin_line /
  spin_figure / spin_restate, SpinContext, SPIN_OPERATIONS; census identical after it.
- Pre-E1 wording removed (endings census header, loader refusals, miner report); docs pass over 20 files.
- Rebased onto master 97ee94c72; heads/spin re-mined on the WTC-II-keys corpus (heads: stamp only; endings:
  four cells); census re-run passes. master's entry_seam_law re-typed NOTE_LETTERS (L002 red) and kept its own
  interval-quality table (A007): now reads theory.melodic_leap.altered_by_letters, identical on 127,500 calls.
- Targeted tests: 2,472 pass after the rebase (155 files, 6 processes; the one red, L002, fixed); lawcheck and validate clean.

Rebased onto the countersubject close (81c25ea7b): every CS closes with its subject; the close's new solver tests
pass the library's required re-strike cap; 2,512 targeted tests green.

RE-SWEEP (all six frames, tools\dcp_resweep_all.cmd at 32 workers, run by the operator): promoted; every frame's
gates pass -- stamp restrike_max 1 + composer words; 0 subject/CS1/CS2 lines over the cap; every listed row
fault-free (a faulted grail sits at the back of the prize span by design); every row closes (597/597, 508/508,
500/500, 500/500, 513/513, 187/187). Prizes: 1-bar 2v 97 (63 maj / 34 min), 1-bar line 8, 2-bar 0, 2-bar line 0,
1-bar 3v 72 (47 / 25), 2-bar 3v 0. 4-4_2bar_bar_2v holds 397 of 400 units (three MemoryError crashes under other
sessions' load; kept as swept by the operator's ruling, recorded in its manifest's failed_units). The operator
heard the new prizes mid-sweep: "the prizes are much better".

E010: Q1 set SQ (inventions C/G/Am/Dm x 1000-1009, duettos C/G/Am/Dm x 1000-1004, sinfonias C/Am x 1000-1004),
run by the operator. First run 2 range errors (F#6 over the harpsichord's F6; invention Am/1001 bar 4 and C/1008
bar 2): the exposition's register seat ignored the answer's own accidentals -- fixed at root (597456262, the seat
judges each line as it sounds; must-reject tests/exordium_seat_sounding_test.py). Second run 70/70, 0 errors;
q1.py diff: only the two predicted pieces moved.

REBASED onto master 5234e80e6 (N-voice K12c: the checker holds no instrument). One conflict, in the import block of
tests/counterpoint/solve_layered_test.py: master's scoring_free_faults hook plus this branch's
LIBRARY_LINE_RESTRIKE_MAX, both kept. None of the branch's 154 changed .py files reads a removed checker default.
The targeted tests pass, 2,530 of 2,530 in 6 processes, including tests/sweep_no_instrument_test.py (red on the
branch before K12c). K12c's own gate shows Q1 identical, so E010 stands.

BOB GATE (subject_quality_first.md Verification 8; everything archived in the main checkout's
output\subject_quality\gate\):
(a) Bare subjects: 60 rows, the first 12 listed of the four 2v frames plus the first 12 prizes of 4-4_1bar_bar_2v.
- ALL FIVE SHEETS REFUSED. 16 of the 45 distinct subjects developed: the two 1-bar frames list the same subjects,
  487 of 500 shared, a Q2 consequence recorded for the operator.
- A SAME-PROMPT CONTROL on master's old library refused all five sheets too and developed 7 of 47, naming the faults
  this change removed: restrikes, one-chord subjects, broken-chord chains, sameness.
- 0 new rows carry a ledger fault.
- His reasons, measured (Bach = the voice-faithful imitated subjects, first 16 notes; per interval):
  - endings off the chord: ruling E1;
  - tritones: Bach 8.3 per mille; 1-bar 7.8-8.2; 2-bar 14.2-17.7; the old library 16-30;
  - major sevenths: Bach 1.3; new 0.2-1.4;
  - F/F-sharp mixtures: 0 wrong-way against Bach's own 12%;
  - the bar frame: inherited;
  - near-twin pairs: 48-51 per 500 against 215-347.
- OVERRIDDEN by the operator's ruling, given mid-session: "if bach does it and that's the only problem, override
  bob. bob is not infallible". Recorded in way_of_working.md item 4 and CLAUDE.md.
(b) Pieces (Q1 SQ output):
- invention Am/1002 PASS.
- invention C/1000, G/1005, duetto G/1001 and sinfonia C/1000 FAIL. Each pre-change TWIN (master's tree, old
  library, the same seed, the Q1 flags) was read under the same prompt: every twin FAILS, on the same fault families
  at the same plan positions (link episodes that stall, one-key middles, struck dissonance, the sinfonia's final
  leading note). Those are inherited engine faults.
- The re-struck subject, every twin's first or second fault, is gone.
- Bob on the new subjects: "real profile", "vivid", "memorable". On the old: "knocks three times", "the tonic chord
  with every note doubled".
- Released.

DELIVERY: d:\downloads\serenda\subjects_quality_first\ (34 files + README):
- the 5 pieces, 6 prize demos and 6 line demos, all OURS_;
- harpsichord-forced through reaper_render (harpsichord3 for the wind-trio sinfonia);
- each render's temperament certificate passed; measure_temperament reads UNDECIDED on these near-C keys, and every
  piece measures closer to Werckmeister III than to equal.

Recorded, not built (the operator's call):
- the 2-bar tritone excess comes from diatonic restatement (FRAG/SEQ), and no interval-quality law binds inside a
  restated block;
- the 1-bar frames share 487 of their 500 listed subjects;
- octave-invertible pairs turn a beat-2/3 fifth into a bare fourth (a pre-existing invertibility law).

Also: the calibration read's verbatim, never archived, was recovered from the build workflow's journal and archived
in the main checkout's output\subject_quality\calibration\, the path the spec names.
