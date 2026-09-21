## 2026-09-21 (15:28) — The woven sinfonia sounds its key journey: a station is a real transposition (#0411)

#0411's binding fault had one root: `weave_place.realize_line` minted every note through the HOME
key's root and scale, and a station was reached by a diatonic LEVEL inside that one scale. A
diatonic rotation of one scale is a MODE -- it cannot produce a pitch class that scale does not
hold. "No accidentals at all" was not a decision that went wrong; it was the identity of the pitch
path, and no seat, level or episode change could ever have reached it.

Measured first, over `corpus/canonical.db`'s 15 Sinfonias: 62% of Bach's sinfonia bars carry a pitch
class outside the home scale (348 of 544; 11.0% of notes), per piece 39% (BWV792) to 100% (BWV795) --
zero is outside his entire range. A key area of >= 3 bars sounds its OWN leading tone in 37 of 42
cases (88%).

`src/weave/weave_station_key.py` (new): a block is realised in its STATION KEY -- the local key of
the plan's harmonic-grid slot covering the BLOCK's onset -- as a real transposition. Between two
keys of the same mode that is an isometry, so the counterpoint certificate transports VERBATIM,
strictly stronger than the diatonic level it replaces as the key carrier; across a mode change the
gate re-certifies as it already does. Threaded as `weave_itinerary(grid=plan.harmonic_grid)`. The
level axis SURVIVES as the register fold and the deploy-or-substitute ladder inside the station key.
`Placed` gains `local_key`, stamped at every minting site, so the speller letters a station's degree
in the station's own key (B-flat in an F station, not A-sharp in the home C).

Predicted and confirmed on C/1002: a station's scale differs from the home scale read from the
station tonic at exactly ONE degree, so the Dm and F stations gain B-flat and nothing else; bars
1-12 keep every pitch (only 10 durations move, the global rest pass re-chopping). Body bars carrying
a non-home pitch class: 0 of 30 -> 11 of 30. Nine pieces (seeds 1000-1004 x C/Am) all 0 errors,
16-44% of bars departing. Where a plan visits the DOMINANT the applied leading tone now sounds:
C/1000 bars 12-17 and C/1004 bars 17-26 carry F-sharp across their G stations.

Blind Bob on the error-clean piece answered this finding's own target: "B-flat enters at bar 13 ...
this is a real tonicization of the subdominant, not a colour, and it is confirmed by the subject
itself being restated in it at bar 18." But his verdict is still NOT FIT and his binding fault has
MOVED to the held middle voice (#0430): two notes a bar on beats 1 and 3 in 21 of 32 bars. His
prescription ties #0411's remaining bullets to #0430 in one edit: "make the middle part hold over
the change instead of stopping on it, and the suspensions, the elisions and the third line all
become available from the same edit." Still zero suspensions, and exactly one note in 637 sounds
across a bar line. #0411 therefore stays OPEN with a Progress section recording all of this.
