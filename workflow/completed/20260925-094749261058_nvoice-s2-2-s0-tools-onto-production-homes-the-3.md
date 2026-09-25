## 2026-09-25 (09:47) — nvoice S2.2: S0 tools onto production homes; the 3-rank frame promoted; R8 one home

S2.2 of the N-voice prelude plan (worktree serenda-wt\nvoice-s1, branch s/nvoice-s1), built under the operator's unattended /goal delegation. It is tools and data, plus inert src.

What landed:
- The three S0 tools (census_nvoice_seats, nvoice_finals_census, mine_register_frame_ranks) now read the rank schema through production's planner.register_frame_load and register_rank_rows. The S0 reader tools/register_frame_ranks_load.py and its test are retired. Its checks are held against the production loader: 34 3-rank rejects, plus the slice check, which the production parser lacked and now has. production owns the file name as REGISTER_FRAME_FILE.
- The 3-rank frame is promoted by a git mv to data/mined/preludes_3v/register_frame.yaml. The miner writes it there, with a generated header that names the loader and "R7 ruled (b)". Its report, preregistration and provenance stay in nvoice/frame_ranks_3v.
- R8 has one home: common.constants_texture.R8_HAND_SPAN = 12, read through the new playability.playability_inner_seat.inner_seat_reach. That function refuses anything that is not a keyboard, meaning two or more span hands (the test mix.consort_stereo.is_keyboard uses), so the harp is refused. The census's hand_reach and nvoice_corpus.R8_HAND_SPAN are deleted, and the finals census's HOLD_R8 model reads it.
- Inert renames: REGISTER_LEASH, DEVELOP_HOME_LIFT, seated_root and span_seat, plus the entry classification bar_marches. The census's +-7 rule is one helper, leashed_seats.
- VoiceParams.imputed (register_rank_rows 77 -> 79) names the fields the loader imputed to 0.0. The finals census reads it on the fig13 source only, where a null is an unmeasured Bach gather, so its fig13 gather targets stay identical. The stated_2rank_gather source keeps the imputed 0.0: it reproduces the first run, and it is the gather-at-home value production's draw reads. So the reviewer's "two sources treated differently" is by design, not a defect.

Measured:
- Q1: BEFORE by reverse-applying the diff, same day. Byte-identical, 268 of 268 files on P, A, I, X, C, S, T5 and V. canon_third_accompanied seed 1 exits 1 on both sides; that is the known engraving refusal.
- Re-stages: the 3v and 2v frames, seat_census_3v and finals_census moved text, paths, shas, stamps and ids only. No value moved; populations are compared by catalogue triple.
- The finals census is committed separately, re-staged on this commit's clean tree, so its code stamp names a real commit.
- No other census was re-staged. nvoice_settings and nvoice_corpus only lost R8_HAND_SPAN, which no census reads any more. corpus_record is read only by the two ported tools. The code-stamped plan censuses record their own staging head, which stays true.
- Tests: 547 + 553 targeted passed (fixer), and the key modules were re-run at the gate: 256 passed. lawcheck --new-only is clean and validate is OK.
- M008: register_frame_load 72, register_rank_rows 79, figure_register_trajectory 56, playability_inner_seat 7, constants_texture 37.

Refuted in review: asserting that the loaded slice equals its folder. The shipped 2-rank frames name `prelude` in preludes/ and `invention` in inventions/, so that assert would crash production.

Doc drift fixed: data/mined/_readme.md claimed every slice writer writes its head through mined_report. Six write their own head, stamped through corpus_provenance.

Carried to S2.4: the owed src promotion composition_model.device_schedule_cells._load_vocab, which the seat census reads privately.

Process: the S2.2 fixer of the previous owner session (5c26b2a6) was still alive after the handover and finished the fix pass. This session stopped its own duplicate fixer and gated the result.
