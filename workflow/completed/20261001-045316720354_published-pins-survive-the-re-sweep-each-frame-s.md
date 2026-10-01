## 2026-10-01 (04:53) — Published pins survive the re-sweep: each frame's pin-only store (010 and D/37 compose again)

The subject-quality re-sweep (master 2b537f26d) renamed and replaced every library row. Two pieces that PIN their
subject by stem stopped composing ("pinned subject_stem ... is not in committed frame"):
- published 010_Sinfonia_D_Minor_Wind_trio (prize_Am_1283_160, frame 4-4_1bar_bar_3v);
- the operator's approved duetto D/37 (prize_C_42_09, 4-4_1bar_bar_2v).
The N-voice parts session found it composing Q1 set B and reported it. My gate had composed the SQ set, never set B.

Root: a stem is a name for a position in a re-sweepable order, and nothing kept the row a piece pins. Fixed at root:
- Each frame keeps a PIN-ONLY store `pinned_subjects.yaml` beside its manifest (src/subject_source_dcp_pinned.py):
  - the rows a published or approved piece pins, VERBATIM from the manifest they were swept into, with `pinned_by`
    and `from_rev`;
  - a pin resolves there when the manifest lacks the stem, and no seed draw sees them (every blind draw stays
    byte-identical);
  - a stem in both the manifest and the store is refused as ambiguous, and so is a store stating another frame.
- Promote keeps the store (its demo mirror deleted every other .yaml) and refuses a manifest that reuses a kept
  stem.
- tools/dcp_promote_subjects.py refuses, before writing, a re-sweep that would drop a row a bundle in the shared
  publish/ pins.
- Stores written for the two rows, from 5234e80e6.

Verified:
- 010 and D/37 compose, each byte-identical to the pre-re-sweep tree (master d34016e7a, git-archive baseline,
  module path probed); 010 also matches its published .note.
- D/37 differs from its 2026-09-30 delivered .note on the BEFORE tree too, so a commit between that delivery and
  d34016e7a moved it, not this one. Reported to the duetto/N-voice lanes.
- Tests: new must-rejects (tests/subject_source_dcp_pinned_test.py; tests/subject_dcp_promote_test.py: store kept,
  reused stem refused, a dropped published pin named); 99 targeted pass. The 37 test files naming library stems
  pass on master (479).
- M008 counted directly: select 70, promote 70, pinned 16.

Not fixed, by design: the seed-drawn published 004 (prize_C_17_74) and 005 (subject_C_3_02) pin nothing, so they
now draw from the new library and MOVE. Q1 set B reports it ("a check, not a freeze"); republishing is the
operator's call.
