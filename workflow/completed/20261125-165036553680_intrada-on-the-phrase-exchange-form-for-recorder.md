## 2026-11-25 (16:50) — Intrada on the phrase_exchange Form for recorders_viol

The early-Baroque consort intrada, for soprano, alto and bass recorder over bass viol (recorders_viol), on a new
phrase_exchange Form (docs/Tier3_Design/intrada/_readme.md).

Study: seven Posch intradas (Musicalische Tafelfreudt 1621, Nos. 19-41) and Schein's Banchetto musicale No. 21,
read note by note. Scheidt's Ludi musici intrada is five-part and was excluded. The comparative corpus is kept apart:
43 canonical courantes, the legacy Handel/Rameau/Vivaldi courantes, BWV 588, and the Purcell canzona files.
Their boundaries were checked: 9364 and 9384 are whole sonatas with no marked boundary; 9386 is mistitled, its 9
bars of 3/2 being the Golden Sonata's second movement; only the Fairy Queen overture's canzona section is used.

Rules: data/grammars/intrada/ (rhythm, phrases, form, departures). Every record carries its source basis
(sources / corpus / ruling) and its witnesses. Plan, check, execute: the strains, call, phrases and the seed's
departures are planned, the plan is checked for plausibility, and the windows are written left to right. The last
strain's held tonic is the final, with a Picardy third in minor; the Form appends no close.

Departures: 1-3 per seed from six count alternatives, strong (bass_call, echo, deceptive, pause) and subtle
(key_shift, syncopation, extension), each named in the trace with its bars.

Verify: F 1000, G 1001, Dm 1000 and Am 1002 all give 0 errors. F 1000 also composes error-clean on recorder_quartet,
harpsichord and organ. Composer lists the genre. The audition is F 1000, delivered to d:\downloads\serenda\intrada_F_1000.
Seven pre-existing failures, identical on master, are not this change's: formation_consorts_test,
brief_voice_counts_test, and close_coverage_guarantee[chromatic_fantasia].
