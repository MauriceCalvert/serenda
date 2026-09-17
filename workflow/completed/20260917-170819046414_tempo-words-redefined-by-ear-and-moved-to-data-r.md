## 2026-09-17 (17:08) — Tempo words redefined by ear and moved to data/rhetoric/tempo_terms.yaml

Operator: Grave "ridiculously slow ... dotted-crotchet=24 is silly"; of three renders of the Em 6/8 klage prelude (dotted quarter 36, 44, 52) he chose 36; "they really should be yaml".

The tempo words, their reference density and the alla-breve floor are now data: data/rhetoric/tempo_terms.yaml, loaded and validated by planner/tempo_terms.py (refuses a missing/unknown key, a non-positive or non-integer speed, a word out of slowest-first order, a floor naming no word). Its keys replace common.constants.VALID_TEMPO_TERMS, which had been kept in sync with the planner's code table by hand; brief_resolver and brief_resolver_affect validate against them.

Values: Grave 36 -> 54 (6/8 dotted 36, 4/4 quarter 33); Largo 48 -> 60, Larghetto 58 -> 67, Adagio 68 -> 75 (equal ratios between Grave and Andante); Andante and faster unchanged. The alla-breve floor (half = 32, ear-set on Andante) now floors a slower word below it in proportion, so 2/2 slow words no longer all play at half = 32.

Consequences beyond the prelude: every Klage (Grave) and Seufzer (Adagio) piece plays faster, e.g. a sarabande (Klage, 3/4) quarter 25 -> 38.

Confirmed: tests (tempo_terms loader with reject fixtures, tempo_term, metre_seed, close coverage), lawcheck; Em seed 34 re-composed note-identical at quarter 54 with no override, flac 80.8 s = the chosen render; delivered.
