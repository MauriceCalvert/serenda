## 2026-07-18 (13:24) — Root-cause fix: entries harmonised in own key; delete counter-voice refit hack

Operator flagged fughetta_C_42: dissonance bar 14, wrong-note bar 25, crossing/hiccup bars 16 & 24.

ROOT 1 (bar 14 false relation) -- FIXED AT SOURCE.
The harmonic grid keyed every entry bar by key_at_bar, while the subject and its
counter-voice were spelled in the entry's own local_key. Key arrivals are placed by
proportion+jitter (key_planner.allocate_key_bars), span-agnostic, so an arrival can
land INSIDE a multi-bar entry; the spilled bar then got the NEW key's harmony under a
subject still spelled in the OLD key -> a false relation at the seam. entry_renderer.
_refit_counter_voice was an illegal post-hoc fixer ("snap the wrong note to the nearest
right note", violating "any function that fixes things is illegal; fix at source") that
patched only the counter-voice, leaving the subject's clash (the F-natural the operator
heard against the counter-voice's re-fitted F-sharp).

Fix: harmonic_planner._bar_protos keys an entry's WHOLE span in spec.local_key, so the
modulation defers to the following section boundary (the episode) where baroque
modulates. Deleted _refit_counter_voice + _SNAP_DELTAS + their imports. Documented the
new invariant in docs/Tier4_Specs/harmonic_grid.md.

Verified: fughetta_C_42 whole-piece diff vs baseline = ONE note (bar 14 beat 3
counter-voice F#4 -> F-natural 4); false relation gone; modulation now lands at bar 15.
Systemic, not local: the same fix removed unwarranted_chromatic + cross_relation seam
faults at bar 27 in v1_freude_c (2->1 err) and v1_2_klage_am (4->3 err); ZERO new
faults in any piece. 37 targeted tests pass (harmonic_planner, entry_renderer,
seam_contract, composition_model).

ROOT 2 (bar 25/26 vertical A/G clash): operator clarified this is a VERTICAL
stretto-overlap dissonance (soprano subject entry A over the leader subject's degree-7),
NOT the melodic leading tone -- prior leading-tone framing was a misread. Re-diagnosing.

ROOT 3 (bars 16 & 24 crossing/hiccup): register-inversion theory FALSIFIED (voice 0
sits above voice 1 on average; the two hands get distinct RH/LH bands). Real cause is
the tight ~4-semitone two-hand interweave producing local figure crossings between
knots. Operator ACCEPTS as idiomatic; no change.
