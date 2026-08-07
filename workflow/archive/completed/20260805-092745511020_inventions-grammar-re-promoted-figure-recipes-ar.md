## 2026-08-05 (09:27) — Inventions grammar re-promoted; figure recipes are per SLICE; audition REJECTED on pre-existing faults

Continued the invention-grammar work from the 2026-08-04 full-depth mine. Three things
landed; the audition gate did not.

PROMOTED the fresh mine. data/grammars/device_schedule/inventions.yaml is re-copied from
data/mined/inventions/grammars/ -- only the derivation stamps and the member piece_ids
differ (the corpus rebuild renumbered them: 1362->1348 and so on). span_bars, the walk and
the transitions are unchanged, so no composed length or device order moves.

FIGURE RECIPES ARE NOW PER SLICE, and the precedent did argue yes. The decisive fact is
that the committed data/grammars/device_schedule/figure_recipes.yaml is not an authored
default at all -- it is a MINE OF ANOTHER SLICE (the wtc_prelude workset). Letting it
currency-condition an invention is the deleted five-way classifier's collision moved into a
third column. So a slice that has been figure-mined states its own `figures:` span in its
own grammar file and that overlay wins ENTIRE (not per figure -- mixing two slices'
measurements inside one piece is the same collision at finer grain); a slice that states
none keeps the shared file and is byte-identical. inventions states one; every prelude
slice does not. Resolution is device_schedule_vm_route._overlay_path, cached per resolved
path. grammar_load gained a top-level key whitelist so a misspelled `figures:` cannot be
silently absorbed -- that would read as "this slice has none" and serve another slice's
mine in its place. Two must-reject fixtures cover it.

A PRODUCER BUG, fixed at source. The fresh mine would not have loaded: figure_measure.pct
emitted explicit zero weights (F.arpeggio 32:0, F.scale 32:0, V.neighbour 64:0) and
realize_dist.Dist asserts every weight in 1..100. A zero claims a vocabulary member the
realizer can never pick while stating the observed category never happens; both are false,
and the honest form is absence. pct now drops them (the sum is unaffected). The mine was
re-run from the committed detected_raw.json + decorated/ -- deterministic, no corpus
needed -- and reproduces every count exactly, with only the three zero bins gone.

CADENCE FOLD, deliberately partial. One-cadence-per-piece is corroborated and sharpened in
the genre YAML: 18 cadences over 15 pieces, 15 of them finals, and of the three deviants
two sit inside the terminal close-group (BWV 781 deceptive at 94% of span, BWV 774 plagal
at 93%), leaving BWV 772's half-close at 82% as the ONLY genuinely interior cadence in the
slice. The any-audible-type half is NOT encoded. The ruling stands and BWV 777 does close
IAC, but the 14:1 ratio is a cadence-TYPE classification read off the pre-rebuild harmony
column -- the one thing the campaign prompt says not to build on until rows A2/A4/A8 are
re-run. Two things are worth carrying forward: the realisation side is ready
(cadence_render_pipeline substitutes the soprano to the mediant for an IAC), and what is
missing is a final-landing IAC gesture, since IAC's menu carries no requires_final
candidate and an IAC final would wear an interior one.

AUDITION: REJECTED, and not by this change. Composed C/1000 (28 bars), Am/1001 (36),
G/1002 (44) -- all 0 errors, 0 warnings, all inside the corpus band 21-62. Bob, blind on
the .note files, returned fit_to_audition FALSE on all three. Chaz verified through the
routing seam that the change is DARK on the legacy render path those pieces came from
(caused_by_this_change: []), so nothing was delivered to downloads and nothing was patched
in response -- fixing any of it here would have been whack-a-mole on a surface this change
never touched.

What Bob heard, and what owns it: zero accidentals in 778 notes of G-1002 (the diatonic-only
root alphabet, campaign 1.1/4); 12 of 44 bars verbatim duplicates in both voices with the
checker at 0 errors (corroborates the standing scattered-reprise gap); no countersubject,
the idle voice a two-pitch alternation; a minor v to i close in Am with no leading tone.
Chaz's root causes are recorded in campaign 8 as items 4-9 -- no findings filed, per the
standing ruling. Item 4 is the one to read first: the single body-level chromaticism
producer is skipped for spun_dialogue, which is D.trade, which is this slice's GROUND
device at 95.5% -- and the veto that skip exists to avoid is already written and
deliberately unread (SecondVoiceRequest.raised_pcs). That is the cheap half of the
chromaticism pair. Item 5 is the verbatim-duplicate root: a realised bar has no
bar-position term, so equal (cell, lead_role, chord) triples emit identical bars.

TESTS at the gate: 41 passed (overlay, pct, walk, recipe-load, span_bars) then 67 passed,
1 skipped (model, length-target, recipes, roundtrip, plan-tree, mining phases, register
trajectory). validate.py: OK, 268 findings valid.
