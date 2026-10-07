## 2026-10-07 (13:36) — toccata T2: the Adagio's chordal body, durezze and run into the close; D/1004, Am/1008 released and rendered

Toccata T2 (docs/Tier3_Design/toccata.md S6h), worktree serenda-wt\toccata-t2, uncommitted.

Study: tools/toccata_t2_study.py (bars|summary) over the seven S2.2 Adagios; rows mined by
tools/mine_toccata_adagios.py into data/mined/toccata/t2.yaml (adagio_body: 910, 911, 913, 915/2, 916).
Rules n/n: chordal body 5/7 (3-4 chords struck a bar); harmony ~2 a bar; tours related keys and returns 7/7;
suspensions 77/77 resolve down by step (top 34, inner 32, bass 11), chains 2/7; the top runs into the home close
4/6; ends on a held V 5/7, the tonic major 2/7.

Design: one critique (1 FATAL, 11 MAJORs) folded -- the body is a CHORDAL plan (four parts struck together, every
part a voice, top passing where a third, suspensions in the top and inner parts at the row's place rates, one ranked
search across every key area), not T1's runner texture; key areas per bar over the body only; approach only where
Bach's top runs faster.

Build: sectional_layout/body/sections/chordal, planner/chordal_{strikes,heads,cost,lines,search}, realize_chordal,
body_draw/body_witnesses; seams in the T1 modules. Three causes fixed by composing: a suspension past its quota costs
one (27 -> 12 held); no suspension across a span seam (R016 span_boundary ERROR); the hands reserve the runner's ROOM
(the row's median gap) in every support span (D/1004 approach, Am/1008 opening).

Composes (five at once): D/1004 and Am/1008 0 errors (18, 12 warnings); Cm/1000, Dm/1002, Gm/1005 refuse at T1's
step-walk wall in the opening (S6f.3-S6f.5) -- recorded, not attempted again.

Bob: no BLOCKER on either; both rendered to d:\downloads\serenda\toccata_{D_1004,Am_1008}_t2. Shared FLAW: the
chordal body is static (every harmony re-struck in all four parts, the top re-striking its note). Cause: rule 1 built
as re-strikes of one harmony; next round = re-strike only moving parts, tie the rest (S6h.7). Tests: toccata_* 82
green; lawcheck clean; validate OK.
