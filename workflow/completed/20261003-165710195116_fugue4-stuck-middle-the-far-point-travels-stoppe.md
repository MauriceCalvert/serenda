## 2026-10-03 (16:57) — fugue4 stuck middle: the far point travels -- STOPPED at Bob, not landed (record s/far-point-travel-record)

fugue4, the STUCK MIDDLE (Bob, 6 of 6 reads: "the same bar five times", "neither a sequence nor a modulation, so the
harmony has nowhere to go"): the far point now TRAVELS. Session nvoice-remaining, plan step 2; design + record
output\stuck_middle\design_far_point_travel.md in that worktree.

Root: every development entry was keyed by the journey (`key_at_bar`), so the far area's arrival, pile cells and panel
departure all stood in one key, and the weave walked each from that key's tonic: one block, one level, rotated.

Corpus (canonical.db, the 19 four-voice WTC fugues): close consecutive interior entries sound at the same level 19%
(ours 100%); a key area holds 1 entry 80x, 2 54x, 3+ 46x of 180; consecutive areas move by a fifth 95 of 160. BWV 846
walks Em, Am, D, G, C.

Built (genre flag `far_point_travels`, fugue4 only): `planner.far_point_chain` (keys by fifths through the home key's
diatonic degrees, diminished passed over, never home nor the next station's key, the longer way; out and back to an
area that closes on a cadence in its own key, else on and back) and `planner.far_point_travel` (the far area's later
entries keyed by the chain, a pile stretto keeping the key before it -- the ledger's first pile cells -- the spans
following on an INNER journey: episodes, grid, seam grades; an abutting chain entry `chained`, traced by the imitative
seam pass instead of the W3 refusal; development, cadences, recap and invariants on the journey itself). One critique
round: FATAL (a return arrival at the far key's cadence broke a panel into the cadence's V: a cross-relation) folded as
the out-and-back palindrome; majors folded (stretto cells keep their key, the next station's key avoided, the inner
journey de-duplicated); the weave's level novelty is key-blind (coordinates read level 0 at every station) -- measured
below, not built.

Measured (fugue4 C 1-3, Dm 3-5, harpsichord4_woven, 0 errors each): far areas C 1 Em|Em(str)|Am; C 2 unchanged (its one
later entry is the stretto); C 3 Dm|Dm(str)|Dm(str)|Am|Am; Dm 3 C|C(str)|F|Bb|F; Dm 4 C|C(str)|F; Dm 5 F|F(str)|Bb|Am|Bb --
each back to its area's cadence. Real keys sound (Dm 3 bar 17 Bb with Eb, was the same C block four times). Notes moved
12-27%. Sinfonia C 1, invention Dm 2, trio G 1, duetto D 3: .note/.mid/.human.mid byte-identical to HEAD.

STOPPED at Bob, NOT LANDED (one attempt) -- record branch s/far-point-travel-record 9ab027fdc, do NOT ff. Bob blind,
all three NOT FIT: Dm 3 fault 2 "bar 15 is bar 14 again ... the piece stalls"; C 3 fault 7 "bar 20 is bar 17 again";
Dm 5 fault 7 "bars 16-17: the subject stated twice in a row at the same pitch". The chain's moved entries are named
by none, and no read names a key confusion (C 3: "a sensible key plan"); every other fault inherited (CS1/CS2 a step
apart at every entry, the subject tail's octave plunge, episodes with no floor, cadence voicing). Prediction (stuck
middle not named in 2 of 3) MISSED: a two-bar same-key repeat named in 3 of 3 (was "the same bar five times").
Lesson (record, sec 7): both repeats are the folds' -- a planned pile stretto the weave does not deploy (Dm 3, Dm 5:
no L2w Stretto there) is a plain statement in the arrival's key, so "a stretto keeps its key" made it the arrival
again; and the even palindrome held its turn key (C 3 17/20 Am). The weave's statement coordinate is key-blind (level
0 at every station), so a same-key pair is one block twice: the plan should never ask for one -- key every far-area
entry, let the weave substitute a refused stretto, and end an even count on the far key instead of holding.
