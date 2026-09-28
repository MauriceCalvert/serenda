## 2026-09-28 (23:38) — N-voice parts core: B3 critique (2 rounds) fixed, prelude_voices Rev 12, Phase C build plan, stage 0

N-voice PARTS core, Phase B step 3 (critique) through Phase C (the staged build plan); stage 0 committed.

**What was done.**
- B3: five independent critics (Chaz / lessons / preservation / Bach / Bob's rubric) reviewed
  `docs/Tier3_Design/nvoice_parts.md`. Round 1: 3 fatal, 53 major, 38 minor. Fatal: lead turns drawn with a 1-bar
  median (against PT §1.2); K0 writing `actuator:` into keyboard consort rows (would route them to hand-bound
  scoring and move every harpsichord/organ piece); the `cross` mark and planned crossing with no mechanism on
  either trio carrier. All fixed: turns from Bach's TENURE, actuators land at K1, `cross` out of every palette
  until T1 designs it (crossing as continuation in a shared home), per-path consumers of the home, per-path
  fusion/collision vetoes, a formation for every shipped consort, a body-scoped planning key, a strict Bach
  scope (obbligato 39 / two_manual 22, arrangements and doubtful works excluded), the voice-count ruling (§2.5),
  set CN (canons), the dances never composed (shelved), the FORMATION line fully specified.
- Round 2 (the one re-critique): 0 fatal; 42 of 56 round-1 items resolved, 14 partial; 17 new major. All fixed
  (engraved instrument label kept at K1; the imitative/woven mix keeps `lead_timeline`; the subject arch gate as a
  second woven-register consumer; the K1 witness over every consort; M011's swap-test scope with the keyboards
  exempted by name; a `report` policy tied to its formations; marks per formation class; same-prompt Bob control;
  set CS through a new compose `consort` key; the harvested S2 plan committed as a record). A focused verifier
  read the round-2 fixes. Under the operator's delegation (/goal 2026-09-28) the lane did not stop for a clean
  third critique.
- prelude_voices.md Revision 12: §0.1 maps every superseded passage to the core stage that makes it true; 14
  superseded markers; the record (S0-S1.6, §3, §9) stands.
- Phase C: `docs/Tier3_Design/nvoice_parts_build.md` -- the gate recipe (Q1 performed pass, witness, targeted
  tests, M008, Bob with same-prompt control), stage 0, stage cards K0-K12/W, M1-M4/A3b, T1-T3, KB3/O/R4/KB4, the
  fates of every S2 item, loose-end owners.
- Decisions under delegation: design §10.6 (15 decided; open for him: the recorder bass floor, and ratifying
  M011's wording, the perceptual target's [proposed 2026-09-28] readings and bob.md's rewrite).
- Stage 0 code: `tools/q1.py --performed` and a compose `consort` key, with tests; sets CN and CS.

**Measured / verified.** Bach re-aggregations re-run (strict scopes reproduce); lawcheck clean on every new or
edited .py; M008 measured directly (all under cap; the census opts out as a reporting tool); validate.py OK;
targeted tests 118 passed (nvoice_parts_census_test, q1_test, publish_folder_test).

**Master facts for P1 (not this lane's moves):** 007's brief names the renamed `sinfonia_trio` and refuses on
master; 937cd3646 moves the wind_trio mix; 46703295d plausibly moves published 004/005 and the approved invention
C/1000.
