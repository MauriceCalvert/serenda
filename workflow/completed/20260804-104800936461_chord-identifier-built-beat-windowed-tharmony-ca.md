## 2026-08-04 (10:48) — Chord identifier built: beat-windowed tHarmony (campaign 5.7)

Built the section 5.7 beat-windowed chord identifier (branch s/chordid). tHarmony is
rewritten: window = notated beat off the movement MetreMap, duration-weighted pitch-class
profiles, score = weighted precision x unweighted recall, coalesce on ROOT with the quality
decided once per run over its NAMED windows, ambiguous windows absorbed as coverage (never
evidence), under-determined windows withheld (floor 0.55, margin 0). BWV 846/1: 8.37
spans/bar -> 1.00, bars 1-12 the ruled progression at confidence 1.0 (bar 12 amended
Edim7 -> E diminished: a dim7 is symmetric, all four roots tie, so the seventh sat in
withheld windows). Corpus: 688,279 -> 162,461 spans, 74.3 percent covered by mass,
certify GREEN on the interpreted clone with the six new invariant-14 clauses armed.

Two corrections to the 5.7 record, both measured: the simulation's margin-0 row resolved
exact root ties by argmax order (75 percent of withheld windows are exact ties; honest
margin-0 price is median 2.01 spans/bar at 23.5 percent uncovered, not 2.53 at 6.9); its
"withheld" counted nameless windows, not coverage. The adversarial pass found and fixed:
absorbed windows voting on quality, the chord_pcs_at end epsilon serving expired chords at
gap edges (R015 flags 87,555 -> 57,906), the certify fixture registering as BWV 846/1, and
the run-dates reject tamper collapsing onto a single row. M008 splits: interpret_windows,
certify_harmony_spans, interpret_chords_test, certify_harmony_spans_test; function and
inversion moved to interpret_chords. INTERPRET_VERSION 3.0.0.

Gate: lawcheck 0, validate 268 OK, targeted tests 54 passed, certify GREEN. Open by
ruling: the margin value (operator, by ear), compound-metre dotted beat, home-key tie-break
(now with a measured ceiling: 75 percent of withheld coverage is exact root ties).
