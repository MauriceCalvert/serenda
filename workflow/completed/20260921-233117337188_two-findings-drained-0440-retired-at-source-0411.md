## 2026-09-21 (23:31) — Two findings drained: #0440 retired at source, #0411's title root located off the weave

#0440 CLOSED implemented; #0411 stays OPEN with a fourth pass that relocates its root.

## #0440 -- route (a), removed at source

The operator's DELETE ALL FOUR ruling built. `contour`, `notes_per_bar`,
`sequenceability_weight` and the whole `interval_vocabulary:` block leave the eight affect
files, the parser, the ResolvedBrief, `RECORDED_KEYS` and 20 files besides.

The route was established by grepping every reader, not by intent. Two sweeps: the filed
attribute grep re-run unchanged, plus a wider BARE-NAME grep adding the five
interval-vocabulary sub-keys, which the filed repro could not see because a dict-key or
keyword read carries no dot. Neither found a planner, realizer or checker read. Its two new
hits were false friends and both stay: `analyse_subject_geometry.py` computes its own
corpus statistics under those names, and `data/lawcheck/r1_units.yaml` carries
`notes_per_bar` as a live unit-registry pattern.

"No note changes" is now a MEASUREMENT, not an argument: sinfonia C/1002 composed on this
branch is **byte-identical** to the same seed composed from the main checkout at `6fbbd952`.

Beyond the filed table, named not done silently: `sg_constants.{KAD,FORT}_MIN_NOTES` go with
the derivation that was their only reader; `load_affect_data` leaves the affect-key reader
scan because it now reads no key itself (the scan's own `assert keys` caught that); and the
three name-and-leave comments stop naming deleted fields while their claims stay
unadjudicated as ruled.

Two modules that were over the M008 cap on master are now UNDER it as a side effect:
`domain_brief.py` 82 -> 77 and `rhythm_enumerate.py` 82 -> 79.

## #0411 -- the title claim was never tested, and it fails

Three earlier passes each moved a named fault; none pointed a corpus-calibrated measure at
the title. `checker/piece_checker_pitch_field` already is one: >= 10 distinct pitch classes
for a movement of >= 32 bars, a threshold that rejects 3.0% of real Bach.

- Bach's 15 Sinfonias: **11-12 distinct pcs whole-movement** (median 12, 13 of 15 sound all
  twelve); **9-12 in bars 1-16 alone**. None below the floor.
- Ours, four pieces composed and read: **8, 9, 9, 10** whole-piece; 7-9 in bars 1-16. Our
  WHOLE piece sits at or below Bach's SIXTEEN-BAR minimum, and C/1002 trips the warning.

Root, one line: `weave_place._scale` mints on `MINOR_SCALE_ST`, the NATURAL minor --
against a comment six lines from that constant warning that reusing it "would silently drop
every minor leading tone (finding 0162 trap)". A natural minor on a diatonic degree of C
major is a ROTATION of C major, so a minor station adds zero pitch classes; only the dominant
or the subdominant adds one. A diatonic key plan is therefore capped at 9 pcs in a major
home. Measured: C/1002's five-bar Dm station contributes nothing, and D minor's C-sharp never
sounds; Am/1000's own G-sharp sounds twice, in bar 30, from the appended close.

The channel exists, is PLANNED and is unread: `HarmonicSlot.raised_natural_pcs` ("the only
alteration channel") is populated on every slot by the harmonic planner and read by seven
modules -- none of them under `src/weave/`.

**Relationship to #0435's duetto sentence, measured rather than assumed.** A duetto is NOT
woven (`is_woven` needs 3 voices and a CS2 triple), so it cannot share a weave fault. Composed
and read: duetto G/1005 bars 1-16 sound exactly G major's seven pcs, zero accidentals --
Bob's sentence on the number -- and its Bm station sounds no A-sharp either. The pitch-field
half IS the same mechanism and is broader than either finding: `MINOR_SCALE_ST` is the
realisation scale of both realisers and ~25 modules besides, so no minor key area sounds its
own leading tone anywhere in the imitative body surface. The entry-level and literal-repeat
halves of his sentence are the separate stamp-not-develop family (#0496, and this finding's
owed items 3 and 4).

NOTHING BUILT for #0411, deliberately: the change alters every minor key area in every genre
that shares the scale, the narrow version (`MINOR_HARMONIC_ST` unconditionally) is the wrong
shape because it duplicates the per-slot channel, and the granularity the channel should be
read at is an open design question nobody has written down. The finding's owed item 6 is
promoted from a residue to the item that owns its title.
