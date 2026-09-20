## 2026-09-20 (11:07) — EAR APPROVED and PUBLISHED: the invention on a developable subject, slot 004

Operator, on `invention C/1000` pinned to `prize_C_67_2641`: **"lovely"**. Published as
`publish/004_Invention_C_Major_Harpsichord` (8 files, notes byte-identical to the audition, 0
errors, 2 warnings). First invention ever published.

WHAT MADE IT DIFFERENT. Nothing in the engine: the SUBJECT. Blind Bob had refused two builds of
invention C/1000 in a row, and on the second named the root -- the subject is welded to its
countersubject as a two-bar block the piece can only transpose and stamp, never in stretto,
fragmented once in 37 bars (#0496). Asked to choose a more appropriate subject, two defects turned
up, both measured (#0497):

1. **The invention's best subjects are unreachable by any draw.** `_select_row` draws from
   `manifest["subjects"]`; a PINNED stem searches `prizes + subjects`. In the invention's own frame
   (`4-4_1bar_bar_2v_line`) **12 of the 13 prizes are absent from `subjects`**. The invertible frame
   promoted consistently (all 33 of its prizes are drawable), so this is the line frame's promotion.
   Counted through `_meets_intricacy` over DRAWABLE rows: the 1-bar line frame has 6 major / 3 minor
   at `tour_de_force` and 0 major grails; **no committed 2-bar frame has a single grail** -- so a
   2-bar invention cannot develop its subject whatever it draws, which is why Bob's inert piece was
   inert. That is W7's sweep.

2. **The prize RANKING is blind to whether the development can be HEARD.** I first pinned
   `prize_C_10_555`, the top-ranked C prize. Bob confirmed the toolkit fires -- "bar 13 states the
   subject genuinely inverted, with a free line above it ... bar 33 overlaps the subject with itself
   ... double counterpoint at the octave, properly done. That is a real toolkit and I will not
   pretend otherwise" -- and then refused the subject: "four notes of shape plus two beats of a
   restruck unison; half of it is padding, and the padded half is undevelopable ... the device fires
   and produces no audible counterpoint." Measured over the thirteen prizes, **that row has the
   WORST trailing non-moving run of all of them (0.62 against a best of 0.12)**. Not bad luck: the
   rungs score certified CAPABILITY, and a static tail makes a stretto EASIER to certify because a
   pedal is consonant against anything. The ranking rewards the property that makes the device
   inaudible.

`prize_C_67_2641` (`scale(0, 1, 2)+seq(x2)+leap_fill+close(1/4)` -- it never lands on a hold,
static tail 0.25) composes 37 bars, 0 errors, 2 warnings, and exhibits
`[inversion@None bar 13, stretto@1/2 bar 33]`. Selected on Bob's own criterion -- a subject whose
last half does not stop moving -- without a third blind round, since the criterion is measurable.

Also in this arc and already landed: #0490's carried interior arrivals (the invention left the
continuous class; `comma_corrente`/`cantizans`/`puntata`, no gesture repeating while one is fresh)
and their RELEASE -- both voices give the bar's tail back so the arrival breathes, which Bob
credited: "the eighth of silence after them is the only air in the piece".

Worktrees `fingerprints-s2`, `interior-arrival`, `register-authority` pruned after the ff.
Master = maurice = `443bf29c`.

STILL OPEN AND UNCHANGED: #0466 (the register seats by fault count, not by the plan -- the entry
grid's 36 candidates are 1-4 real choices), #0489, #0490 item 3, #0492 (solo_line reds, not ours),
#0496, #0497.
