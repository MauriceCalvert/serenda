## 2026-07-16 (22:25) — Cantabile arioso prelude idiom built + published

Built a new `idiom: arioso` on the PeriodicModel circle-of-fifths continuous spine
(brief-driven, no env flag) -- the melody-led WTC prelude archetype A4 (cantabile
aria/arioso), the first non-figuration-led prelude Form. Design: docs/Tier3_Design/arioso_prelude.md.

Surface: singing head from the subject generator (mandatory law) via a 2-voice sub-brief
(Seufzer/suspensive) reduced by cell_from_subject_pair, voice-led anchor on chord tones;
cantabile per-bar sustain/melisma/sigh rhythm (AriosoPlan, planner-drawn) with 16th melisma
flourishes + strong-beat appoggiatura sighs resolving down (R015); pulsing triad accompaniment
(bass + 2 inner, harpsichord4) on the half-note pulse, voice-led by nearest-motion with a
find_pair_parallels at-source veto (no degrading fallback). Continuous modulation Am->Dm->Gm->Cm->Am,
ONE final PAC, no interior cadences.

New: src/figuration/arioso_{rhythm,fill,voicing,accompaniment,renderer}.py, composition_model/periodic_arioso.py,
common/domain_arioso.py (AriosoPlan), data/genres/arioso.yaml, tests/arioso_test.py; idiom wired into periodic.py.

Ear: operator-approved ("not perfect but approved"). Known blemish: 1 parallel octave at bar 12->13 the veto
could not clear; melody leaps wider/higher than a pure cantabile line -- root-cause fix (fuller melody
voice-leading) identified, deferred. Published publish/012_Arioso_A_Minor_Harpsichord4 (FLAC Werckmeister/415 + PDF);
audition delivered to d:\downloads\arioso_Am_1000. Tests 6/6, lawcheck clean, validate 159 OK.
