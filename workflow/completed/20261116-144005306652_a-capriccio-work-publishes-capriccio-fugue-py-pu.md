## 2026-11-16 (14:40) — A capriccio work publishes: capriccio_fugue.py --publish, one PDF book, one MusicXML a movement

A capriccio work publishes: tools/capriccio_fugue.py --publish (runbook section 4), on s/capriccio-publish.

Before, no route existed: compose.py --publish refused an assembly, publish.cmd needs a .brief, and the capriccio
tool engraved nothing. Now the tool composes, joins and checks the work in a staging folder (E010: refused unless
the checker passes the joined .note), and publisher/publish_work.py renders and tags the FLAC (suite consort,
reverb), engraves ONE PDF book (output/engrave_book.py: each movement laid out by engrave.laid_score as a single
piece is, its own \score under its heading, the work's title "Capriccio and Fugue in <key>", the instrument line the
movements' instrument files) and one MusicXML a movement (.m1.mxl, .m2.mxl), then bundles by publish.py's own
allow-list and slot allocation. The tool also writes the work's .brief (inputs, and each movement's genre, seed,
consort, subject) in both modes.

Refactors: engrave.laid_score (the one layout, shared by engrave_score and the book), lilypond_writer.score_lines,
ly_score_frame.book_preamble, publish.allocate_bundle / rehome public; the tool's join moved to assembly/work_join.py
(M008: the tool was 103 statements, now 64).

Published publish\015_Capriccio_and_Fugue_A_Minor (capriccio_work Am/1001, the arioso chain, its sinfonia fugue seed
2010): 0 ERRORs, 7-page PDF, .mid byte-identical to the piece Bob released. A first publish printed the woven
fugue's actuator names on the instrument line and no key in the title; fixed and republished into slot 15.
Not fixed, house-wide: every published consort piece prints raw instrument/actuator names on its instrument line
(012: "Organ_Two_Manual_M1, ...", 010: "Flute_Concert").
Tests: 1264 related pass (new: engrave_book_test, publish_work_test, a rehome must-reject); lawcheck and validate
clean. Full suite not run.
