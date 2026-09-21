## 2026-09-21 (20:08) — #0435: Bach measured, the plunge fix built and REFUSED by Bob, root moved one layer out

#0435 stays OPEN. The fix was built, measured, taken to Bob, refused and reverted;
nothing of it is in the tree. What the session leaves behind is the measurement
and a sharper root, both written into the finding.

BACH, the table the finding said did not exist. 15 two-part inventions, tTheme
entries on the LOWER actuator (picked by median pitch, since ordinal is MIDI order
and not register), that voice's exposition entry excluded. 296 lower-led
development entries: the continuing UPPER voice moves into its first note of the
entry by a STEP -- median 2 semitones, p90 7 -- leaps an octave or more 3/296, a
twelfth or more 1/296, and opens BELOW the lead 0/296. A spine plus one partner.

HALF THIS FINDING IS REFUTED ON MASTER. Its own 17-piece batch, its own scan
script: 0/87 open below the lead (it reported 3/105). The plunge half survives at
8/87 (was 12/105), median 3 vs Bach's 2, p90 9 vs his 7. duetto G/1005 -- the piece
Bob's original sentence came from -- is down to ONE plunge.

BUILT: `seam_plunge_count`, a threshold count at Bach's partner (>= an octave, not
a distance -- ranking the distance drives the seam to a repeated note, which is not
his spine), ranked into the anchor grid as (errors, inverted, warnings, PLUNGE,
crossing, muddy, reused). Batch plunges 8/87 -> 4/87, p90 9 -> 7, max 19 -> 16;
census over 90 pieces error-clean 67 -> 67, errors 28 -> 27 (a literal_repeat error
gone from invention F/1000), warnings 486 -> 487, controls byte-identical.

BOB, BLIND, NAMED THE TARGET FAULT AND REFUSED: "The entry seams (bars 3, 23, 42,
46). The engine relocates a voice to make room for an entry by leaping it there,
rather than leading it there over the preceding two beats... Bach's continuing
voice walks into position; this one is teleported."

THE ROOT IS ONE LAYER OUT. Bar 23 is the seam the term fixed. Bars 3, 42 and 46 are
seams the gate CANNOT SEE: `_adjacent_context_notes` gives it only an adjoining
cadence and an already-planned entry; exposition entries are excluded by design and
EPISODES ARE NOT THERE AT ALL -- they are planned into the gaps after the entries
are seated, which `_search_anchor_grid`'s own comment already says. In duetto
G/1005 one entry in thirteen has an arrival the gate can read. So the finding's own
fix sketch -- seat the CS against its own arrival -- cannot be executed where it is
aimed: at seating time the arrival does not exist yet.

The promising design is therefore NOT in the entry planner: the EPISODE is planned
after the entries and already carries per-voice bands, so it is what can be made to
LAND on the entry's opening pitch -- the entry seat stands and the approach walks
into it, planned, never transposed (D008). That is `src/episode/`.
