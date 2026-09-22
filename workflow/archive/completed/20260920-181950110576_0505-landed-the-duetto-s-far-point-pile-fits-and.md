## 2026-09-20 (18:19) — 0505 landed -- the duetto's far-point pile fits, and the other half is 0499's

The duetto refused 16 of 40 seeds. It now refuses 8, and the whole of S1 -- the far-point
pile against its block, 10 of the 16 -- is gone. Every one of the 24 seeds that composed
before composes to the same bars, notes, errors and warnings; six further pieces across
invention, sinfonia and canon are byte-identical `.note` files.

WHAT THE MEASUREMENT DECIDED. Over all ten refusing seeds the exhibition ledger owed TWO
pile entries -- `pile_floor() == 2` every time -- while the corpus draw wanted three or
four. So the refusal was almost never about a combination the exhibition owes; it was a
flavour draw refusing to fit a block nobody had sized for it. That split the fix in two,
because the two numbers do not have the same authority:

  * the FLOOR is owed, so the walk is drawn until a block can seat it. `pile_seats` is a
    fourth condition on the conditioned draw, beside the ground block, the exchange panels
    and the per-block minimum. Nothing had ever tested the pile: the walk was accepted and
    the pile then discovered whether the block that happened to land on the far point could
    hold it, which on a five-key journey is three or four bars.
  * the SURPLUS above the floor is flavour, so it takes the room it is given.
    `draw_pile_size` gains a ceiling beside its floor. That drops no certified combination,
    which is the only thing the assert forbids trimming -- and the assert's message now says
    so, since by the time it can fire every entry left IS one the exhibition owes.

Am/1009 and Dm/1009 show both halves at once: their far-point block was three bars and could
not seat even the floor, so no clamp could help; the fourth condition rejected five walks and
the sixth opened the far point on a nine-bar ground block.

S2 -- the message-less `assert start < end` -- has its message: the guard moved up into
`_build_rep_frame`, which owns the window, and names the rep, the episode's bounds, the
statement span and both schedules. The operator no longer gets `FAILED: AssertionError`.

S2'S UPSTREAM FIX IS NOT MINE, AND I PROVED IT THE HARD WAY. The planner counts statements
by the raw span; the renderer advances by what each rep's PATH realised -- the certified
exchange and arpeggio by one span whatever the transform, the generic path by two under an
augment. I solved the count against the planner's own forecast, swept it, and REVERTED it:
it takes the 40-seed sweep to 12 produced / 28 refused, because the forecast drops statements
the renderer would have fitted. That negative result, the path table and the two candidate
designs are now written into #0499, which owns the disagreement. Both remaining refusal
classes are that one root.

BOB, BLIND, ON Am/1009 -- a piece that exists only because of this change: NOT FIT TO
AUDITION, and his reason is not this change. "The subject does not move, and everything the
piece knows how to do depends on it moving": `prize_Am_23_29` repeats five of its seven
attacks, so the bar-30 mirror stretto yields four sonorities in a whole bar and the bar-45
stretto six, four of them the same chord. That is #0497's screen and #0503's single-triad
trap, verbatim and independently. He credits the craft -- octave inversion at bar 24, a real
tonal scheme, both stretti correctly executed -- and refuses the material. So this change
removes a refusal; it does not make the duetto good, and nothing here should be read as
saying it does.

One observation carried, not filed: at bar 2 the upper voice sounds D#6 against a held G4
in the lower (and C#6 over the same G a sixteenth earlier) -- the raised fourth of E against
the flat seventh of A minor, vertically. The checker passes the piece at 0 errors. One piece
is not a class, and this session did not cause it; it is here for whoever takes #0497's
screen work, since that is the same piece.

Architecture (Chaz's half, held separately from Bob's): the one structural fault this work
surfaced is the ruler split above -- two modules measuring a statement in different units
with nothing reconciling them -- and it is filed where it belongs rather than patched here.
