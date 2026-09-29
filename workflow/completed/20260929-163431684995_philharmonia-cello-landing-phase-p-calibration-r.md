## 2026-09-29 (16:34) — Philharmonia cello landing, phase P: calibration record and closed intonation loop

Phase P of the Philharmonia cello landing (PLAN.md; the id map is phase 1's entry
20260929-153045968800). Done in the landing worktree itself, sequentially: the plan's "own worktree"
was for running P beside C/B/A in parallel.

**The calibration is committed data.** `data/tuning/calibration/cello_philharmonia.yaml` (+ readme):
309 samples, 328 regions, every value the patch carries. Rules in `publisher.patch_calibration`
(placement, slot levels, trims), the file in `publisher.patch_calibration_io` (refuses a region off
the placement rule, an incomplete grid, an unplaced sample, any hand-edited derived value),
the take measurement in `publisher.sample_level`. The builder writes the patch FROM the record and,
without `--measure`, refuses unless a fresh measurement agrees; its M008 opt-out is gone (78/80).
Critic amendments: grid complete (placement recomputed on read); archive sha DROPPED, each WAV's
sha256 recorded and verified instead; loudness at full precision.

**Level:** every region levelled to its OWN slot (pp -41.48, mp -37.32, f -31.12, ff -26.86 dB).
The per-sample rule had put 19 regions high: 18 pp-slot regions (short bow 40-42, 49, 51-54;
sustained 39-42, 47, 49, 51-54) -4.16 dB, 51-025-ff in the f slot -4.26 dB. Exactly those 19
volume lines moved (predicted, confirmed).

**Intonation, closed loop:** `tools/probe_patch_intonation.py` (+ `publisher.patch_intonation`,
`patch_intonation_reading`, `recording_pitch.note_cents`) renders every region ALONE through a
probe copy of the patch and reads it against its key's declared pitch; `--write` keeps each
sample's pitch as played (`played`) in the record. Solo, before: median |off| 4.08 c, p90 13.3,
max 57 (37-025-ff), 27 of 328 regions >= 15 c. After one write/rebuild: median 0.22, p90 0.45,
max 0.96 -- IN TUNE.
Two surprises, each re-analysed before going on: (1) 28 of the 40 regions on keys 36-40 have no
fundamental 5% of the spectrum's peak -> read on the LOWEST partial that stands out; the
strongest-partial rule was tried and moved 19 of 299 readings 10-34 c (vibrato sidebands), so it
was refused. (2) Probed through the patch itself, an inner band never sounds alone and a 4%
crossfade neighbour captured the peak reading (one CC step swung a reading 40 c) -> the solo
probe copy (crossfades replaced by a one-value CC window).
Stop condition NOT met: the Fm 1006 prelude (same .human.mid) read UNDECIDED before (A4 415.19,
rms 7.25 vs separation 3.35, D# +21.46 against +5.87 declared) and IN TEMPERAMENT after (A4 415.02,
rms 2.46, 295 notes read) -- per-region tune carried the spread, the blend does not.

**P: and certificates:** P:'s SFZ rebuilt by the committed builder; prepare re-run from
Strings.zip and the default build reads "already current" (end-to-end reproducible). Re-certified
cello_solo, flute_cello, violin_cello, violin_solo, one REAPER at a time: all CERTIFIED, the cello
voice A4 414.88, slopes 0.996-1.001, fit 0.02-0.03 c. sw_last=84 left in cello.rpp (inert, outside
23-26; phase 1's docs verified true). Docs moved: calibration/, regulation/, certificates/ and
tuning readmes, publisher readme, fx_sources readme, reaper.yaml, runbook, measure_temperament,
prepare, sample_pitch, cello_prelude_passage.md.

Delivered for his veto (pitch and level are outside Bob): d:\downloads\serenda\OURS_cello_philharmonia_P\
(Fm 1006 through the corrected patch; 11 Eb3 short-bow notes 2.5-4.2 dB quieter).
Known and left, measured (calibration readme): 19 slots play the same take as their neighbour,
so their equal-power crossfade sums coherently, up to ~1.4 dB over the louder slot mid-handover;
the prelude's CC1 55-82 never reaches the 18 pp/mp handovers. No per-region curve can fix it.
Gate: 181 targeted tests passed, lawcheck clean, validate OK.
