## 2026-09-21 (20:35) — Both close-and-journey D018 debts die on measurement, not on a change

#0385 and #0386 both closed `superseded`. Neither number became a draw; both premises were
refuted by measurement, and in each case the measurement also repaired something real.

#0385 -- the prelude journey's 16-32 "total length window". Two findings.

(a) The blocker written into the code ("the mine has size stats but not a per-piece bar-count
population yet") is FALSE. The `motion_preludes` slice -- the `prelude` genre's own
schedule_type -- resolves BY CATALOGUE against the rebuilt corpus to its 20 movements, whose
bar counts are 15 16 18 18 18 19 19 19 20 20 26 27 28 28 29 33 34 35 35 39: median_low 20,
mean 24.8, p10 18, p90 35, with MAX(tKeyArea.bar_hi) and MAX(vNoteStrict.bar) agreeing 20/20.
There is NO SPINE -- commonest is 18 and 19 at 3/20 each, 21-25 bars is a hole at 0/20, and the
population is two clusters of ten, 15-20 and 26-39. (The staged provenance.json is from a
2026-08-03 generation, so its stored ids no longer address the same music; the catalogue
numbers do. That is also why the slice cannot simply be re-mined -- see the outstanding note.)

(b) And it does not matter, which kills the fix. `plan_journey` runs INSIDE
`device_schedule_spine.spine_phase_keys`, which is ALREADY holding `total_bars`:
`schedule_key_journey` takes `body_bars` off the device walk and adds the appended close, so
the piece length exists before the journey does. Every phase start is then mapped
round((b-1) * piece_total_bars / journey.total_bars) + 1 -- only the RATIOS survive. The
journey's total is the DENOMINATOR the mined station proportions are rounded to, D018's fourth
carve-out (a mechanism parameter), and drawing 39 instead of 32 changes which bar a boundary
rounds to, not how long a prelude is. Making it a length is S4 wiring item 3, unbuilt and
already carried in the spine doc's own status line. Population + negative result recorded at
harmonic_journey_spine.md S6.5 so nobody re-mines it.

#0386 -- CLOSE_LEAD_IN_BARS = 3. Three measurements.

(a) 3 is not authorship: it is the WIDTH of the one measured band, "2-4 bars from the close"
(planner_authority_measurements.md S3, 239 movements / 13,965 two-voice bars, paired within
movement -- lower voice x0.76 p=6e-06, upper x1.06 p=0.010), with 5-8 bars out non-significant
in all three classes (0.96 / 1.01 / 1.14).

(b) There is no population to draw from. S3's own caveat: the per-movement variation of the
multipliers is UNMEASURED. D018 requires a draw where the corpus GIVES a per-movement spread.

(c) The harmonic quantity that does have one is a different quantity.
tools/probe_close_lead_in.py (salvaged at a109e410 from a killed session) against the rebuilt
corpus: the at-home run immediately before the close is median 1 bar -- departing n=77 p10 0 /
median 1 / p90 2 / max 8; never-left n=128 p10 0 / median 1 / p90 3 / max 6 -- with room for a
3-bar at-home lead-in in 7/77 and 16/128, i.e. 23 of 205. Read naively that refutes 3; read
correctly it says the lead-in is a TEXTURE band and the at-home room is the harmony it must fit
inside. Drawing the texture window from the harmonic population would collapse a measured
3-bar effect to ~1 bar off a measurement of something else.

The repair that came with it: `ClosePlan.lead_in_bars` was always CLOSE_LEAD_IN_BARS, asserted
to equal it, and read by NOTHING -- production or test. A constant wearing the costume of a
drawn axis, which is most of why the lead-in read as undrawn D018 debt. Removed. Its
declaration also claimed readers in `close_harmony` and `formal_planner` that never existed;
corrected. The constant now has exactly one live meaning, the register gather window
(register_events A6, register_frame_draw's GatherSpec.bars_from_end) -- the same three bars S3
measured. D018's audit list in laws.md is now EMPTY (CONTINUO_SHARE went with the refused
rhythm plan on 2026-09-15).

No note moves in either commit. `ClosePlan` has no production constructor and
CLOSE_LEAD_IN_BARS keeps the value 3; #0385 is comments and docstrings only. Confirming
compose: prelude C seeds 1000-1003, 4/4 error-clean (0/13/0/1 warnings). No Bob read was owed
-- there is no new music for him to hear.

OUTSTANDING, reported not filed: data/mined/motion_preludes/ is staged against the 2026-08-03
corpus generation while the corpus is 2026-09-21, so `mine_prelude_journey.py --slice
motion_preludes` refuses on the stamp check and the slice cannot be re-mined without re-staging
the whole analysis run (which would move the prelude's figure pool). That is the operator's
owed CORPUS FREEZE ruling, not this session's work.
