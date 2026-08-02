## 2026-08-02 (16:47) — Integration: second id collision renumbered to 0263/0264, and the two plans reconciled

Integration close-out. master had advanced TWICE during this branch's life -- 58beda9a (catalogue
genre) and 2db1ef1c (the analysis-pipeline stock-take) -- so the branch took master in, its
finding ids collided a second time and were renumbered, and the two plan documents were
reconciled before the fast-forward.

FINDING IDS, SECOND COLLISION
2db1ef1c minted #0255-#0262. This branch's two findings had already been renumbered once
(0251/0252 -> 0255/0256) and collided again. They are now:
  #0263  the register gap is the HARMONIC PLAN's root motion, not the figure's anchor
  #0264  the figure seat picks its octave without looking at the other hand
File, `id:` field and every cross-reference chased (#0207, #0229, #0244, the campaign doc, the
todo entry). validate.py OK on 257 findings. The earlier two log entries name the older numbers;
log entries are not hand-edited, so this one carries the mapping:
  0251 -> 0255 -> 0263,  0252 -> 0256 -> 0264.

THE TWO PLANS ARE RECONCILED, NOT COMPETING
`analysis_pipeline_completion.md` (s/analysis-pipeline) is the work list for completing the
harness and settling the corpus. `harmonic_grammar_campaign.md` (this branch) is its CONSUMER:
it waits on that plan's Stage 0 and needs the cadence, key-area and function layers that plan
repairs. Each now names the other -- the campaign's header states the prerequisite, and the
pipeline plan gains a "what consumes this plan" section. Neither supersedes the other.

AND THE TWO AUDITS AGREE, FROM OPPOSITE ENDS
This branch measured the corpus STORE: tKeyArea confidence maxes at 0.4 with 78% at <=0.1;
tHarmony.function is 23.7% "other"; tCadence is usable but found confident cadences in only 29 of
49 preludes. The parallel audit measured the READER: #0258 -- 359,829 rows of Tier-1/Tier-2 fact
about 77 movements, of which the engine reads ONE; #0255 -- 1,178 of 1,230 movements carry a
catalogue-authority key and every one reaches the agent as "?" under "the inferred key is NOISE";
#0257 -- the cadence flag fires on 56% of windows and 25x more often in 3/2 than 3/8. Same wound,
two ends. That agreement is recorded in the campaign's section 2.2, because two independent routes
to one conclusion is the strongest evidence either produces -- and it is why "wait for the
pipeline" is a measurement rather than caution.

INTEGRATED
The register trajectory (#0229), the L025 deletion of _thread_bar_octave, octave_seats, 13 new
checks, the four finding updates, #0263/#0264 and the campaign document all go to master on the
operator's instruction ("merge, ff, prune"), overriding this session's own recommendation to hold
the ff until the harmonic rework re-measures the trajectory. That recommendation stands on the
record in the campaign document (Step 5) and in #0229; the operator's call is the operator's.
