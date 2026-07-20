## 2026-07-19 (23:14) — Lever 3: harmonic enrichment via spun_suspension (applied dominants don't fit; suspensions do)

Lever 3 (harmonic enrichment) of the elaboration_rhetoric redesign. 3-agent parallel investigation
(corpus harmony / grid seam / suspension machinery).

Corpus (bach.db): over a plain descending-fifths skeleton Bach's #1 device is APPLIED (secondary)
DOMINANTS -- the dominant is always the top tonicisation target (raise the 4th -> leading tone of V),
plus a flat-7 V7-of-IV; concentrated in the spinning middle + pre-cadence. SUSPENSION CHAINS (4-3/7-6)
are the #2 device but need a SUSTAINING voice -- the two perpetual-motion 2-part preludes (BWV925/928,
our closest analog) enrich by ACCIDENTALS ALONE, no suspensions.

Applied dominants (corpus #1) DON'T FIT the spun texture via the existing machinery: plan_harmonic_grid
already has tonicise_key_seams (_apply_seam_tonicisation re-keys each modulation seam to the new key's
V with a raised leading tone), but it was built for the GAIT renderer (per-bar keying) and the spun
figure keys per-SPAN -- enabling it broke compose ("note sits 5 semitones off", a frame/slot clash).
Tested and reverted. A real spun-texture applied-dominant pass would be a larger, focused grid change.

Suspensions (corpus #2) DO fit: new src/figuration/figuration_spun_suspension.py -- the held support
leans the threaded previous pitch into a DISSONANCE against the new bar's figure on the downbeat, then
resolves DOWN a diatonic step to a chord tone (re-struck, harpsichord-idiomatic; the dissonance checker
credits attacked+resolves-down-by-step). Falls back to plain held support when the held tone would not
be dissonant or cannot resolve to a chord tone (no forced fallback, L021). Registered figure_family
spun_suspension; routed D.modulate -> spun_suspension (the sustaining melody+accompaniment spans).

Confirmed: seed 1007/C --bars 30 -> 30 bars, 468 notes, 0 error/0 warning; the modulate spans lean
into 7-6 suspensions (e.g. bar 16 downbeat A3, a dissonant 7th vs the figure, resolves down to G3),
credited by the checker. Sweep 36 pieces (fortspinnung/wtc_prelude/imitative): 0 NEW faults -- the
only unprepared_dissonance are WARNINGS that PRE-EXIST in the plain held support (wtc_prelude/
spun_gesture has them too, from its dissonant last-resort pick); the 2 errors are the pre-existing
physical_leap (finding 0175, deferred). Tests: tests/spun_suspension_texture_test.py (3 falsifiable:
consonant held tone falls back / a fired lean resolves down by step + no unprepared-dissonance error /
every strong beat supported). lawcheck clean (new module compliant).

Audition delivered to d:\downloads\prelude_fortspinnung_C_1007\. Honest read: lever 3 is a MODEST,
subtle enrichment -- the suspensions colour the thin modulate spans where they fit; the corpus's #1
(applied-dominant chromaticism) is the bigger colour but needs a spun-texture grid pass I did not
attempt (it broke the existing seam machinery). Pre-existing held-support dissonant-fallback warnings
are a separate quality item (candidate finding).

NOT committed/merged (ear-gated). master still ahead (rebase at integration).
