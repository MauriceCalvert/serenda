# dep-b weave realizer -- session handoff (continue in this worktree)

Written to hand a fresh session the exact state, the ruling that reframed the work, and a
de-risked recipe so nothing below is re-derived. Companion to `nvoice_weave_realizer.md` (the
design) -- but read the **PIVOT** first: it supersedes that design's "automatic planner" for the
Example-A/B/C deliverable.

## STATUS: BUILT (2026-08-30) -- GREEN, uncommitted, awaiting operator commit approval

> **HISTORICAL (corrected 2026-09-15): committed.** Everything listed below as uncommitted landed on master @c6c9ebaa: `src/weave/`, `tests/weave_realizer_test.py`, `tools/weave_capture_frames.py`, this doc, `nvoice_weave_realizer.md` and the two fable docs. The worktrees named in §4/§5 no longer exist. dep-a landed @290e4fef, and the mined sinfonia weave grammar @16964247. `weave_cadence.py` (§1) was excised @3fc25b3f. The live sinfonia scheduler is `weaver.weave` (@44d7c264, `weaver_implementation_plan.md`), not this frame reproduction.

The general frame-driven planner is built and reproduces Example A, B and C **note-for-note**
(pitch AND duration) against `tools/weave_prototype/out_woven_{A,B,C}.json`, and every realised
surface is **E010 audition-fit (0 errors)**. 22 targeted tests pass; lawcheck `--new-only` clean;
M008 measured directly (frame 76/80, generator 76/80, each frame-data module 3/80). Landed files:

- `src/weave/weave_frame.py` -- the planner: `Statement`/`Tone`/`Clip`/`Frame` ops + `resolve_line`
  (base / `X[i:j]` slice / `Xinv{c}` inversion) + `realize_frame` (pure, no search, no gate
  feedback -> A005-deterministic).
- `src/weave/weave_line.py` -- added `inverted(line, axis)` (the diatonic mirror B's `Sinv4` needs).
- `src/weave/weave_complex.py` -- added `example_b()` / `example_c()` complexes.
- `src/weave/weave_example_{a,b,c}.py` -- the captured frame LITERALS + `example_{a,b,c}_woven()`.
- `tools/weave_capture_frames.py` -- the deterministic generator that re-emits the frame literals
  from the vendored prototype (`--proto tools/weave_prototype` after this branch rebases onto master).
- `tests/weave_realizer_test.py` -- 8 added property/reject tests (determinism, resolver, gate, clips).
- MIDIs rendered to `d:\downloads\serenda\weave_realizer_{A,B,C}.mid` (A byte-identical to the
  prototype's `weave_A_woven.mid`).

**Three findings that EXTENDED §2's recipe (the recipe as written was slightly incomplete):**

1. **The rest pass is part of the ground truth for A and B.** `exa/exb_build.main()` write the JSON
   AFTER `grammar_rest_pass(build())` (A clips 9 tails, B clips 5; C's `main()` runs NO rest pass).
   So `build()` alone does NOT equal `out_woven_{A,B}.json`. The frame captures those clips as
   explicit `Clip` ops (final durations), so `realize_frame` reproduces them with no gate feedback --
   cleaner and more robust than porting the prototype's search (which would hinge on the serenda gate
   agreeing with the prototype's `gate.py`, and it does NOT: see finding 3).
2. **The frame stores a serenda-native `seat_octave`, not the prototype `seat_d7`.** The prototype's
   `slice_line` keeps UN-rebased pitch-levels (`S[3:8]` opens on pl=7), while serenda `sliced()`
   re-bases to 0 -- so `seat_d7 // 7 - 1` is the wrong anchor for a re-based slice. The generator
   instead SEARCHES the unique integer `seat_octave` whose realised pitches equal the prototype's
   (diatonic_pos_to_midi is monotonic, so it is unique) and stores that. Works uniformly for
   base/slice/inversion; no `//7-1` fudge survives.
3. **The reproduction is a DEV acceptance check, NOT a committed golden test (E008).** laws.md E008
   forbids golden files / byte-identity guards in the suite, and governs over this handoff's §3.4
   ("add the three note-for-note checks to the test file"). The note-for-note check is run and
   reported during development (scratch); the committed tests assert PROPERTIES (determinism,
   resolver, clip mechanics, and E010 audition-fitness). The realised surfaces are NOT clean under
   `PAIR_GATE_HARD_KINDS` (that unconditional gate is the SOURCE-COMPLEX certifier and flags
   idiomatic stretto crossings/unisons D012 demotes, plus cadence-scoped rules it cannot place); they
   ARE clean under the E010 audition gate (error-severity), which is the gate a realised piece
   auditions under. This is the "checker is a floor" §6 already flagged.

Everything below §1 remains accurate as the settled design.

## 0 - THE PIVOT (operator rulings this session -- binding)

- **The port must REPRODUCE the prototype's demonstrated Example A, B and C note-for-note.**
  Operator, on A/B seen side by side: *"if they are not byte-identical it sounds like a problem."*
  and, on the deliverable choice: **"General planner, but it must match A"** (and then: *"and B and
  C"*). So: a general, frame-driven planner whose A/B/C output equals `weave_A/B/C_woven`.
- **The auto-planner I built was the WRONG deliverable.** It invents its own itinerary and searches
  its own seats/dwells, so it produced a *different* 14-bar piece (rejected). The "register-plan
  gap" I reported (bottom pair a 7th, not an octave) is a **symptom of that divergence**, NOT a
  thing to fix -- the reproduction inherits the prototype's exact register plan (bottom gap 15).
- **MUST NOT whack-a-mole.** Do not tune seats/dwells/centres to close any measured gap. If a
  reproduction differs from ground truth, find the root (usually a wrong anchor/ficta), never a knob.

## 1 - What is CORRECT and reusable (keep as-is)

`src/weave/` foundation modules, all lawcheck-clean, within M008 caps, 14 tests pass
(`tests/weave_realizer_test.py`):

- **`weave_line.py`** -- `WeaveLine(degrees, durations, pitch_levels, name)` + `transposed(line,
  level)` (rotate degrees mod 7; `weave_line.transposed` deleted at the parts core's W, 2026-09-30: no caller) + `sliced(line, i0, i1)` (cell, pl re-based to 0). Correct.
- **`weave_note.py`** -- `Placed(pitch, onset, duration, voice, degree, role, prov)` +
  `to_notes(placed, key)` (-> `common.domain.Note`) + `surface_sorted` (asserts a voice is
  monophonic). Correct.
- **`weave_place.py`** -- `realize_line(line, key, seat_octave, level, voice, onset, role, prov,
  pace, ficta, drop_head, drop_tail)` (`pace` REQUIRED since O.1b, 2026-10-02: the part's pace for this role, `WeaveComplex.pace_for`;
  None = the line note for note, `paced_notes`). **VERIFIED byte-identical** to
  `theory.harmony_realise.realise_statement_voices` (pitch parity test passes). This is the
  placement primitive the reproduction rides. Also `seat_octave_for` (seat search -- only for the
  future derived path) and `place_stack` (seat_triple wrapper). (`place_stack` was deleted at the
  parts core's W, 2026-09-30, `nvoice_parts.md` S10.6 item 143: it had no production caller, and its
  one calibration check reads `theory.stack_seat.seat_triple` directly.)
- **`weave_gate.py`** -- `gate_faults` / `is_clean` = `checker.piece_checker.check_piece` filtered
  to `PAIR_GATE_HARD_KINDS`. The authoritative gate (do not modify check_piece).
- **`weave_complex.py`** -- `WeaveComplex(lines, key, metre, compass, bands, centres)` +
  `example_a()` (the Example-A literal complex, invariant-verified) + `from_pair(pair, ...)` (adapts
  a dep-a `GeneratedSubjectPair` via `counterpoint.certify.triple_lines`). (Since the parts core's W,
  2026-09-30, `nvoice_parts.md` S10.6 item 141: the complex also carries a REQUIRED
  `parts: WeaveParts`, which `from_pair` takes, and its voice keys are PART indices placed top to
  bottom by `parts.order`, never ranked by the index itself.)

The tables/search machinery (`weave_entry` transposition_levels / tonal_answer, `weave_episode`
sequence_models / episode_notes, `weave_dwell`, `weave_cadence`, `weave_stretto`, `weave_rest_pass`,
`weave_measure*`, `weave_plan`, `weave_render_midi`, `tools/weave_compose.py`) is the **derived-coordinate
path** for future non-reference complexes. It is NOT used for reproduction. Keep it (additive), but
`weave_plan.compose_example_a` (the auto itinerary) is superseded by the frame approach below.

## 2 - The reproduction recipe (de-risked, exact -- proven this session)

The prototype (`tools/weave_prototype/`, vendored on master at commit 0b7ccd71; also in the main
checkout `serenda/tools/weave_prototype/`) builds each example by a hand-authored plan of two calls:
`stmt(voice, line, k, seat_d7, t0, prov, ficta, drop_head, drop_tail)` and
`hold(voice, t0, dur, letter, octave, prov, alt)`. Map each into the machinery:

- **Statement -> `realize_line`.** `anchor = seat_d7 // 7 - 1` (VERIFIED 8/8 against ground truth,
  including transposed statements and the stretto follower). So `stmt(v, line, k, seat, t0, ficta,
  dh, dt)` becomes `realize_line(line=<line or slice>, key, seat_octave=seat//7-1, level=k, voice=v,
  onset=t0, ficta=dict(ficta or {}), drop_head=dh, drop_tail=dt)`.
- **Tone (dwell/clausula) -> held `Placed`.** pitch = `12*(octave+1) + NATURAL_SEMIS[letter] + alt`
  with `NATURAL_SEMIS = [0,2,4,5,7,9,11]` (letters C D E F G A B = 0..6). Exact, key-independent.
  For `Placed.degree`, a placeholder is fine (degree is not in `PAIR_GATE_HARD_KINDS` and no
  harmonic_grid is passed); e.g. degree of the letter in the key, or 1.
- **Capture the exact plan automatically** (no hand transcription). Add the prototype dir to
  sys.path, monkeypatch its `stmt`/`hold` to record args, run `build()`:

  ```python
  import sys; sys.path.insert(0, 'D:/projects/serenda/tools/weave_prototype')
  import exa_build  # exb_build / exc_build for B / C
  rec = []
  _s, _h = exa_build.stmt, exa_build.hold
  def ws(voice, line, k, seat, t0, prov, ficta=None, drop_head=0, drop_tail=0):
      rec.append(('S', voice, line.name, k, seat, str(t0), ficta, drop_head, drop_tail))
      return _s(voice, line, k, seat, t0, prov, ficta, drop_head, drop_tail)
  def wh(voice, t0, dur, letter, octave, prov, alt=0):
      rec.append(('T', voice, str(t0), str(dur), letter, octave, alt))
      return _h(voice, t0, dur, letter, octave, prov, alt)
  exa_build.stmt, exa_build.hold = ws, wh
  exa_build.build()          # Example A -> 63 ops (39 statements + 24 tones)
  ```

  (Line names come through as `line.name`: 'S' / 'CS1' / 'CS2' or a slice like 'S[3:8]', 'CS1[0:3]'.
  Resolve a slice name back to a `WeaveLine` via `sliced(cx.lines[id], i0, i1)`.)
- **Ground truth for verification:** `serenda/tools/weave_prototype/out_woven_{A,B,C}.json`, key
  `"notes"` = list of `[onset, dur, name, midi, voice, prov]`. The realized surface must equal it
  note-for-note, comparing the sorted set of `(Fraction(onset), voice, midi)`.

## 3 - What to BUILD next (immediate steps)

1. **`weave_frame.py`** -- the general frame planner: frozen `Statement` and `Tone` ops + a Frame
   (a tuple of ops) + `realize_frame(cx, frame) -> list[Placed]` applying section 2's maps, then
   `surface_sorted`. A line-name resolver (`'S'`/`'CS1'`/`'CS2'`/slice) -> WeaveLine. This IS the
   "general planner" the operator asked for.
2. **Example frames as data.** One module per example (`weave_example_a.py` etc.): `EXAMPLE_A_FRAME
   = (Statement(...), Tone(...), ...)` -- generate the literal from the capture in section 2 (a big
   tuple literal is ONE M008 statement). `realize_frame(example_a(), EXAMPLE_A_FRAME)` must equal
   `out_woven_A.json` note-for-note. **Do this for A first, verify, then B, then C.**
3. **`example_b()` / `example_c()` complexes** in `weave_complex.py` -- read the lines + compasses
   from `tools/weave_prototype/exb_data.py` and `exc_data.py`. B = 4 voices, C major, 3/4 (metre
   (3,4)); C = 3 voices, E minor, 6/8 (metre (6,8), an asymmetric trio -- bass never bears the
   subject). The machinery is voice-count/metre-general (voice is an int; compass/bands/centres are
   dicts; metre flows through), so N=4 and 6/8 need no special-casing -- but VERIFY.
4. **Verify all three note-for-note**, gate-clean under `PAIR_GATE_HARD_KINDS`, deterministic. Add
   the three note-for-note checks to the test file. Render each to `.mid` (via
   `weave_render_midi.write_surface_midi`) and A/B them against `weave_A/B/C_woven.mid`.

Was proven this session: the anchor formula (8/8) and pitch parity. NOT yet done: the full-frame
realization + note-for-note compare (the very next action). frame_A.json was captured to a
scratchpad but scratch does not survive a fresh session -- re-run the capture (it's deterministic).

## 4 - Dependencies (do NOT discard; land each on master separately, in order)

- **`serenda-wt/cs2-pipeline`** = dep-a, the cs2 SOURCE (28 uncommitted files: the `subject_generator`
  DCP pipeline + untracked `data/counterpoint/subjects/4-4_1bar_bar_3v/` = **183 certified triples**).
  My `from_pair` consumes these. GREEN per its own tests; held awaiting operator read.
- **`serenda-wt/sinfonia-weave`** = the mined grammar (6 untracked files: `data/mined/sinfonias/
  weave_grammar.yaml`, `tools/research/mine_sinfonia_weave.py`, `nvoice_weave_grammar.md`, tests). The
  Step-4/5 numbers currently hard-coded in `weave_rest_pass._TARGET_BEATS` / the measure targets come
  from here; landing it lets the realizer read the artifact. 11 tests pass; held.
- Recommended integration order: sinfonia-weave -> master, then cs2-pipeline -> master, then this
  dep-b work (rebased on top). Each is its own ff + review + approval. Never bundle them into this
  branch.

## 5 - Git / worktree state

- This worktree `serenda-wt/weave-realizer` (branch `s/weave-realizer`) is off `22d8c337`. Master is
  now `0b7ccd71` (prototype vendored into `tools/weave_prototype/` -- orthogonal). Nothing committed.
- Consider `git merge --ff-only`/rebase onto master so `tools/weave_prototype/` is in-worktree (it is
  currently read from the main checkout path `D:/projects/serenda/tools/weave_prototype/`).
- Uncommitted here: all of `src/weave/`, `tests/weave_realizer_test.py`, this doc +
  `nvoice_weave_realizer.md`, and the two moved reference docs `weave_problem_for_fable.md` /
  `weave_solution_from_fable.md` (moved from d:\downloads into `docs/Tier3_Design/`).
- Commit only with operator approval (CLAUDE.md). The commit gate also needs: note-for-note A/B/C
  reproduction, targeted tests green, lawcheck --new-only clean, M008 measured directly.

## 6 - Way-of-working reminders that bit this session

- The operator judges by EAR and by A/B ranking against the reference. Reproduction fidelity is the
  bar, not a fresh composition.
- A surprising gate/measurement result is a full stop -- understand it, don't tune. (The
  check_piece permissiveness -- all transposition levels "clean", the LOOP passing E010 -- is the
  known "checker is a floor"; the perceptual bar is the reference match + the ear.)
- `realise_statement_voices` / `diatonic_pos_to_midi` realise NATURAL minor; ficta (raised leading
  tones, tonal-answer repairs) is a post-hoc +/-1 on the named note, carried in the frame's ficta /
  the tone's alt -- exactly as the prototype and the corpus `*_alteration` pattern do.
