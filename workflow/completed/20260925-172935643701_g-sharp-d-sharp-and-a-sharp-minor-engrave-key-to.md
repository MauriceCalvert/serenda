## 2026-09-25 (17:29) — G-sharp, D-sharp and A-sharp minor engrave (key_to_fifths per mode)

**G-sharp, D-sharp and A-sharp minor engrave** (`src/output/key_notation.py`, on `s/cello-c2`, surfaced by the C2
registration).

`key_to_fifths` read a minor key's signature as its SAME-ROOT major's minus three, looking the root up in the major
table. G#, D# and A# are theoretical MAJOR keys, so G#m (5 sharps), D#m (6) and A#m (7) refused at engraving with
*"root 'G#' has no key signature"*, after the `.note` and `.trace` were written. Found when the registration composed
the non-registered probes of C1's pre-registered alternate G-sharp minor 1002 (probes G#m 1009 and 1020: compose exit 1
in `accidental_state` via `key_signature_alters`). C1 never composed that alternate, so the fault was latent.

Fix at source: one table per mode, the fifteen engravable signatures each (`_MINOR_FIFTHS`, A-flat minor -7 to A-sharp
minor +7); a root outside its mode's table refuses, naming the mode. Every key that engraved before takes the same
fifths (the theoretical flat minors Dbm, Gbm, Cbm still refuse, now by the table instead of the range assert).

Tests (`tests/notation_key_helpers_test.py`, 16 passed): G#m/D#m/A#m -> 5/6/7 and G#m's five sharps; every minor
three fifths flatward of its same-root major over the twelve shared roots; eight keys past seven accidentals refuse
(Dbm, Gbm, Cbm, E#m, B#m, G#, D#, Fb). On HEAD's unfixed module the G#m check fails (mutation screen). Notation tests
key helpers 16, accidentals 10, spelling 15, mx measures 6, musicxml 4, lilypond 10, layout 9, mxl 4, reject 11: all
passed. Confirming compose (once, non-registered): G#m 1009 and 1020 exit 0; `.note` byte-identical to the pre-fix
probes, `.trace` identical but for the refusal lines the failed compose appended; the `.ly` prints `\key gis \minor`,
the `.mxl` `<fifths>5</fifths>`. Violin screen against master: 24 of 24 files, 0 differ. M008 key_notation 20
(`key_to_fifths` 6). lawcheck clean.
