## 2026-09-25 (12:41) — The organ's regulation trims committed as data

Operator: "commit the trims as data too". The trims lived only inside the generated patch on P:, unreviewable.

data/tuning/regulation/renaissance_organ.yaml now holds them with the measurement they came from: the source patch by name and hash, the window, and per sample its BS.1770 loudness and trim (publisher.regulation_record). tools/regulate_sfz.py takes --record: without --measure it measures the samples again, refuses unless source hash, window, sample set and every loudness agree with the record, and writes the patch FROM the record; --measure --write re-regulates deliberately. Reading a record refuses a trim that is not the median minus its loudness, so a hand edit cannot pass. Reject fixtures: a hand-edited trim, a bad hash, a backward window, a duplicate sample, a missing field, and every kind of disagreement.

Storing loudness to 3 decimals before computing trims moved two trims by 0.01 dB; the patch was regenerated from the record and the organ re-certified. New data/tuning/regulation/_readme.md; runbook, publisher/_readme, reaper.yaml, fx_sources and certificates readmes name the record. Gates: 126 targeted tests, lawcheck 0, validate 490.
