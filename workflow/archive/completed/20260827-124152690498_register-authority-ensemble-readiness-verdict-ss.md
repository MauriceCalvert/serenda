## 2026-08-27 (12:41) — register_authority ensemble readiness -- verdict + SS6.9 folded in

Operator asked whether the register design works for duos/trios/quatuors and keyboard+
monophonic textures. 4-dimension audit + critic (5 agents), tree-grounded. Doc amended
(SS6.9 + SS4.1/SS4.2 load-bearing fixes + SS6.8 correction + S3 seed).

VERDICT: shapes are body-agnostic and the tree is FURTHER ALONG than assumed -- pair policy
is body-topology data end-to-end since #0103 (checker treats distinct-body crossing/unison as
idiomatic; enforce_no_cross = not is_consort; emit gate body-scoped), and all instrument
physics flows through VoiceCapability (21 instrument YAMLs incl. winds' requires_rest/
breath_unit; violin.yaml survived the genre excision).

LOAD-BEARING FIXES FOLDED IN: (1) SS4.1 draw_homes conditioned on the body-grouped
planning_band -- the keyboard prior is PROVABLY infeasible unconditioned on shipping consorts
(violin floor 55 > bass home 54; soprano recorder floor 72 > treble home 71.5); (2) SS4.2
ledger order-row POLICY keyed by pair class from Scoring.voice_bodies() -- shared-body pairs
strict, distinct-body pairs carry NO order row, adjacency defined only within a body; (3)
SS6.8 population claim corrected: 109/134 + 50/101 mono movements are keyboard-scored -- the
warrant licenses keyboard N-voice mining, NOT ensembles; (4) S3 gains a distinct-body
acceptance seed (--consort violin_cello) -- S0-S8 otherwise had ZERO distinct-body case (the
duetto genre is consort: harpsichord, one body).

PER FORMATION: duo of two DIFFERENT instruments = live today via --consort, blockers are the
register seams S3 fixes; two SAME instruments conflate to one body (body=name) -> per-voice
body: override, data only. Trio: continuo texture is NOT the trio-sonata skeleton
(subordinate companion); reusable half = the bass layer; equal uppers = order-row-free pair +
layered-bass solver variant. Quatuor: +1 pair class, solver/data dominate. OBBLIGATO
(BWV 1014 model): topology fits EXACTLY (violin-vs-RH free, RH-LH strict, hands static so
SS6.8(iv) vanishes) -- cheapest 3-voice entry, rides S8 continuo work -- but unconstructible
at the SCORING layer (all-keyboard-or-all-monophonic builders, len(actuators)==1 assert,
no actuator field in consort YAML, single-profile humanise assert): scoring work, outside
this design.

BUILD/MINE INVERSION (the decision-shaping fact): buildable formations (duos) are
corpus-starved (telemann 6 duo movements < HULL 16; legacy DBs channel-lossy -- type-0
collapse, tTrack.name NULL in all 8 DBs, Corelli violin tracks 46.9% chordal = merged parts;
unsegmented whole-sonata files; no tHarmony outside canonical; no Purcell viol fantasias in
any DB); the minable formation (obbligato: 44 preferred movements by tWork.scoring, 43 with
tHarmony) is the one no builder can score. Ensemble homes = authored + ear-gated at consort
adoption; mining only for obbligato (melody-actuator-only mono screen + a selection.py
scoring selector -- the one tooling hole). Wind consorts need a PRESENCE SCHEDULER as the
named owner writing TACET into the script (apply_breaths is only a catch-breath shaver).
