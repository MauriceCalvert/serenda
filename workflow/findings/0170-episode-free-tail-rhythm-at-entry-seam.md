---
id: 170
slug: episode-free-tail-rhythm-at-entry-seam
severity: low
scope: src/entry/entry_renderer_treatments.py
rules: [D012]
blocked_by: []
disposition: implemented
---

# Episode free-tail rhythm stumbles into the following entry seam

Operator ear (2026-07-18, invention C 42): "the rhythm is faulty end of bar 21 beginning of
bar 22" -- a rhythmic stumble across the episode -> stretto-entry seam.

## Root cause
The episode (bars 20-21) fills its remainder with a "directed free tail". At bar 21 the tail
ends with a rushed 32nd figure right at the barline (bass D4->A4 at beat 4.5/4.75, itself up in
the F3-F4 exchange smear -- see [[episode-voice-exchange-smear-in-hand-overlap]]). The bar-22
stretto subject then enters on its characteristic beat-1.25 anacrusis, so bar 22's DOWNBEAT is
silent and no voice covers beat 1 (the follower enters 3/4 later). The rushed tail + silent
downbeat + bare anacrusis reads as a rhythmic hiccup at the seam. Mid-piece entries do not show
this because the other (already-sounding) voice covers the downbeat; a post-episode stretto
entry has no such cover.

## Repro
```
compose --genre invention --home-key C --seed 42   # bars 21 (free tail) -> 22 (Dm stretto)
```
Bar 21 t1: D4 dur 1/16 @beat4.5, A4 dur 1/16 @beat4.75; bar 22: rest on beat 1, subject enters
t1 @beat1.25.

## Resolution path
Shape the free tail so it leads INTO the entry rather than rushing at the barline -- e.g. land a
sustained pickup on/over the entry-bar downbeat so beat 1 is covered, or damp the tail's
terminal figure density at an entry seam. Related to the episode-seam machinery
(`reseat_rep_seams` handles register continuity but not the terminal rhythm). Tackle alongside
[[episode-voice-exchange-smear-in-hand-overlap]] in the episode follow-up.

## Resolution
The corpus overturned both proposed paths (Bach two-part inventions, `gestures/corpus/bach.db`,
22 entries): the finishing hand RUSHES 16ths into the barline (idiomatic -- not to be damped),
and beat 1 of an off-beat entry ALWAYS carries a FRESH struck onset (0/22 bare, 0/22 tied over the
barline). R016 also forbids the episode from placing a note in the next section's bar, so the free
tail cannot cover the entry-bar downbeat. The fix is therefore ENTRY-side, not the free-tail
machinery originally scoped: in `entry_renderer_treatments._emit_stretto` the LEAD now takes NO
entrance breath -- it strikes beat 1 -- while the imitating voice keeps its breath at the delayed
entry. A statement/inversion entry already covers beat 1 with its free-flowing counter-subject;
only a stretto (subject in BOTH voices) left the downbeat bare.

The finding's seed-42 repro is stale: the subject stretto-delay criterion (@6f1953a) turned seed
42's bar-22 entry into an inversion (beat 1 already covered). The fault reproduces on seed 1000
(post-episode strettos at bars 22 & 29, first note at beat 1.5 = bare downbeat); after the fix
both land a fresh onset on beat 1.0, with the piece's fault set byte-identical. Falsifiable test:
`tests/entry_renderer_test.py::check_stretto_lead_strikes_the_downbeat`.
