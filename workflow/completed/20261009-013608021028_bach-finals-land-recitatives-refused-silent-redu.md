## 2026-10-09 (01:36) — Bach finals land: recitatives refused, silent reduced voices refused at the draw

The Bach finals land: the pool regenerated on the re-mined canonical.db (458 finals, from 405), and a reduced close whose voice is silent until its last downbeat is refused at the draw.

Why held until now: the regenerated pool gave the C-major four-voice running pieces (fugue4 C/1, toccata C/1002) a sparse close. BWV 207/6's ritornello, reduced by register to four lines, handed voices that only strike the closing chord (three treble notes over one held bass). That is the draw's to refuse, not the pool's. cadence_retrieval._sounds_through, wired into voice_finals beside _lands, asks every reduced line to sound before the window's last downbeat. A one-bar window passes. Tests check_a_voice_silent_until_the_last_downbeat_is_refused and siblings.

The pool also lost the solo BWV 1001-1012 movements: their committed text is one actuator, and the extractor reads two or more. Four tests pinned to the old pool's contents were re-pinned:
- final_coverage: the mode gap is now 6/4, the voice-count gap minor 2/2.
- final_floor_walk: seed 1016, BWV 595 -> 794.
- finals_clausula: 839 kept; 1002 is asserted absent.
The 13 test files that read the pool: 331 passed.

Pieces (16, before/after): every one is checker-error-free. Toccata C/1002 is restored and toccata Dm/1000's one error is gone; the bowed preludes, sinfonia, both preludes C/arch and the other toccatas are unmoved. Moved, and only in the last bars: fugue4 C/1, trio sonata Gm/1002, praeludium G/1002, prelude Am/1004. Bob read those four blind and passed all four, no BLOCKER. FLAWs, each on one seed (logged, not fixed):
- fugue4 C/1: the top part ends on the third with the leading tone left; covered octaves into the final.
- trio: flute 1's augmented leap in bar 35.
- praeludium G/1002: the left hand is silent in bars 19-20 under the V, and ends on a bare three-octave G.
- prelude Am: none.
