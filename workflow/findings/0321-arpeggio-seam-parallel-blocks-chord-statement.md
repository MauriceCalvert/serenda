---
id: 0321
slug: arpeggio-seam-parallel-blocks-chord-statement
severity: low
disposition: implemented
scope: src/counterpoint/arpeggiate.py, src/episode/render_certified_arpeggio.py, src/episode/render_certified_exchange.py, src/checker/piece_checker_harmony.py
rules: [E010]
blocked_by: []
---

# A chord-stating arpeggio that would parallel a rep seam is dropped, leaving the chord unstated

## Repro

`invention --home-key Am --seed 1000 --subject prize_Am_985_00`, bar 29:

    29.3: [error] chord_not_stated -- the ii of C major plans D F A, but D never
          sounds in bar 29 beats 3-4 -- the planned chord is not the chord heard

This is the sole residual after the #0314 fit-static fix (the piece is otherwise
error-clean, 16 -> 1). Bar 29 is the last rep of a static C episode (bars 28-29),
its second half-bar a `C ii PD` pivot back to Am at the entry (bar 30).

## Root (instrumented)

The chord-stating arpeggio path IS attempted (2-voice) and its candidate pool is
non-empty and octave-fitted (`input_sizes [4,4]`, `seat_faults` empty). But **every
candidate is rejected by `_clears_seams`** (`ranked 8 -> seams 8`): the arpeggio's
opening vertical is a **root-octave** (`D4/D3`) -- all four `_ARPEGGIO_PATTERNS`
open on the root (offset 0, the idiomatic `1-3-1-5-1`), and the sequenced support
re-roots onto the same slot root -- and the previous rep closes on a **root-octave**
(`E4/E3`), so `E-octave -> D-octave` is **parallel octaves** at the opening seam
(`_seam_parallel`). The non-chord-stating exchange path then fires (it clears the
seam precisely by leaving the ii root implicit) -> `chord_not_stated`.

The conflict is **inherent to two voices**: at this seam you can state the
pre-dominant/pivot root (root-octave -> parallel) OR clear the seam (root implicit),
not both. It is NOT the #0314 octave-fit gap (finding closed by this change); it is a
distinct seam-vs-statement constraint.

## Resolution paths (operator ruling required)

- **(A) Checker-scope.** Exempt `chord_not_stated` where stating the planned chord's
  missing degree would force a parallel at a rep seam -- the 2-voice
  pre-dominant-implicit case, in the tradition of the `masked_resolution` /
  `exposed_second_over_sustain` cadence-scoping (ruling 2026-08-23). Verify first
  against the corpus: does Bach state the pre-dominant/pivot root in a 2-voice
  cadential approach here, or leave it implicit to keep the voice-leading clean? If
  he leaves it implicit, the exchange path's behaviour is idiomatic and the checker
  over-flags. Reaches zero without touching generation.
- **(B) Seam-aware arpeggio opening.** Offer a non-root opening (start on the third
  or fifth) when the root would parallel the prior close. Reaches zero via
  generation, but it is an octave/seat knob (a way-of-working hard-stop), carries
  regression risk across every static episode, and needs a full seed re-sweep.

Recommend (A) pending the corpus check.

## Resolution

**Premise overturned -- not an inherent conflict.** It assumed no chord-stating,
seam-clean, non-crossing variant existed. False: one exists in the EXCHANGE pool
(distinct from the arpeggio pool, whose openings all root-double). The concurrent
master work #3ff19bbe (`certified-exchange seat states the episode grid chord`)
added a `_states_grid_chords` gate to the exchange path; merged with this branch's
`clears_crossing` gate, the exchange now selects a variant that STATES the ii chord
AND clears the seam AND does not cross -- exactly the variant the pre-merge exchange
left unselected (it was free to leave the root implicit). Neither resolution path
(A checker-scope, B seam-aware arpeggio) is needed.

Verified: `invention --home-key Am --seed 1000 --subject prize_Am_985_00` is now
error-clean (16 -> 0). No generation knob touched; no checker scope changed.
