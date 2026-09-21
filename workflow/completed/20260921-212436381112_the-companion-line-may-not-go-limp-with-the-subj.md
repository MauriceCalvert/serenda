## 2026-09-21 (21:24) — The companion line may not go limp with the subject (#0498)

#0498 is CLOSED. The companion line now carries a KEEP-MOVING obligation, built where the
operator ruled it: a construction rule in `counterpoint.cs_build_motion`, applied where
`cs_build_compose` already refuses a draft and draws again. Never a screen over the committed
library, never a wait on #0511.

THE RULE: across a half bar in which the SUBJECT sounds ONE pitch, the companion must sound at
least THREE. PITCHES, not attacks -- a held note and a restruck one are the same stillness, and so
is a two-note alternation. That is the distinction the mined `beat_attacks` table cannot make, and
it is why the draw already never rested against a resting beat and the pair still went limp.

MEASURED ON BACH BEFORE IT WAS DESIGNED (`tools/probe_joint_stall.py`, the countersubject mine's
own 54 windows). In x/4, the 35 movements the construction builds for: over 126 half bars the
subject sounds one pitch through 11, and the companion sounds three or more in 10 of those 11,
never standing still with it (0 of 11; 0 of the 5 whole bars in the corpus).

TWO CONDITIONS THE CORPUS REFUTED -- do not re-propose either:
  * NOT the crotchet beat. Bach's two voices stand still together in 20 of 71 x/4 beats, 33 of 135
    over every metre -- better than one beat in four. "Attack whenever the subject rests", the rule
    the per-beat rhythm draw would naturally carry, has no spine.
  * NOT "the subject slows". Conditioned on the subject sounding at most TWO pitches over an x/4
    half bar, the companion sounds three or more in only 26 of 37.
The grain had to be the HALF BAR and the condition the subject sounding exactly ONE -- which is the
grain Bob named.

A SPAN THE SUBJECT RESTS THROUGH IS NOT A SPAN IT STANDS STILL THROUGH. Generalising the probe's
`!= 1` to `<= 1` silently admitted rests and moved the crotchet census by two spans (135 -> 137,
33 -> 34 joint). That is where the inherited tree's two conflicting docstring figures came from;
the probe now states the rule and both figures agree.

THE REACH, and a wrong model corrected mid-session. `compose_countersubject` has TWO callers, not
one. `cs_build_pairs.constructed_pairs` is the SWEEP -- a compose draws a committed row whose
exposition countersubject is already built, so that half lands only at the next line-frame sweep.
But `inversion_counter._construct` runs AT COMPOSE TIME: the free counter-line an inversion entry
sets against the inverted subject (#0368). That is a companion against a frozen subject exactly as
the exposition's is, so the obligation governs it and it changes pieces today. Predicting
"sweep-only" and booby-trapping the function proved the prediction wrong in one run -- the trap
fired on both invention and duetto.

BLAST RADIUS, over the first 200 rows of each frame the live genres draw: the inversion
counter-line changes on 4 of 200 line-frame rows (the invention's) and 6 of 200 invertible-frame
rows (the duetto's); one of those 200 stops admitting an inversion entry at all. Narrow, because a
refused DRAFT costs only a redraw -- the obligation refuses 52 of 240 drafts against a still-tailed
subject and still builds all 240 lines. No sweep was run, no manifest rewritten, the certified
offset set untouched.

CONFIRMING COMPOSES, READ. Invention and duetto C/1000 are byte-identical before and after. Pinned
to a row that does move (`subject_C_5_31`) the invention's diff is confined to bar 13's companion
voice -- the inversion entry -- and the piece is error-clean.

BOB, TWICE, BLIND. The first read was confounded by my own pin: `subject_C_0_24` has an ambitus of
a MAJOR THIRD with five of seven notes on the tonic, and Bob refused it on the subject -- "fix the
subject, nothing downstream of it can be fixed while it is this". The second, on a normal subject,
is the honest read. Asked where both voices mark time together he answers BAR 34 AND NOWHERE ELSE,
and bar 34 is `device=dominant_prep`, an episode pedal, not an entry. Every entry is clear of the
strict joint stall. On bar 13 -- the one entry this change governs -- he reports turn-taking: the
lower voice holds D3 through beats 1-2.75 while the upper descends B4-A4-G4, and they swap in the
second half. He still refuses the piece, for episodes that keep the cell and drop the tune (bars 8,
22, 24, all Episode rows) and bars 23/25 identical note for note -- #0496, #0439, #0415.

THE RULE'S LIMIT, RECORDED RATHER THAN TUNED. One pitch looser than the rule -- a companion
confined to a three-note wiggle -- and Bob still hears half-bars at 3, 7, 10, 16, 29, 33 as inert.
Three pitches is NECESSARY AND NOT SUFFICIENT. Do not raise `_COMPANION_PITCHES` to chase it: the
corpus picked three, and moving a threshold to make a reported fault go away is the knob-turn this
finding forbade once already. The next lever is the subject and the episode.

THE INHERITED TREE was sound in its measurement and unsound in three ways, all repaired: the two
L028s the pre-commit hook correctly refused (`metre[1] * _HALVES_PER_BAR` -- a denominator times a
bar count, an intermediate that means nothing) are gone by a REAL unit derivation, the bar's own
length halved and read on the construction's grid (`bar_length(metre) / 2 / CELL`), no
justification comment anywhere; `keeps_moving` was IMPORTED BUT NEVER CALLED, so the docstring
promised a refusal the code did not make; and two docstring figures were stale (19 of 240 drafts
is really 52; 24 of 34 and 34 of 137 were the rest-admitting variant).

#0497 verified and gated as landed: 253 targeted tests green, lawcheck exit 0 on every changed
file, validate 489.
