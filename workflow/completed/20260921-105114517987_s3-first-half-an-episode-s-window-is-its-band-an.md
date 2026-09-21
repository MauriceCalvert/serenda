## 2026-09-21 (10:51) — S3 first half: an episode's window is its BAND, and the skeleton route was refuted on the way

Continuing W5 into `register_authority.md` S3, which #0515 had measured as the blocker for the
entry seat reading the plan.

THE PREDICTION I MADE, AND IT MISSED. The obvious move was to give an episode the entry's
treatment: its window from its own MATERIAL -- the skeleton transposed across its reps. Built it
(`episode_material_line.py`), measured it, and it was no better than the placeholder it replaced:
median window 5 semitones against a realised span of 9, 63% of notes outside, against the
placeholder's 6 and 65%. **The skeleton does not predict an episode's register.** The figuration
does, and the figures are drawn at render time from a vocabulary the plan cannot enumerate. The
module is deleted, not kept; the refutation is in the replacement's docstring where the next
reader will look.

WHAT LANDED INSTEAD. What actually bounds an episode's figuration is `EpisodeSpec.register`, the
band `render_certified_arpeggio._register_frame`, `render_grids_register` and `render_seams` seat
into. So `planner/episode_band_seats.py` carries that width to a chord-ROOT seat -- the entry's
space. 65% of an episode's notes outside the planned window becomes 35%. `_material_span` and its
`_DEFAULT_REACH` are gone from the imitative chain entirely. Byte-inert: twelve inventions and one
piece of each of six genres identical to master by hash.

**So the unit for an episode is the BAND and for an entry the LINE, and that asymmetry is the
materials', not an inconsistency.**

WHAT THE MEASUREMENT FOUND THAT NOBODY WAS LOOKING FOR. Measuring the band verbatim, where the
episode planner puts it: **27% of an episode's notes fall outside its OWN band.** That is the
existing engine against its own bound, invisible until now because nothing compared the two. Filed
as #0518, and it is the floor no plan-time window can beat -- so it precedes the rest of S3, or the
ear would judge an overflow and a re-placement at once.

AND THE SEAM ROWS DID NOT GO AWAY -- nine of them, every one exactly 12 semitones. They are no
longer the two-conventions artefact #0515 described: both sides are root-anchored now, so each is
a genuine octave disagreement between where the entry's plan wants its root and where the
episode's does. The entry's home is corrected for its line's centre offset; the episode's band is
centred on its own seat; the two pull three semitones apart on a lattice whose rungs are twelve.
**That is #0466's lurch, reported by the plan instead of hidden by it** -- which is what a dark
stage is for.

No audition: no note moved.
