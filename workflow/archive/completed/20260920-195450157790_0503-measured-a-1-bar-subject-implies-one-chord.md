## 2026-09-20 (19:54) — 0503 measured -- a 1-bar subject implies ONE chord by construction, and that is why it strettos

#0503 asked, as step 2, "how many rows carry a subject confined to one triad, and what is their
stretto quality relative to the rest?" The library answers it out of its own data, and the answer
is not a ranking result.

Every committed row records its implied harmony in `harmonic_skeleton`, and its LENGTH is fixed by
the frame: one bar at `bar` harmonic rhythm is ONE chord, by construction.

  4-4_1bar_bar_2v        533 rows   1 chord  for all 533   126 with a stretto (24%)  mean q 0.903
  4-4_1bar_bar_2v_line   513 rows   1 chord  for all 513    27 with a stretto ( 5%)  mean q 0.927
  4-4_1bar_bar_3v        417 rows   1 chord  for all 417    92 with a stretto (22%)  mean q 0.894
  4-4_2bar_bar_2v        500 rows   2 chords for all 500     3 with a stretto (0.6%) mean q 0.760
  4-4_2bar_bar_2v_line   500 rows   2 chords for all 500     0
  4-4_2bar_bar_3v        199 rows   2 chords for all 199     2 with a stretto ( 1%)  mean q 0.700

SO THERE IS NOTHING TO SCREEN FOR. Bob's "a stretto subject needs successive notes that imply
DIFFERENT harmonies" cannot be satisfied by any row of a 1-bar frame: the frame gives one bar and
the harmonic rhythm gives that bar one chord. A screen over rows, a re-ranking, and a constraint on
the subject composer are equally powerless inside these frames -- they can only reorder rows that
all share the property. The finding's own third option ("a constraint on the subject COMPOSER") is
therefore also ruled out at this frame shape.

And the anti-correlation it predicted is there, at FRAME granularity: the 1-bar frames certify
strettos 24 to 40 times more often and at markedly higher quality. That is the consonance test doing
exactly what Bob described -- a subject confined to one triad is trivially consonant against a
delayed copy of itself.

IT ALSO EXPLAINS #0497'S DEAD END, which I have written into that finding too. #0497 measured "no
2-bar subject in any committed frame reaches tour_de_force" and read it as sweep depth. It is not:
both rungs require a viable stretto, and a 2-bar subject almost never certifies one -- 5 certified
offsets across 1,199 two-bar rows. Sweeping those frames deeper will not populate them.

WHAT IT POINTS AT. A frame whose harmonic rhythm is FINER than its bar. `subject_dcp_frame.
frame_dirname`'s own docstring example is `4-4_2bar_half_bar_2v`, so the shape is supported and has
simply never been swept -- every committed frame is `bar`. A 1-bar subject at half-bar harmonic
rhythm would carry two chords in the length that certifies strettos freely: the shortness that makes
the device fire and the harmonic motion that makes it audible, which is the combination the engine
has never had.

That is a sweep and a ruling, the same fork #0496 and #0497 already put to him, but now narrowed to
one concrete experiment: sweep `4-4_1bar_half_bar_2v` and count how many rows certify a stretto at
what quality. If the count survives, the whole cluster has its answer; if it collapses, the
anti-correlation is intrinsic and the genre must choose between a device that fires and a subject
that moves. No number here is a target -- the qualities are quoted to show what the certifier
rewards, not a dial to turn.
