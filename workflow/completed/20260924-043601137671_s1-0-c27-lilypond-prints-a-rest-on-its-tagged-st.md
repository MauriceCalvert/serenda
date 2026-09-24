## 2026-09-24 (04:36) — S1.0 C27: LilyPond prints a rest on its tagged staff (pre-existing, latent in the Q1 set)

S1.0 C27 -- a pre-existing engraving fault surfaced by the C23 review, fixed: LilyPond prints a rest on its tagged staff. Notes, traces, MusicXML and every .ly in the Q1 set identical (the fault is latent there); a fixture pins it.

THE FAULT: A1 keeps a whole-bar rest inside an excursion, and a rest after one, on the voice's HOME staff ("the vacated staff shows them", staff_assign._migrating), and the MusicXML writer places each rest by its tag. The LilyPond writer emitted a change of staff only before a SOUNDING note (`ly_voice._prelude_tokens`: `not note.is_rest`), so such a rest printed in the visited staff's context -- the home staff blank for that bar, and the visited staff given the voice's rest beside any filler.

FIX: a rest changes staff too, exactly as a note does (one condition). A rest inside an excursion (tagged with the destination) already sits in the destination's context, so nothing changes for it.

Prediction: a .ly moves only by change-of-staff tokens moving before, or around, a home-tagged rest; with every such token stripped, BEFORE and AFTER identical. Q1 over P + A + I + X (20 pieces): 170 files identical, ZERO .ly moved -- no home-tagged rest falls in a foreign staff context anywhere in the set, so the fault is latent there. The fixture (`notation_homes_test`): a voice homed low climbs for two bars onto the free upper staff and rests in bar 3; its Voice changes back to "down" before the bar-3 rest (without the fix the change comes only before bar 4's note).

Docs: notation_output.md S3.3 (both writers print a rest on its tagged staff); the design's landed list (C22-C24 hashes; C25-C27 and the carried cell-pool item; Next: S1.1a).

Tests: the notation tests (41 files) and the homes tests: 386 green.
