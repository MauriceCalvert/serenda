## 2026-09-22 (10:47) — #0496 axis 2 built, and its spec was wrong in three places

Built the construction-time zone refusal #0496 section 6 names, and in measuring it found the
root of axis 2 is not what the finding said. All three corrections were forced by measurement.

1. IT IS FORTSPINNUNG **OR** KADENZ, NEVER BOTH. Section 6 reads as requiring two notes in each.
Measured over 120 drafts per frame length, the composer closes on a ONE-NOTE KADENZ in almost
every subject it builds -- (4,1,1), (3,7,1), (3,5,1), (3,15,1). Demanding two in both refused 58
of 119 one-bar drafts and 40 of 66 two-bar drafts: it would have halved the library.
`tools/probe_subject_zones.py`, the instrument that produced the finding's own numbers, states the
real condition -- a row whose "spin and close zones hold fewer than two notes EACH". The condemned
row is the one where NEITHER spun zone is viable, and the probe confirms it: all 10 one-material
prizes of `4-4_1bar_bar_2v` are exactly `kopfmotiv+inverted_kopfmotiv`. Corrected to OR, the gate
refuses 1 of 119 one-bar drafts and 0 of 66 two-bar -- matching the finding's own measurement that
the 2-bar frames are never barren.

2. THE AUTHORITY ALREADY EXISTS AND CONSTRUCTION SEES HALF OF IT.
`episode.episode_planner_zone._zone_viable` is the predicate and it is stronger -- it also
requires enough CS notes overlapping the zone. It needs a realised subject+CS PAIR and
`compose_subject` has none, so the construction gate is the SUBJECT half only. It shares the
planner's constant rather than re-implementing its logic (A007, `MIN_ZONE_SKELETON_NOTES`, named
once in `common.constants_form`), and it CANNOT be the cure: it refuses 1 in 119 while 10 in 33
prize rows are barren.

3. THE REAL ROOT -- THE MANIFEST DOES NOT STORE THE SPIN BOUNDARY, SO THE PLANNER SPINS A GUESS.
`pair_export.to_generated_pair` keeps the composer's truthful zones when the library is BUILT. But
a row stores `kopfmotiv_notes` and nothing else -- verified on `4-4_1bar_bar_2v`'s first row --
and on the way back in `subject_dcp_render` re-guesses
`fort = max(kopf, min(n-1, max(kopf+1, round(n*0.7))))`. So the split the episode planner spins is
a PROPORTION OF THE NOTE COUNT, not the split the subject was composed with, and the two disagree
in opposite directions: the composer builds a long spin and a one-note close; the heuristic puts
the boundary at 0.7n and hands the close 0.3n. That is exactly the inversion the probe reports --
in the committed prizes `kadenz` is viable in 23 of 33 rows and `fortspinnung` in only 7, the
reverse of what the composer produces. The barrenness this finding measures is largely an artefact
of a lossy manifest, not of the subjects.

Fixed at source: `fortspinnung_notes` travels with `kopfmotiv_notes` through `CatalogueEntry` ->
`subject_dcp_format` -> the row, and `subject_zones` takes it when present. Absent, the heuristic
stands exactly as before.

AND THE REFUSAL MUST NOT REACH THE CANON, which the spec did not say.
`subject_source_dcp.generate_subject` calls `compose_subject` LIVE for the canon family, whose own
comment reads "canons are closed, so their subjects must not change". A canon imitates its subject
whole and spins no zone. `zones_must_spin` is therefore a REQUIRED keyword-only argument with no
default -- it forced five call sites to declare which kind of subject they want, which is what
caught the canon route in the first place.

INERT, MEASURED: `invention`, `duetto` and `sinfonia` at C/1000 byte-identical; `canon` C/1000 and
C/1001 byte-identical. 1368 passed / 20 skipped across the zone, gesture, subject, episode, canon,
skeleton, dcp, compose and driver band. Lawcheck exit 0 -- after splitting `_emit_subject` out of
`format_entry`, which my own field had pushed to 31 statements against the M008 function cap of 30.

NOT BOB-GATED: nothing composed changes until the six-frame re-sweep writes the field, and that
sweep is ear-gated and already owed. `todo.md` now records that the sweep owes the FIELD as well
as the gate.

METHOD NOTE, and it is the third time today. The finding's own spec was measured from one symptom.
Running its own probe before building refuted the spec in three places -- and the largest of the
three, the lossy manifest, was invisible from the finding's text and obvious from one row's keys.
Read the instrument the measurement came from, not just the number it produced.
