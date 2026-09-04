## 2026-09-04 (12:53) — Span schedule built — the canon dux limit cycle is broken

Session `s/canon-repeat`, second half. Operator ruled on the 11.7 diagnosis: BUILD THE UNBUILT SPEC
ONLY; the journey stays parked. Done. canon_engine.md section 11.8 is the as-built record.

BUILT (all four were specified and never written):
 - Tier4 section 7 `span_schedule` -> new `canon/canon_span_plan.py`. Each span draws a cell FAMILY
   (head/tail/cs) and a length; `SpanSlot.family` carries it. The engine's ONE RNG use (A005),
   salted off the brief seed so draw and render tile identically.
 - Real soft counts -> `canon_gate.soft_counts` (the shipped `_clashes` generalised over all fixed
   voices, plus unisons). They were hardcoded 0 at the only call site, so w_clash = 1.0, the LARGEST
   weight, multiplied zero and ordered nothing.
 - Countersubject cells -> `canon_engine.countersubject_lines` feeds CS1/CS2 as `extras`. The
   parameter existed; nothing ever passed it, so every cell sliced one line.
 - Link notes -> `canon_span_domain.linked`, one note a diatonic step from the cell's last.
 - `is_head` -> `in_family`: the same fidelity term read against the span's drawn family, i.e. made
   position-dependent. That is the mechanism that breaks the cycle.
New modules: `canon_span_plan.py`, `canon_span_domain.py`. Solver walks spans (`span_at`).

ONE DESIGN CORRECTION, forced by measurement (way_of_working: two surprises = stop and re-analyse).
Section 4.2 reads as one cell per span, exactly filling it. Built that way it DOES NOT TERMINATE:
feasibility depends on the vocabulary being duration-DENSE. Real 19-note audition subject (171
cells): 16-bar body in 21 nodes, zero backtracking. Toy 8-note all-quarter line (28 cells): clean
branching factor 1.9 over 16 spans, minutes without finishing. The equality buys no music -- the
family preference works the same over a region -- and costs feasibility. So a span is a REGION: one
or more cells, the last optionally link-padded. Recorded in `canon_span_plan.span_at`.
node_budget re-scaled 50000 -> 2000: a span node does ~100x a Stage-2 node's work (~100 ms vs ~1
ms) and the budget bounds an honest refusal, which must stay seconds (the draw retries 40x).

MEASURED, canon_third_accompanied C/1000 dux, before -> after (real Bach for scale):
  repeated-8-note-figure coverage   85.1% -> 11.7%   (AoF 0-6%, Goldberg 27 25%)
  longest verbatim self-repeat      31 -> 10 notes   (Bach 1-12)
  most-repeated figure recurs       13x -> 2x        (Bach 2-3)
  repeated figures                  23 -> 3
canon_third (bare): composed BODY alone 52.0% -> 0.0%; body longest same-pitch run 1.
Scores: smoothness 0.575->0.729, stepwise 0.48->0.70, harmonic quality 0.516->0.679, key
correlation 0.795->0.900, mean interval 2.76->2.37 st.
Struck 2nds/9ths dux-vs-bass 30 -> 9. Pair-saturated bars (all 7 degrees) 13/16 -> 9/16.
ZERO ERRORS on every engine canon at C/1000 (octave, third, fifth, contrary, all three
accompanied); none refuses. 84 nodes vs 87 -- guided, not enlarged. Two independent composes are
BYTE-IDENTICAL (the planner RNG never reaches the surface, A005).
No canon is byte-identical to master: every body is re-composed, which is the point.

BOB (blind, on the rebuilt piece): does NOT report the repetition -- the opening complaint is gone
from his hearing. Verdict still "not fit", on: no journey (parked by ruling), no rests/long notes
(section 11.5, unchanged), a bass that pumps (the journey work), a close that falls over (the
3-voice sibling of #0352), and -- the flip side of this fix -- "the idea disappears after bar 7",
i.e. no motivic RETURN. Neither rut nor sequence is not sequence; a Fortspinnung operator on the
schedule is the remaining section 8 work.
His DECISIVE new claim, verified: the strict pair alone sounds all 7 scale degrees in 9 of 16 body
bars (13/16 before). A free bass cannot tonicise under a pair already sounding the whole key -- so
the briefed "give the free bass an itinerary" plan is arithmetically blocked until the pair's
per-bar degree content is thinned. Recorded in #0349; it changes that finding's next step.

FILED, both pre-existing, neither caused nor cured here:
 - #0352 the 2-voice appended close hammers the final tonic as 28 32nd-note attacks of one pitch
   (canon_third bars 17-18), byte-identical before and after, invisible to every checker (a
   period-1 loop is exempt as a pedal).
 - #0351 the repetition gate flags 10 of 1221 real Bach openings, every one a ground bass or
   continuo ostinato -- surfaced by repointing `repetition_test`'s Bach fixture, which had pointed
   at the andante tree deleted in 22d8c337 and could never pass.

GATE: 21 canon_solver tests (new fixtures incl. two refusals span_schedule must make and the check
that a span's drawn family changes which cell is cheapest), 137 passed / 1 skipped across the canon
+ repetition files, lawcheck clean, module SLOC measured directly (all under 80; domain_canon now
79/80 -- tight for the next edit). Docs: canon_engine.md 11.7/11.8 + pointers at 4.3/8/11.1/11.3,
Tier4 sections 6/7/9, canon/_readme.md. Awaiting operator approval to commit.
