## 2026-07-30 (12:44) — piece_digest: form-agnostic single-piece structural digest

Built analysis/piece/ -- a general-purpose, form-agnostic structural digest of ONE
piece, the reusable core of the BWV 855 hand analysis. Joins features (openings) and
form_digest (work-set timelines) as the third harness digest.

    python -m analysis.piece.piece_digest --db canonical.db --id 500

WHAT LANDED
- analysis/piece/piece_profile.py   grid / occupancy / compass / currency /
                                    landmarks / hygiene
- analysis/piece/piece_texture.py   crossings / octave-collapse runs / dovetailing
- analysis/piece/piece_recurrence.py the bar-level self-similarity engine
- analysis/piece/piece_digest.py    orchestrator + CLI (schema auto-detected)
- analysis/io/canonical_reader.py   canonical-schema loader returning the harness's
                                    own Piece/Row

RECURRENCE IS THE LOAD-BEARING PART
A bar's signature is (slot, semitones from the bar's first note) per stream. Bar pairs
match under four relations -- literal, transposed, exchanged (invertible counterpoint),
loose (modulo the octave) -- with no form-specific input. Run on BWV 855 it recovers
unprompted: the Episode II/IV byte-literal reuse (b16~b36, b17~b37 digest bars), the
Episode I/III voice exchange at a fifth (b5~b24, b6~b25, b7~b26), the -2 sequence step
inside each episode, the answer/entry transpositions (b4~b31 +3, b23~b33 +5), and both
bare-octave passages (b20 at 24st x16 slots, b39 at 12st x13) -- including the 4-slot
bleed of the first doubling into the following entry. crossings 0, dovetail 276.

DELIBERATE NON-FEATURES
- No harmonic reading. A triad-template reduction was measured against BWV 855's
  chromatic subject and produced garbage; harmony stays an agent/human judgement.
- Bar-anchored matching, so a restatement straddling a barline is invisible. Documented
  as a limit, not left silent.

SUPPORTING CHANGES
- form_windows.bar_length hoisted out of form_digest._bar_len (A007: the single-piece
  digest is the second consumer).
- corpus_reader._pitch_name -> public pitch_name (two digests print pitches;
  duplicating the table would be the A007 violation).

TESTS -- 36 new, every relation with a REJECT fixture
piece_recurrence_test (transposition rejects a changed interval AND a changed rhythm;
exchange rejects a plain transposition; an octave displacement is downgraded to loose,
not transposed; sparse bars and differing stream participation never match),
piece_profile_test (a gapped surface must NOT score 1.0 and its gap is located; a clean
surface produces NO hygiene warnings), piece_texture_test (parallel sixths are not
doubling; a short doubling is not a collapse; lockstep voices dovetail 0),
piece_digest_test (BWV 855 as the oracle, DB-backed).

All 172 analysis/tests pass; lawcheck clean (M008/A001/A009/no-try/no-print).

ONE TEST ASSERTION CORRECTED BY THE TOOL
I asserted occupancy == 1.0 for BWV 855. The digest returned 0.988 with a 6-slot gap at
offset 31.625 -- which is exactly the velocity-1 stuck note after the final chord that
the hand analysis had already flagged. The tool was right and the assertion was wrong.
Split into two checks: the encoded surface breaks ONLY at the artifact, and the music
proper (artifact dropped) is unbroken at occupancy 1.0. The continuity measure and the
hygiene check now corroborate each other on the same defect.

ENVIRONMENT DRIFT FOUND (not fixed -- uncommitted, operator's call)
The corpus DBs have moved from gestures/corpus/ to <repo>/corpus/ (matches the
untracked `corpus/` and the deleted gestures/corpus/barok.sql in git status). Stale if
the move is permanent: worksets.default_corpus(), analysis/tests/conftest.py, and
CLAUDE.md's "Musical Analysis" section, which all still name gestures/corpus. Left
untouched -- the move is not committed. SERENDA_CORPUS overrides, which is how the new
tests were run.

DOCS
analysis_harness.md gains section 14 (the digest + the canonical reader, with both
non-features stated).
