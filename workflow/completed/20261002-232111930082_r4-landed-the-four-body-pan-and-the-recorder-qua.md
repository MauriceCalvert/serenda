## 2026-10-02 (23:21) — R4 landed: the four-body pan and the recorder quartet over a great bass in C (certified)

R4 (nvoice_parts.md S2.4 ex. 5), the four-part consort, built for the summary session's four-voice audition
push (operator's top priority 2026-10-02 night: impressive four-voice auditions by 07:00), split with lane D2,
whose woven `fugue4` it binds. Two commits on master, both under the operator's delegation:

- e12844c3a -- the four-body pan (S8.1, S10.6 item 5): exactly four bodies take -0.6, +0.6, -0.2, +0.2 in
  formation order (every adjacent pair on opposite sides); five or more stay refused. No shipped consort has four
  bodies: every shipped pan unchanged. Landed first, alone, at lane D2's request (its harpsichord4_woven probe
  hit the refusal).
- da7b1c6f3 -- consort_4 (four single-line players; centre homes and no home group, lane D2's stated requirement
  for the four-part weave; entry presence, the trio's ruled hand-off marks, tenure [2, 6]); recorder_great_bass
  [48, 71] (the bass floor DECIDED, S10.6 item 6: C3 = 48 inside Bob's 43-50; VCSL has no great bass, so the bass
  recorder's patch is extended down to key 48 by tools/extend_sfz_compass.py, the ruled harpsichord/organ route,
  and recorder_great_bass.rpp repointed at it); recorder_quartet (soprano / alto / tenor / great bass); its
  temperament certificate -- CERTIFIED in every band, the great bass A4 414.45 Hz, slopes 1.002-1.003, fit
  0.02-0.03 cents on the extended keys too.

Not built: S2.4 ex. 5's bound homes and one home group (the weave reads band_centre); for the record the draw's
exact enumeration puts the criterion's first G at 13 on these compasses. Targeted tests: consort_stereo_rules,
consort_mix, instrumentation_playability, formation_load, pair_relations_load -- green. Next: compose lane D2's
best fugue4 seeds with --consort recorder_quartet, E010, Bob, render FOUR_<name>_recorder_quartet to
d:\downloads\serenda.
