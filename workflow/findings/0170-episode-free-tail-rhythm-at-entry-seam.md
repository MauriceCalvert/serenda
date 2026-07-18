---
id: 170
slug: episode-free-tail-rhythm-at-entry-seam
severity: low
scope: src/episode/render_free_tail_voices.py, src/episode/episode_renderer.py
rules: [D012]
blocked_by: []
disposition: open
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
