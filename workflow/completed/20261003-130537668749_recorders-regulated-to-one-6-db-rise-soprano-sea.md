## 2026-10-03 (13:05) — Recorders regulated to one 6 dB rise; soprano seat and shelf deleted

Operator ruling 2026-10-03 (via the summary session) on the balance measurement: apply fix (1) -- regulate each VCSL recorder patch by register, about 6 dB natural rise bottom to top, patch offsets folded in -- and delete the soprano's -6 dB seat and high shelf (recorder_quartet, quadro). Fix (2), the humaniser's absolute-pitch contour, NOT applied: it stays.

New regulation target `rise` (publisher.sfz_regulate.Rise; record field `rise: {rise_db, anchor_lufs}`, present exactly with the target; tools/regulate_sfz.py --target rise --rise-db --anchor-lufs). Five records data/tuning/regulation/vcsl_recorder_{soprano,alto,tenor,bass,great_bass}.yaml: 6.0 dB rise through -14.5 LUFS at each rank's middle key (the mean of the four library ranks' medians); trims -9.4 to +12.4 dB; regulated copies "(regulated).sfz" beside the library; the five fx_sources repointed; recorder_duo, recorder_trio, wind_trio, florence, quadro, recorder_alto_bassoon, recorder_quartet re-certified (CERTIFIED). The plain bass is regulated with the family (trio and duo hear it too).

Re-measured (tools/measure_consort_balance.py, record data/tuning/balance/recorder_quartet.yaml; the before kept as recorder_quartet_unregulated.yaml). C_6 parts, dB vs patch mean, before -> after: soprano +2.2 -> +1.6, alto +0.7 -> -2.0, tenor -9.8 -> -4.8, great bass -13.8 -> -6.3. Spread 16 -> 8 dB; ~6 dB of what is left is the velocity term he kept.

Re-rendered from their own human.mid (notes unchanged): d:\downloads\serenda\FOUR_fugue4_C_6_recorder_quartet and FOUR_fugue4_Dm_3_quadro; FOUR_README.txt updated. Balance is outside Bob: delivered for the operator's ear.
