## 2026-09-30 (22:07) — N-voice parts WS2: the imitative stretto's sounding parts in the mix

Stage WS2 of the parts-based N-voice core (his ruling 2026-09-30, design S10.6 item 163): on the block path (duetto,
invention) a stretto's answering part was ducked in the mix, because the exemption read only the planned lead. A
mix move, no note.

Design first (items 164-168). Measured before designing: every Q1 stretto's answer runs past its entry's claimed bar
(delay 1/4-1/2, overhang 1/4-1/2; half the answer in the Q1 duetti), and the keyboard CONSORTS duck (harpsichord,
clavichord, organ, piano: the continuation prompt said keyboards do not). Asked him two questions at the start:
"Whole answer, all paths" (the exemption spans each entry's SOUNDING window, woven too) and "Yes, both strettos"
(stretto and mirror_stretto).

Built: `entry_renderer.rendered_strettos` writes each block stretto's (lead, companion) as
`EntrySpec.sounding_parts` where the body is realised (`driver._render_body_stages`, beside WS's
`sounded_strettos`), never in the planner, which plans woven pieces too. The seating rule
`common.imitative_parts.entry_parts` is now read by the renderer, the record and both checker attests (three
restatements gone). The window `common.entry_window.entry_window` is read by `entry_raw`, `render_entry`,
`driver_spans._plan_spans`, the exordium's entry starts, `entry_attest._entry_lines` and the mix. No trace line.

Reviews: the spec review (wf_69e7ad4e-89c) simulated the mix on every Q1 consort item and corrected the prediction
from 11 files in CC7 alone to 13 files in the role (the ride, the note velocity and the played length). The
built-diff review (wf_54b39ebb-f43) found nothing material; its minors were folded. Tests and docs were written by
two parallel writers (wf_f485e460-5f0), and the stale `entry_renderer.md` was restated (wf_0025a0f5-bb9).

Gate: Q1 (his, D:\q1\ws2 against D:\q1\k12b): exactly the 13 declared `.human.mid` differ; 1623 files identical;
every differing event on its declared channel inside its declared window (the gate script); the published `.note`
files identical. The plan mirror and the chromatic probe are identical. Targeted tests: 77 files, 0 failed.
lawcheck, pyflakes-vs-HEAD and validate are clean. M008 is within the caps.

Moved: published 004, 005, 010 (republishing is his call; 010 stays unpublished), X's duetto and sinfonia, the CS
clavichord, florence, flute_cello, organ, piano, recorder_duo, violin_solo duetti and CS recorder_trio. Renders for
his ear (Bob cannot read a mix) are in d:\downloads\serenda\WS2_duetto_flute_cello_stretto_mix and
WS2_010_stretto_mix.

Also fixed on the way: `domain.md`'s treatment count and delay invariant (stale since 2026-09-15), and the renderer's
tie_suspensions comment. Measured and not changed (E011): the humaniser's thematic spans keep the claimed bars.
