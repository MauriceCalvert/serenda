What happens when the composed music isn't prefect.

---

**Failure mode 1: A rule is violated.**

A parallel fifth appears. A voice leaves its register. A cadence lands on the wrong pitch. These are bugs — the Realisation produced output that contradicts the FormalPlan, or the Specification produced a plan that contradicts the design rules.

Response: find which layer produced the error. If the FormalPlan contains the error (wrong cadence bar, register target that can't be satisfied), fix the Specification. If the FormalPlan is correct but the notes are wrong, fix the Realisation. Because the Realisation is deterministic, every bug is reproducible and locatable. This is ordinary debugging.

---

**Failure mode 2: The rules are all satisfied but the music is dull.**

No parallels. Voices in range. Cadences land correctly. But listening to it: mechanical, no surprise, no character. This is the failure Andante had.

Response: this is not a bug. It is a gap in the design — something musically necessary was not specified. The correct response is to go back to the design ([`docs/Tier2_Architecture/design.md`](../Tier2_Architecture/design.md) and the Tier 3 design records), identify what is missing, and add it to the design, then the specs, then the code. Do not patch the Realisation. Do not add heuristic costs. Add a *decision* to the Specification that was not there before.

The discipline here matters: the temptation is to add a cost function or a random nudge to the Realisation to make it "less mechanical." That is how Andante's builder grew to 9,700 lines. Every nudge is a deferred design decision accumulating as anonymous logic.

---

**Failure mode 3: The music is technically fine and not dull, but not Bach.**

It sounds like competent baroque counterpoint written by a capable student — correct, shaped, directed — but missing the *quality* that makes Bach's music inevitable.

Response: this is the hardest case and it may not be solvable by the system as designed. The honest answer is: that quality in Bach comes partly from the subject. A mediocre subject produces competent music regardless of the system. This is why subject selection is a prerequisite. The first response to "not Bach enough" is: try a better subject. If a genuinely good subject still produces merely competent music, then there is a deeper architectural gap — probably in character differentiation or motivic saturation — and the response is the same as failure mode 2: back to design.

---

**The process in summary:**

Rule violation → debug the layer that produced it.  
Dull but correct → back to design; add a missing Specification decision.  
Competent but not Bach → try a better subject first; if that fails, back to design.

The loop is always: listen → diagnose → identify the missing *decision* → add it to design → add it to specs → implement it. Never: listen → add a heuristic to the Realisation.

That loop is what the design documents (`docs/Tier2_Architecture/design.md` and the Tier 3 records) exist to support. They are not frozen after the first build — they are the living record of what the system knows how to decide. Every improvement pass adds a decision to the Specification layer, not noise to the Realisation.