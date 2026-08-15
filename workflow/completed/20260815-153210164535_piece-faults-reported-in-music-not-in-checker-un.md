## 2026-08-15 (15:32) — Piece faults reported in music, not in checker units

Operator: "this is not very readable for a musician", on
  piece fault chord_not_stated at 12 voices=(): the V slot in C plans pitch
  classes [2, 7, 11] but [11] never sound in [12, 13)

ROOT CAUSE. Three units leaked into every fault report, and there were two
renderings of a fault that shared none of them: the console built its own string
from the raw fields (piece_checker.py), while the .trace went through
format_fault with bar/beat resolved in driver_reprise. Neither spelled a pitch.

FIX. New src/checker/piece_checker_render.py is the one place a fault's units
become music -- at() (bar 13 / bar 23 beat 4.75), window() (bar 24 beats 1-2, the
beats a half-open span REACHES), pcs() (D G B), midi() (B5/B3), voices()
(soprano and bass; "both voices" for the two whole-texture harmony rules that
reported voices=()). Bar/beat is new theory.metre.bar_and_beat; spelling is
annotation.vocab -- neither re-implemented. Every rule module's detail string and
the console line now read from it, and _faults_to_trace takes its bar/beat and
its voice naming from the same two functions, so console and trace cannot drift.

metre reaches check_chord_stated, _check_cross_relations and
_check_span_boundaries for the REPORT only; it reaches no decision.

  before: the I slot in C plans pitch classes [0, 4, 7] but [7] never sound in [0, 1)
  after:  the I of C major plans C E G, but G never sounds in bar 1
  before: parallel octave/unisons 367/16->23: 83/59 -> 65/41
  after:  parallel octaves/unisons: B5/B3 -> F4/F2

EVIDENCE. prelude/C/1000 --bars 30 --tempo 90 composed against the tree and
against a git-archive of master: .note, .mid, .mxl and .ly BYTE-IDENTICAL. No
note moved, so no Bob/Chaz ear-gate applies -- detection is untouched and only
the report changed. 114 tests green (checker, harmony, mixture, seam, cadence,
driver). Five reds in the wider set (canon_invariant x2, figuration_trading,
periodic x2) reproduce identically on the master archive: pre-existing.
lawcheck: 3 L028 hits, all three present at baseline; nothing new.

OUTSTANDING -> filed, not carried: #0301 (the .trace stamp still rounds beat 4.75
to "23.5" -- fixing it changes every FAULTS line and what chaz.md reads, so it is
its own session), #0302 (pitch-class spelling implemented twice, A007).
