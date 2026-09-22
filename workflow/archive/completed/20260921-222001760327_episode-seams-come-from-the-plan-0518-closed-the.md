## 2026-09-21 (22:20) — Episode seams come from the plan (#0518 closed); the retrieved close is floored at the body (#0417 advanced)

Two findings drained in `serenda-wt\f0518-plan` (`s/f0518-plan`, tip `2ac0a4b3`). No dance was
composed; every compose was invention, duetto, sinfonia, prelude or toccata_prelude.

**#0518 -- CLOSED `implemented` (`ea177ae9`), and it moves NOT ONE NOTE.**

The owed half was "the cadence must state its own opening register". It does, but not from where
the finding's Fact 3 guessed. The source is each adjacent span's OWN authority, both pure functions
of the plan: `composition_model.imitative_sounding.entries_sounding` for the entries (already "the
one statement of what an imitative plan's entries sound", #0462 -- exposition through the exordium's
recipe, later entries through `entry_raw`, R016-truncated) and `render_cadence` for the cadence,
template close and retrieved final alike. `driver_spans.planned_stamp_pitches` builds it;
`planned_pitches_before` / `planned_pitches_within` replace the two `all_notes` readers, which are
deleted. A `CadenceSpec` field was NOT needed and would have been a second home for the stamp's
geometry (L017): the template's suspension split and the grid's spelling live behind the renderer,
which is exactly why `CadenceSpec.octaves` alone cannot state an opening pitch.

Measured before building (`tools/probe_planned_seam.py`, 5 inventions + 3 duetti): every episode
seam borders a stamp and never another episode; the plan states 376 of 376 voice-seams exactly.
Three duetto closing seams are why the source is `entries_sounding` and not `EntrySpec.octaves` --
each is a STRETTO FOLLOWER cut at its entry bar (#0500), so the full line's last degree is not the
note it ends on (planned 52 against a sounded 60). Inventions do not exhibit it, which is why the
finding's Fact 1 read 184/184.

Confirming compose: six pieces BYTE-IDENTICAL to the same seeds before. Band occupancy 21% before
and 21% after -- that share is #0515's, exactly as Fact 4 said. #0414 and #0515 are unblocked.

**#0417 -- ADVANCED, LEFT OPEN (`2ac0a4b3`). Its own central evidence was refuted on the way.**

Predicted "invention C/1009 closes 16 semitones under its body's floor" and measured **-10** --
ten semitones ABOVE it. Hard stop, diagnosed rather than patched: master moved the draw (BWV 595,
span 53, one seat -> BWV 531, span 36, two seats). The finding's "exactly one legal seat exists" is
false in general too -- 28 of 28 candidates in that piece's own pool are seatable and 21 have more
than one (`tools/probe_final_pool_span.py`). So the root is the SEAT after all, not the DRAW, and
the two stages of planner work the finding said were owed are not.

The live repro is in the prelude/toccata family: over 32 pieces, toccata_prelude C/2 (+12, seam
-20, past Bach's own minimum), Bb/1003 (+9), G/1004 (+9) and prelude C/1000 (+9)
(`tools/probe_ours_close_floor.py`, the same two questions `probe_close_floor.py` asked Bach).

Fixed by giving the retrieved seat the same correction the template half got: `CadenceSpec.body_floor`
(the script's lowest per-bar window low over the body) floors the BOTTOM line's seat window at
`body_floor - 7`, Bach's own maximum. The gather stays the target, the floor is the window. 4 of 32
over the bound -> 1, median 0 -> -1 (Bach's own), 29 of 32 byte-identical, no fault gained or lost.
The reverted build failed because it used a raise-only SAFETY, which lifted 11 compliant pieces and
no offender; a window is not a threshold.

Blind Bob on the moved toccata_prelude C/2, asked whether the ending's register is coherent:
*"Coherent. The close sounds from the band the piece has lived in"*, with C3 named as the piece's
most-used bass pitch and the leap into the close measured smaller than two already in the body. He
also clears #0407's CLIMB on the same piece ("register separation... pass"). His NOT FIT names
#0389 (the lower voice is not a voice, word for word), #0415 (bars 10-12 verbatim) and the quality
draw -- none of them this finding.

LEFT OPEN for one measured reason: toccata_prelude G/1004 survives because its PLANNED floor is 42
where the body realises 45, so the bound carries ten semitones of slack. The remaining work is a
better plan-time statement of the floor -- register-script work, not cadence work -- and it must not
be a tighter tolerance than Bach's +7 (that moves the compliant G/1002) or a leap ceiling.
