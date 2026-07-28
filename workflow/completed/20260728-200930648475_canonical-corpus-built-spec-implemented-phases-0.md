## 2026-07-28 (20:09) — Canonical corpus BUILT -- spec implemented, phases 0-2 and 4-7, certify green

Implements `docs/Tier3_Design/canonical_corpus_spec.md`: the Bach corpus is rebuilt
from scratch on a new schema, with a new loader, new metadata and a mandatory certify
gate. `gestures/corpus/canonical.db` now exists and certifies GREEN.

## What was built

**Population design first** (`docs/Tier3_Design/canonical_corpus_population.md`), the
document the spec deferred: work identification, movement segmentation, quantisation,
the quality vector and the selection table -- every rule grounded in a measurement
taken over all 1,892 source files, the full catalogue, and the retired requantisation
pipeline recovered from `d8fe888^`. Four parallel investigators produced the ground
truth; the design cites it rather than inventing recipes.

**Phase 0 loader** (`gestures/tools/canonical/midi_load/`) -- pure import honouring
every S8 clause: every chunk becomes a tTrack row (including the 26,861 soundless ones
the old pipeline dropped in two layers without recording it), note identity is
(chunk, channel, pitch), velocity-0 note_on closes rather than re-onsets, orphan
note-offs become tEvent rows, hanging notes close at their own chunk's end in a DEFINED
order, the tempo map and every metre/key change survive keyed (track, seq), and SMPTE,
malformed headers or a chunk beyond the declared count are rejected loudly by path. No
defaulting, no averaging, no `tempo = 99`.

**Phases 1-2** -- tWork from `bach_catalogue.md` (1,342 works; 26 colliding keys resolve
first-in-catalogue-order and are reported); filename parsing for both source families
with the measured traps defeated (paren cross-references, collection ranges, own-BWV
final segments, the two meanings of a trailing letter, sub-lettered mirror fugues).
1,791 of 1,892 files key to a work -- exactly the predicted count. Movement ordinals are
IDENTITY: gaps are legal and nothing is renumbered.

**Phase 4** -- the recovered IOI duration method re-anchored on integer ticks, including
the F1/F2 final-note rule that closes the spec's S15 open item. `release_tick` is a gate
time and is used only to detect rests. bar/beat are segment-aware from the source's own
metre; a source with no time signature, or whose changes fall mid-bar, writes NULL
rather than an invented 4/4.

**Phases 5-6** -- the quality vector, and a declarative selection table
(`selection_rules.yaml`) executed by a generic engine. S14 is mechanical: the loader
REFUSES a rule keying on a raw count or an unknown column, so a written-out repeat
cannot read as richer and a typo cannot vanish silently.

**Phase 7 certify** -- all ten invariants, with an independent per-file recount
(deliberately not importing the loader, so a loader bug surfaces as a mismatch rather
than being reproduced by a shared helper).

## Result

1,884 sources / 34,098 tracks / 3.87M notes / 247,189 events / 1,342 works / ~1,200
movements / ~1,600 encodings. **Certify GREEN**, including invariant 1 -- the
per-message-type no-silent-loss gate the old loader fails on every count. 189 tests
pass; lawcheck and validate clean; a full second build is byte-identical to the first
across every table.

Every structural number matches the independent survey exactly: 26,861 soundless chunks
(25,794 meta_only + 1,067 no_notes), 17,922 overlap truncations, 14 hanging notes, 310
file-given zero-length notes, 2,855 channel-9 notes, 18,239 orphan note-offs, 21,066
markers, 126,568 control changes, 6 sequence-number events.

Musical spot checks: BWV772's first eight pitches are C D E F D E C G -- the Invention 1
subject; BWV846/1 opens on the C-E-G-C-E broken chord; BWV847/1 is 96.6% sixteenths; the
corpus-wide duration histogram is the clean notated ladder with no junk values.

## The adversarial review changed real things

Six review dimensions with independent refutation: 46 findings, **26 confirmed**. The
ones that mattered:

- **`Partita N -> N+1` was merging two distinct BWV990 movements.** Verified by note
  content: `bwv0990_01` IS "Partita 1 Sarabande", so the shift paired it with
  `bwv0990_02`, a different piece. Every word-ordinal shift is now measured against the
  same work's other filename family, and the Goldberg +1 was confirmed correct that way.
- **A negative modal gate shortfall** (27 sources, incl. Invention No. 6 at -60 ticks)
  was being subtracted, shortening durations across those sources.
- **3.35% of interior notes are held notes truncated to the IOI** -- inherent until
  voice separation lands, but now marked `durationDoubt = 1` instead of passing as
  measured fact.
- **`gate_constant` was ranked ascending on a DENOMINATOR**, i.e. backwards. Removed
  from the ranking, with the reason written where the next reader will find it.
- **7 encodings carried a false `only_encoding` reason.** Caught by the byte-identical
  rebuild comparison, which showed exactly those rows differing.
- **Invariant 10 could fail a CORRECT corpus** on one source of 1,884 (hanging-note
  closure order was a dict artefact). Found by running the gate over every source rather
  than certify's 38-source sample.

One finding argued for letting an operator pin name a junk encoding; that would weaken
spec S10.3, so the spec won -- the pin is refused at the pin site with a message naming
the conflict, and the tension is recorded for the operator (population design S8a).

## Deliberately not done, and reported rather than guessed

- **Phase 3 voice separation** is the spec's named open problem. `tVoice` is empty and
  `tNote.voice` is NULL -- the honest state S4 demands, not a number forced to look
  authoritative the way the old S/A/T/B column was.
- **229 combined sources are unsegmented**, not split on a guess. All have split
  siblings, so no movement is missing. The old splitter's failure was inventing
  boundaries; this one reports.
- **108 sources are unidentified** (BWV-Anh, Wq/H, unnumbered, four BWVs the catalogue
  lists only as movement rows). Legal and reported per S10.2.
- **8 sources are excluded and declared** with their exact mido failure. `clip=True`
  would recover five by clamping data bytes -- a silent fix, forbidden by S0. They were
  absent from `bach.db` too, so nothing regressed.

## Spec errata fixed in the same commit

`quantise.py` renamed `canonical_quantise.py` (M006 collision); the "217,713 onsets
moved" gloss corrected (that is a dotted-note duration-damage count; the requantisation
moved 713,691 onsets); `gate_constant`'s domain widened to the measured denominator; the
catalogue's movement-row count corrected to 271; S15's final-note item closed.

Consumers are NOT yet repointed: the `analysis/` harness still speaks the legacy schema
and the poisoned `vPiece` name, so the spec S13 rewrite is the next consumer-facing step
(workflow/todo.md). `bach.db` remains retired read-only and the mined artefacts stay
frozen until they are regenerated from this corpus.
