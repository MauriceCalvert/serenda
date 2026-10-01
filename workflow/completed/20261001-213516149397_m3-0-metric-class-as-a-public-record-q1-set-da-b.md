## 2026-10-01 (21:35) — M3.0: metric class as a public record, Q1 set DA, Bach by region on the imitative slices

M3.0 of the N-voice parts lane (output/nvoice_parts/m3/design.md S2), built in serenda-wt\m3 on master 4ba484bdb.

What landed:
- Checker promotions, behaviour-neutral: `MetricMember` (piece_checker_faults) + public `metric_members` (piece_checker_beat_octaves), the metric class's one home; `find_pair_metric_parallels` and `_check_metric_parallels` read it through `metric_fault`, every detail byte-identical. `corpus_check._voice_of` -> `voice_of`.
- Q1 set DA (the approved duetto D/37 by its own recipe: duetto seed 37, --subject prize_C_42_09 --affect stolz, key drawn); q1_sets/q1_compose take `subject` and `affect`.
- tools/mine_metric_regions.py (+ metric_regions_read, metric_regions_items): Bach by region on the inventions, duetti and sinfonias (populations m3_inventions/m3_duetti/m3_sinfonias, actuators family), staged in data/mined/nvoice/metric_regions/ under FM S2.1's registration convention.

Bach results: F3 STOP reproduced on all 32 movements (class 20/11/14, kind 11/8/12; refused BWV 779 double stop, BWV 801 9/16). F2 expectation held (3 members inside any window, 2 inside exact ones, both BWV 798). F4 over 184 joints: T1 link 16/49 = .33 -> converse (Bach rarely adjusts only the link note: a link-note departure answers for a move Bach does not make); T2 perfect heads 32/250 = .13 -> converse (Bach's joint heads are imperfect: (c)'s head rule has a Bach reading); T3 runner swap 52/128 = .41 -> no reading. 3 class members on joints.

Gate: Q1 BEFORE D:\q1\m3base (base tree serenda-wt\m3base at 4ba484bdb, 21 sets incl. SQ and DA; equals BR.0's own Q1 br0_after, 2300 identical + DA) vs AFTER D:\q1\m30: 2312 identical, 3 .txt differ only by the worktree path in B 007's refusal message. published: 010 identical, 004/005 move as on the base. Tests 239 green (checker, corpus_check, line kernel, miner 19, q1 56, selection loaders, figure memory), lawcheck clean, M008 measured (beat_octaves 73, faults 33), validate OK.

D/37 on the base composes 788 notes; the approved render (d130254e9) had 792 -- the base's D/37 differs from the approved one (expected, m3a minor 7; reported at M3a).
