# Completed

## 2026-03-21 22:43 UTC — Exordium Implementation: answer_interval + exordium demo writer

Added `answer_interval` parameter (5 or 8) to genre YAML, domain, brief_resolver, answer_generator, and subject_generator. Invention uses octave answer (interval=8, same degrees, same key). Fugue uses 5th answer (interval=5, tonal mutation, dominant key). Renamed `key_journey_*` to `development_journey_*` in YAML; brief_resolver constructs full journey from exposition keys + dev journey + [I]. New `tools/exordium_writer.py` generates subject once with shared parameters, then renders both exordium demos using the same subject/CS but different answers. Bob: same subject, two audibly different answers. Chaz: data flows correctly end-to-end.

## 2026-03-21 23:45 UTC — Subject Generator Corrections: global range propagation + CS stepwise objective

Global pitch-level propagation through solver zones (km → fort → kad) with junction-aware pl[0]. SUBJECT_MAX_SPAN_DIATONIC=9 constrains total subject range to a 10th. span_bonus=0 for invention stops range-seeking. STEPWISE_BONUS=25 in CS solver objective rewards degree-adjacent motion. Subject range reduced from 17 to 15 semitones; CS stepwise fraction increased from ~25% to 62.5%.

