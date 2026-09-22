## 2026-09-20 (19:14) — R10 S9: the archetype layer is built -- two whole shapes, and the length is a consequence

Operator, after reading the band work: "are we over-engineering? ... i think that statistics is not the
efficient approach", then "the genre has N coherent form-archetypes, draw one and realise it", "more
musical" (split on the audible device), and "if we can't do 1012, tough. build it". Built.

THE NUMBER THAT MADE THE CASE. Bars per phase across the six is 5.20, 5.25, 5.25 || 8.80, 9.45, 10.11 --
BIMODAL, and the gap holds no prelude. S3.2's promoted band is [5.25, 8.8], drawn uniformly: the generator
was drawing from a void, and the 54% rejection rate I spent the afternoon "improving" was the model
discovering its own incoherence. A band over a bimodal quantity is not a weak measurement, it is a wrong
one, and every other S3.2 band is now flagged suspect for the same reason.

TWO ARCHETYPES, EACH ATTESTED TWICE, split on the sequence count -- binary across all six (0, 0, 4, 4, 0,
0), so no threshold is chosen and none can be argued over. `spun` (1007, 1008): no sequences, 5.25 bars a
phase in BOTH, closes over a dominant pedal. `sequential` (1009, 1010): four sequences, 8.8 and 10.111,
closes over a tonic pedal. Three independent features agree on one 2-2 split, and the OPENING cuts across
both 1-1 so it factorises out as a free choice.

THE LENGTH IS NO LONGER DRAWN. It is the sum of the phases drawn, which is what "an archetype scales by
adding phases" means taken literally -- and the product holds exactly in all six preludes. So
admissible_lengths, draw_bars and S6.6's whole feasibility apparatus now have no caller. His earlier
length ruling is satisfied in a stronger form than it asked for: the architecture does not admit a length,
it determines one.

THE PHASE LENGTHS ARE POOLS, NOT A HISTOGRAM TO FIT. Within a piece the phases are not equal (1007 runs 5,
4, 6, 3, 6, 6, 6, 6), so `phase_bars` is a mean and cannot be an input. Three small enumerable pools per
archetype -- opening, interior, close -- and `spun`'s interior is {3:1, 4:4, 5:4, 6:4, 7:2, 8:1}. Twenty
observations over six values is a vocabulary; it is not a distribution and is not treated as one.

THE INTERIOR IS A GRAMMAR, NOT A TEMPLATE. S3.3's refusal of a phase-type template stands. Three rules,
each 4/4 in the family: the opening and close are positional; every travelling spin precedes every home
spin (the key itinerary seen at the phase level); the first interior phase is the archetype's own device.
Everything else is a uniform arrangement, achieved by a random interleave that PRESERVES each list's
internal order.

A REAL BUG, CAUGHT BY THE AGGREGATE'S OWN INVARIANT. My first pass put the device first by SWAPPING it
into position 0, which can carry a travelling spin into a later slot and past a home spin -- breaking the
one rule the interleave exists to preserve. ArchetypeLayout.__post_init__ refused it on 8 of 13 checks.
The device is now taken out of the pool and placed at the head, a construction that cannot commit the
fault.

THE TEST THAT CARRIES THE ARGUMENT: the two archetypes must not overlap in realised bars-per-phase. A
generator whose own output filled the family's empty gap would have reinvented the fault that produced the
pieces he rejected. Measured over 100 seeds each, `spun` realises 5.2-5.8 and `sequential` 9.1-10.9.

The R7 gate's attestable population widened from R1's three to the six family parts: `sequential` is
attested by 1009 AND 1010, and 1010 is excluded from R1 for its home share and itinerary, not its phase
structure -- so citing it is honest evidence for a SHAPE while the laws that exclude it still govern what
gets written. The gate's purpose is that an entry announce its population; restricting that announcement
to R1 was incidental.

Gates: solo_line_archetype_test 13 checks; 130 passed / 8 skipped across five modules; new modules 28-95
statements against M008's 80 (the mine carries the measurement-tool opt-out); lawcheck --new-only clean;
validate 456. NOT WIRED -- the Form still reads the model files, and nothing here has been heard.
