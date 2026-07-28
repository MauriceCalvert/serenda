## 2026-07-28 (20:12) — Design collision: canonical population design ruled on master while this branch implemented its own

Recorded so the next session does not integrate a corpus that contradicts a standing
operator ruling.

Two sessions worked canonical-corpus phases 1-6 in parallel on 2026-07-28 and neither
saw the other. `master` @98a7e6f merged `canonical_population_design.md` -- design only,
nothing built, but its D1-D11 are operator-RULED ("approve recommendations"). This
branch (`s/canonical-corpus`) merged nothing and instead BUILT: 61 files, 189 tests,
canonical.db over 1,884 sources, certify GREEN -- against its own
`canonical_corpus_population.md`, written before @98a7e6f existed.

The implementation is spec-conformant. It is NOT design-conformant, and three of the
divergences change stored data:

- D10 (the big one): the ruled design REFUSES to write Duration for any encoding whose
  doubtful share exceeds 2% -- measured ~35-50% of encodings -- because "fabricated IOI
  durations for sustained textures" are not acceptable. This branch writes IOI durations
  everywhere and flags the truncated ones durationDoubt=1 (9.72% of notes). That is
  precisely the "per-stream re-scope [that] was considered and not taken".
- D6: gate_constant = -1 sentinel for the irregular population (>=19.3% of files);
  this branch stores the magnitude denominator instead.
- D5: `path_order` is a selection reason; this branch writes `quantise_quality` at the
  deterministic terminus and its certify roster would reject `path_order`.
- D1: foreign composers identified under Wq/F/H/BWV Anh (expected unidentified ~9
  files); this branch leaves 108 unidentified.
- D2: variant-ambiguous works get a family-level tWork; this branch attaches to the
  first catalogue row.
- D11: certify must gate that every encoding was written under tMovement.derivation's
  pass; not implemented here.
- M17: the merged sweep REFUTES the F1 "gate fills to the end" premise on the sources
  (p05 = 0.018, only 51.3% at 1.0 -- the old figure came from the already-filtered clean
  corpus). This branch implements F1 and its docstring cites the refuted figure.

Where both sessions measured the same thing they AGREE: 271 catalogue movement rows,
752 same-tick tempo conflicts, zero SMPTE files, the terse/verbose naming families,
hyphen-tight ranges, paren-strip-first. They differ on the unloadable count (8 strict
failures here vs 3 outright + 5 clip-only there -- same files, different split) and on
movement labels: the merged sweep found them on FOUR meta channels (marker, cue_marker,
lyrics, text), where this branch reads `marker` only and therefore under-segments.

Nothing was integrated and nothing was committed. The branch is staged and intact; the
built corpus is staged at C:\Users\Momo\AppData\Local\Temp\canon_final\canonical.db
because DB Browser for SQLite held the live path open (the live file is the PRE-review
build and is stale).
