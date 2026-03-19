 Plan: Derive zone note counts from subject_length_bars

 Context

 Zone durations are currently hardcoded:
 - kopfmotiv_length: "1/2" in genre YAML (half a bar, always)
 - kadenz = 1 bar (hardcoded in sg_zones.py)
 - fortspinnung = whatever remains

 This caps the kopfmotiv at 2-3 notes regardless of subject length. A kopfmotiv
 should have at least 3 notes and could have 4 or 5 for longer subjects. Zone
 proportions should emerge from the music, not from prescription.

 Design

 Principle

 Zone note counts are derived from subject_length_bars. Zone durations are
 not prescribed — they emerge from the rhythm patterns that the enumerator
 produces for each zone's note count.

 Zone note count formula

 km_min  = 3                          (always — a km needs at least 3 notes)
 km_max  = length_bars + 2           (for 2-bar: [3,4]; for 3-bar: [3,4,5])
 kad_min = 2
 fort_min = 2

 No new genre YAML fields. kopfmotiv_length is deleted from genre YAML,
 ResolvedBrief, and brief_resolver.

 Enumeration flow (replaces current Phase 1)

 Step 1: Enumerate km rhythm patterns across all valid note counts and
 durations.

 For each note count n in [km_min, km_max], iterate over all possible km
 total durations (sums of n notes from VALID_DURATIONS). For each km_dur,
 call the existing _partition_zone(zone_duration=km_dur, n_notes=n) to get
 multisets, then apply _order_kopfmotiv() for orderings. Deduplicate.

 The constraint is: km_dur <= total_dur - fort_min_dur - kad_min_dur, where
 min_dur for a zone = zone_min_notes * smallest_valid_duration (1/32).

 This produces km patterns with variable total durations (e.g. a 3-note km
 might sum to 3/8 or 1/2 or 3/4, depending on the durations chosen).

 Step 2: For each km candidate, derive fort + kadenz from the remainder.

 After kopfmotiv search (Phase 2) selects the top-K km candidates:
 - km_dur = sum(km.durations) — known from the pattern
 - remainder = total_dur - km_dur
 - Enumerate valid (fort_dur, kad_dur) splits of the remainder
 - Call existing enumerate_rhythm_patterns() for fort and kad per split
 - Proceed with CP-SAT solver as today

 Step 3: stretto_offset is per-candidate.

 stretto_offset = sum(km.durations). Each km candidate carries its own
 stretto offset. The brief no longer stores a global stretto_offset.
 Downstream consumers derive stretto_offset from the subject's zone
 boundaries: sum(pair.subject_durations[:pair.zones.kopfmotiv_end]).

 Key invariants preserved

 - Zone ordering: km -> fort -> kad (unchanged)
 - Zone character: km = motivic identity, fort = liquidation, kad = broadening
 (unchanged)
 - Beat-boundary alignment: fort and kad rhythm patterns are enumerated per
 zone with their own zone_onset, so beat classification is correct
 - Existing partition infrastructure (_partition_zone, _order_kopfmotiv,
 enumerate_rhythm_patterns) fully reused

 What changes in each spec/design document

 The following documents reference kopfmotiv_length or the zone duration
 derivation and need updating:

 1. subject_architecture.md: Remove kopfmotiv_length from genre file
 format (sections on genre fields, example YAML). Replace with description
 of derived zone note counts. Update the derivation chain diagram
 (kopfmotiv_length -> stretto_offset becomes km.durations -> stretto_offset). Update section 14.7 (stretto offset = km
 duration,
 per-candidate).
 2. subject_generator.md (Tier3 spec): Update Phase 1 description (rhythm
 enumeration now produces km patterns across variable durations). Update
 enumerate_rhythm_patterns spec (new enumerate_km_rhythm_patterns
 function). Update Phase 3 (fort/kad enumeration moves inside km loop).
 Remove zone_durations() spec. Update compute_zone_boundaries() to
 take note counts.
 3. domain.md (Tier3 spec): Remove kopfmotiv_length and
 stretto_offset from ResolvedBrief. Add stretto_offset to
 KopfmotivCandidate.
 4. brief_resolver.md (Tier3 spec): Remove kopfmotiv_length parsing step
 and stretto_offset assignment.
 5. Genre YAML files (invention.genre.yaml, fugue_2.genre.yaml): Delete
 kopfmotiv_length line.

 Implementation (code changes)

 1. Genre YAML — delete kopfmotiv_length

 - data/genres/invention.genre.yaml: delete kopfmotiv_length: "1/2"
 - data/genres/fugue_2.genre.yaml: delete kopfmotiv_length: "1/2"

 2. src/domain.py — remove from ResolvedBrief

 - Delete kopfmotiv_length: Fraction field
 - Delete stretto_offset: Fraction field

 3. src/brief_resolver.py — stop reading/storing it

 - Delete kopfmotiv_length parsing
 - Delete stretto_offset assignment (stretto_offset = Fraction(merged["kopfmotiv_length"]))
 - Remove both from ResolvedBrief constructor call

 4. src/subject_generator/sg_constants.py — add zone note-count constants

 KM_MIN_NOTES: int = 3
 KM_MAX_NOTES_OFFSET: int = 2   # km_max = length_bars + KM_MAX_NOTES_OFFSET
 KAD_MIN_NOTES: int = 2
 FORT_MIN_NOTES: int = 2

 5. src/subject_generator/sg_objective.py — KopfmotivCandidate

 - Add stretto_offset: Fraction field to KopfmotivCandidate
 - In score_kopfmotiv(): compute stretto_offset = sum(durations), pass to
 scoring functions, store on candidate

 6. src/subject_generator/sg_rhythm_enum.py — new public function

 Add enumerate_km_rhythm_patterns(total_dur, metre, notes_per_bar, bl, length_bars):
 - Computes km note count range: [KM_MIN_NOTES, length_bars + KM_MAX_NOTES_OFFSET]
 - For each note count, iterates over possible km_dur values
 - Calls _partition_zone() + _order_kopfmotiv() for each
 - Returns list of patterns (variable total durations)

 7. src/subject_generator/sg_zones.py — restructure

 - Delete zone_durations() (uses brief.kopfmotiv_length)
 - Rewrite compute_zone_boundaries() to take note counts instead of
 brief.kopfmotiv_length
 - Keep chord_at_onset() unchanged

 8. src/subject_generator/sg_kopfmotiv.py — use pattern-derived offset

 - Replace brief.stretto_offset with sum(pattern) (pattern already in scope)

 9. src/subject_generator/sg_generate.py — pipeline restructure

 Phase 1: Replace zone_durations() + per-zone enumeration with call to
 enumerate_km_rhythm_patterns(). Fort and kadenz enumeration moves into
 Phase 3 (per km candidate, because their durations depend on km_dur).

 Phase 3: For each km candidate, compute remainder, enumerate fort/kad
 splits and patterns, run solver. Compute SubjectZones per subject from note
 counts.

 Phase 4+: zones is per-subject, not computed once. Replace
 brief.stretto_offset with km.stretto_offset.

 Update _generate_cs_zone_by_zone(): add stretto_offset and km_dur
 params, remove internal zone_durations() call.

 10. Downstream consumers — derive stretto_offset from zones

 - src/subject_scorer.py: add helper that computes stretto_offset from
 sum(pair.subject_durations[:pair.zones.kopfmotiv_end]). Replace all
 brief.stretto_offset uses.
 - tools/subject_stats.py: same derivation
 - tools/subject_writer.py: same derivation

 11. Tests

 - Remove kopfmotiv_length and stretto_offset from ResolvedBrief fixtures

 Verification

 Run: python tools/subject_writer.py --genre invention
 - km candidates have varying note counts (3 and 4)
 - km candidates have varying total durations
 - fort and kad zones fill the remainder correctly
 - stretto checks still work (subjects produce clean strettos)