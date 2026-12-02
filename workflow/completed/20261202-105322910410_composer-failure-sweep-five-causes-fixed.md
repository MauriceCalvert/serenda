## 2026-12-02 (10:53) — Composer failure sweep: five causes fixed

Composer failure sweep (54 random UI selections over 5 genres, composed one at a time) grouped by cause; five fixed at source.
- solo intricacy was offered for pieces that cannot seat it (3-part imitative, organ toccata): 7 of 15 failures. The menu now drops solo (brief_intricacy.intricacy_choices lines=) and Compose refuses it with a clear message.
- two-voice frame manifests lacked voice_count: sonata_da_chiesa with a consort died in the register-arch gate; the seven headers now state voice_count: 2.
- Auto draw pinned one subject, so a subject that failed certification killed the compose; Auto now pins key and length only and the seed's walk redraws.
- march chunks sized to a copy count the complex has no model for (fugue seed 6915): new weave_march_copies sizes each chunk to a marchable count and the subject certificate refuses a plan with an unmarchable gap.
- toccata call_bar restated its statement from the fifth bar, a two-attack head's fragment equals its statement, so three equal bars tripped literal_repeat (error): the call now cycles its four forms.
- manual_pedal_test pinned stems absent from the re-layered 3v frame (failing on master): now read from the committed manifest; three tests remain failing on head-shape assumptions.
Outstanding: invention at the body floor can be refused by the W1 ruler on every draw (seeds 1801, 9558, key areas [3,8,8,7]); a sinfonia Dm march after a statement entry can have no clean candidate (seed 4476); fugue tour_de_force can exceed 590 s; canon needs minor 3-voice subjects.
