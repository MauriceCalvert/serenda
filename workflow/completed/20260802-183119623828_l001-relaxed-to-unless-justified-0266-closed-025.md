## 2026-08-02 (18:31) — L001 relaxed to 'unless justified'; #0266 closed; #0252 ruled

Two operator rulings landed, and the finding one of them unblocked.

L001 -- "TRY BLOCKS ARE FORBIDDEN UNLESS JUSTIFIED". The law read "Try blocks
forbidden", full stop, while CLAUDE.md had always said "unless absolutely
necessary". The two never agreed; the operator settled the wording on
"justified" (first ruling "absolutely necessary", then refined).

Necessity is a judgement no checker can make, so E007's split governs the
enforcement. The checker keeps the falsifiable half -- an UNJUSTIFIED try is
rejected -- and a justified one carries its reason as a trailing
`# lawcheck: L001 <reason>` on its own `try:` line: one exemption bound to one
block, where a reviewer and grep both find it. A bare marker with no reason is
STILL rejected, because a silent bypass is the one thing the relaxation must not
become. Whether a justification holds is a named review-gate.

The change is purely PERMISSIVE: a sweep of the governed tree counts the same 26
unjustified try blocks before and after, since none carry markers. Nothing went
newly red. Those 26 remain latent -- lawcheck inspects changed files only, which
is exactly how validate.py sat quietly red for as long as nobody edited it.

Three new L001 fixtures: the real graphlib case accepted, a bare marker
rejected, and a marker proven not to leak to the next unmarked block. CLAUDE.md
updated in the same commit, since leaving its older wording would put the
project guide and Tier-1 in disagreement.

#0266 CLOSED -- it existed only because L001 admitted no exception. validate.py
is now lawcheck-clean: the graphlib block carries its justification (graphlib
reports a cycle ONLY by raising CycleError), and the three prints became
sys.stdout.write per cleanup.py's existing "(L016: not print)" precedent.
broken_finding_links() is wired into validate.py:main, so a dead finding link
now fails the commit that introduces it, and the "run it by hand" instructions
are gone from cleanup.py and workflow/README.md.

The E007 gap #0266 flagged is closed too: _cycle_errors had guarded the queue
with NO test that ever built a cycle. Five fixtures added -- two- and
three-finding rings, a self-blocker, the no-op direction, and a blocker outside
the set (referential integrity's job, not the cycle check's, and it must not
crash there). Option 2 from the finding, dropping graphlib for a hand-rolled
peel, was NOT taken: attractive only while L001 admitted no exception, and it
would have replaced working code with a broader report for no gain.

#0252 RULED -- RULE 2, WORK-GENRE INHERITANCE. A file planning exactly one
movement, where the catalogue divides the work into no movements, takes the
work's genre unless that genre is a container. No new catalogue records.

This was the single operator decision blocking pipeline Stage 0, and Stage 0 is
the only gate on the harmonic grammar campaign. What decided it:

  * Rule 1's extra reach was ILLUSORY. Rule 2 misses 41 of 230 -- but 20 are
    containers, which rule 1 must refuse too, and 21 have no work genre, so rule
    1 reaches them only by authoring a genre that does not exist. Authoring the
    WORK genre instead lets rule 2 carry it: one edit, not two.
  * L017 decided the tie. Rule 1's 227 records "assert nothing the work genre
    does not already say" -- duplicating a fact. Rule 2 propagates it.
  * The rule already existed one layer up: interpret_occasion.occasion falls back
    to the work genre where it is not a container. Rule 2 moves a ruled behaviour
    to the addressable column; rule 1 would build a parallel mechanism beside it.

The accepted risk is recorded beside the ruling: rule 2's safety is a DENYLIST
(_CONTAINERS) where rule 1's would have been an allowlist, so **#0261 must land
BEFORE it** or its 88 silent mislabels become a `--genre prelude` slice
containing fugues. Ruling only, no code -- the implementation is Stage 0 work on
s/analysis-pipeline, which has just committed Stage 1 (#0255-#0259) and has
touched neither this finding nor file_plan.

Tests: 67 passed (lawcheck 58, finding-links 4, validate cycles 5).
