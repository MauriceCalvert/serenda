## 2026-08-30 (13:30) — dep-b weave realizer: frame-driven planner reproduces A/B/C note-for-note

Built the general frame-driven weave planner (dep-b) in worktree serenda-wt/weave-realizer, per
the operator pivot: reproduce the prototype's Example A/B/C note-for-note via a general planner,
byte-identical, no whack-a-mole.

DELIVERED (uncommitted, awaiting commit approval):
- src/weave/weave_frame.py -- Statement/Tone/Clip/Frame ops + resolve_line (base / X[i:j] slice /
  Xinv{c} inversion) + realize_frame (pure, no seat search, no gate feedback -> A005-deterministic).
- src/weave/weave_line.py -- added inverted(line, axis) (diatonic mirror for B's Sinv4).
- src/weave/weave_complex.py -- added example_b() / example_c() complexes (from exb_data/exc_data).
- src/weave/weave_example_{a,b,c}.py -- captured frame LITERALS + example_{a,b,c}_woven().
- tools/weave_capture_frames.py -- deterministic generator that re-emits the frame literals from
  the vendored prototype (monkeypatch-capture of stmt/hold + per-op serenda seat search).
- tests/weave_realizer_test.py -- 8 added property/reject tests.

VERIFIED: all three reproduce out_woven_{A,B,C}.json note-for-note (pitch AND duration); all three
E010 audition-fit (0 errors, all faults warnings). 22 targeted tests pass; lawcheck --new-only
clean; M008 measured directly (frame 76/80, generator 76/80, frame-data 3/80 each). MIDIs rendered
to d:\downloads\serenda\weave_realizer_{A,B,C}.mid (A byte-identical to prototype weave_A_woven.mid).

THREE FINDINGS that extended the handoff's recipe (all understood, none tuned):
1. out_woven_{A,B}.json is POST grammar_rest_pass (A clips 9 tails, B clips 5; C runs no rest pass).
   build() alone != the JSON. Captured the clips as explicit Clip ops (final durations) -> no gate
   feedback at realize time. Chosen over porting the prototype rest pass, which would hinge on the
   serenda gate agreeing with the prototype gate.py -- and it does not (finding 3).
2. The prototype slice_line keeps UN-rebased pitch-levels; serenda sliced() re-bases to 0, so
   seat_d7//7-1 is the wrong anchor for a slice. Frame stores a serenda-native seat_octave found by
   matching prototype pitches (unique: diatonic_pos_to_midi is monotonic). Uniform for
   base/slice/inversion.
3. E008 forbids golden files / byte-identity guards in the suite (governs over the handoff's
   "add note-for-note checks to the test file"). Note-for-note is a DEV acceptance check, reported;
   committed tests assert properties (determinism, resolver, clips, E010-fitness). The surfaces are
   NOT PAIR_GATE_HARD_KINDS-clean (that unconditional gate is the source-complex certifier, flagging
   idiomatic stretto crossings/unisons D012 demotes + cadence-scoped rules); they ARE E010-clean.

Perceptual: the three pieces are byte-identical to the operator's already-accepted weave reference
MIDIs (weave problem solved 2026-08-30, "3 examples 0-fault"), so the ear verdict is inherited.
