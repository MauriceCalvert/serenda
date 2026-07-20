## 2026-07-20 (11:31) — DCP 8/10/12 + stretto subject search tool

Built an exhaustive search for subjects that work in invertible double
counterpoint at the octave (7), tenth (9) and twelfth (11), ideally with a
viable stretto (overlap >= 50%).

Design: generate at the pipeline's tuned octave discipline (inversion_distances
stays [7]); [7,9,11] is NOT pushed into the brief -- the kopfmotiv inversion
gate would demand strong-beat degrees inversion-safe against the tonic ({1,3}),
empty on any dominant slot, and invertibility is a PAIR-interval property.
Certify post-hoc DIRECTLY: shift the CS up by d + whole octaves until the
voices genuinely exchange, realise the derivative through the pair gate's own
realise_statement_voices, and judge with check_piece's hard kinds
(parallel_perfect, unprepared_dissonance) per journey mode. This sees derived
parallels (thirds -> octaves at the tenth) the mod-7 safe-interval proxy cannot,
and admits treated suspensions the proxy over-rejects. Stretto overlap >= 50% is
already viable_stretto_offsets' definition (offset <= span/2, quality >= 0.6, vs
delayed self AND tonal answer).

New: subject_dcp_certify (exchange_shift + derivative certifier),
subject_dcp_search (collect ALL cascade-clean pairs per unit, statement-walk,
certify, rank stretto-first), subject_dcp_report (sweep manifest), and the
tools/dcp_subject_search.py CLI (writes .mid/.note/.yaml/.stats.txt per survivor
+ dcp_search_results.yaml). Additive default-off flags keep every production
caller byte-identical: search_kopfmotiv(keep_all=), _prepare_seed(
keep_all_kopfmotivs=, harmonic_slots_override=).

Exhaustive coverage: a sweep seed's ONLY generative axis is the Phase-0
harmonic skeleton. enumerate_harmonic_skeletons (layer1_harmony, sharing the
walk rules with build_harmonic_skeleton) yields every skeleton the brief can
draw (57 for the 3-bar half-bar fugue); --skeletons runs one unit per skeleton
-- full coverage vs the ~6.6x coupon-collector redundancy of random seeds (377
seeds to see all 57).

Memory + robustness (first sweep OOM'd at unit 36): mirror the sibling
parallel-seed tools -- cap the BLAS thread vars and set
SERENDA_CS_SOLVE_WORKERS = cores/workers so each worker's CP-SAT thread pool
sizes down (8 workers -> 6 threads each, ~48 concurrent solves, not 384).
Per-unit fault isolation via future.exception() (L001 forbids try/except) so a
worker crash is a logged failed unit, never discards finished units. Progress
logged at INFO (Phase-3 heartbeat every 20 heads, SURVIVOR lines, per-unit
funnel); --log-file mirrors it for live watching; --max-units caps a sanity
slice.

Tests: subject_dcp_certify_test (falsifiers: a struck fifth fails ONLY at the
octave; parallel thirds fail ONLY at the tenth), subject_dcp_search_test
(ranking/dedup + manifest overlap), layer1_skeleton_enum_test (enumeration ==
the drawable set, off-graph falsifier). 26 targeted tests green incl. touched
seams; lawcheck clean. Run command:
  python tools/dcp_subject_search.py --skeletons --workers 8 --log-file output/dcp_sweep.log
