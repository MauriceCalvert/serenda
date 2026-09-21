## 2026-09-21 (11:06) — 0518 apportioned: the episode carrier seats itself from REALISED notes, and my own diagnosis was wrong

Took #0518 -- "27% of an episode's notes fall outside its own planned band" -- expecting to
apportion an overflow by renderer and fix it at source. The apportionment did happen; the
diagnosis it produced is the opposite of the one I filed.

**THE PREMISE WAS WRONG: the carrier is not handed that band.** `render_certified_arpeggio.
_register_frame` says so in place, with an ear behind it (Bob, 2026-09-02): the band it voices
each slot's chord in runs from the voice's ARRIVAL pitch to its DEPARTURE pitch, interpolated by
the rep's position and held only inside the COMPASS. `EpisodeSpec.register` is the FALLBACK, for a
voice absent from both seams. So the 26% is not an overflow -- it is the carrier correctly doing
what it was built to do, and my finding was measuring it against a bound nobody gave it.

**THE REAL DEFECT, which the same reading found.** `driver_pipeline` builds those endpoints from
`all_notes` -- REALISED pitches, read back out of the rendered stream. That is
`register_authority.md` S7's rejected alternative 5, "realized-feedback seating", verbatim: *"the
plan must own the octave (L025); the renderer proves, never chooses."* The rejection was registered
2026-08-27; this seating landed 2026-09-02, five days later, on its own ear evidence, and nothing
noticed the two had met. The code's own L028 justification even calls them "two PLANNED seam
pitches" -- they are not, and that word is corrected.

The ear is not in dispute. Bob approved the RESULT -- a register that travels with the music
instead of sitting on one number per episode -- and that result is right. The MECHANISM is what is
wrong, and the same interpolation is statable from the DP chain's own seats.

**APPORTIONED** (12 inventions, each episode bar attributed to the realiser the trace names):
certified arpeggio 29% outside over 330 bar-voices, transform reps 10% over 26, 26% overall. The
arpeggio is 330 of the 356 apportioned bar-voices and carries the whole effect -- exactly what its
docstring predicts.

**SHIPPED:** the episode's planned band now rides its `L2 Episode` trace line (the one register
bound the episode planner produces, written nowhere a reader could check it -- half of why this
went unmeasured), `tools/probe_episode_band_overflow.py` as the committed apportionment, the
corrected #0518, and the four documents that repeated my wrong premise (the Tier3 staging, the
Tier4 S4.4 bullets, the fingerprints W5 state, `episode_band_seats`' own docstring). Byte-inert:
twelve inventions identical to master by hash.

**So S3's remaining content is now known and it is not what the staging assumed**: not "place the
band better" -- that would move only the fallback -- but state the interpolation in the PLAN. It
moves notes in every imitative genre, so it goes to Bob and then the ear, and it needs one design
decision first: the DP's window is per-candidate while an interpolated band is per-TRANSITION.
