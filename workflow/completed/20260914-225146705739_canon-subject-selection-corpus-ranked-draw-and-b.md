## 2026-09-14 (22:51) — Canon subject SELECTION: corpus-ranked draw, and Bob says the lever is elsewhere

## What was asked

Fix canon subject SELECTION, canonically. The draw was sound in what it GUARANTEED (breathing,
canon_admit, the window gate's check_piece hard faults, the derivation invariant) and blind in what
it SELECTED: it took the FIRST subject that solved. Nothing asked whether a subject makes a good
canon at its preset's (delay, interval, inversion).

## Mechanism re-verified (two corrections to the brief)

- The engine's hard legality is NOT `canon_gate`. `canon_gate.seat_penalty` is the SHIPPED v1
  canon's (`canon_line`). In the engine, `canon_gate` supplies only the soft COST; hard legality is
  `canon_solver._extend` -> `candidate_faults` -> `canon_window.window_faults` = `check_piece` at
  `PAIR_GATE_HARD_KINDS`, plus a consecutive-similar-motion limit the pair gate lacks.
- `canon_contrary_accompanied` is `consort: sinfonia_trio`, a distinct-body consort, so
  `seat_centres` takes the band-midpoint branch, not `_keyboard_centres`. Its planned gap is +11,
  not 0. (My own prediction failed here; recorded.)

Everything else in the brief's VERIFIED MECHANISM block held: the solo short-circuit before
`frame_dirname`, _DRAW_ATTEMPTS 40 / stride 100_003 / _SUBJECT_VOICE_COUNT 2, delay 2 whole notes
against a 2-bar subject so the admit gate's clash half cannot fire, octave-quantised seats.

## The corpus measurement (new tool)

`tools/mine_canon_register.py` -> `data/mined/_corpus/canon_register.yaml`. Population: the canon
movements of canonical.db with 2 or 3 actuators. The canonic pair is DETECTED from the notes -- a
strict time lag, scored SYMMETRICALLY over both voices' onsets -- never assumed from actuator
ordinal. 19 of 23 detect; every detection agrees with its movement title, compound intervals
included (alla Decima -> +15/+16, alla Duodecima -> +19/+18, alla Nona -> +14/+13, every
in Contrario Motu classified as a mirror axis). The symmetric denominator was a mid-run fix: onset
match alone let a sparse 24-note voice, halved in time, read 1.00 against a dense leader. Two
spurious rows dropped; two others (1087/6, 1087/8) then found their REAL partner.

Three results:

1. DIRECT canons: the realised median gap IS the canonic interval. Residue min -2 / max +2 /
   mean 0.82 over eleven canons from the unison to the twelfth. `_keyboard_centres` already plans
   exactly this. The target was right and is unchanged.
2. INVERTED canons: there is NO target. gap = axis - 2*median(leader), so a PITCH sets the
   register; Bach's eight scatter across 27 semitones. Recorded as `target: none`. This KILLED the
   obvious criterion ("pick the subject whose realised gap matches the plan") for half the presets.
3. What Bach's canon subjects have that composed ones lack: their median LEAVES their opening.
   Bach zero_share 0.067 (one of fifteen), spread -7..+7, mean |offset| 2.9. The composed draw over
   475 breathing survivors: zero_share 0.482, mean 1.68. Nearly half our canon subjects hover on
   their first note.

## As built

`canon/canon_select.py` (41 SLOC, pure, reads the bands live). `draw_engine_pair` splits into
`_admitted` (the unchanged filters, still tracing every refusal) and a RANKED solve loop.
`rank_key` is two booleans and NO weights -- the corpus gives two bands and no exchange rate, so a
weighted sum would be an invented number wearing a measurement's clothes. `image_seats` lifted out
of `build_ctx` as the one seat definition the solve context, canon_admit's screen and the ranking
all read (L017). 11 new fixtures, every predicate shipping the input it must reject.

ADDITIVE: every candidate the old draw tried is still tried, no gate relaxed, no note moved, no
seat changed; the answer is still the first subject that SOLVES. Only the ORDER changes. Ranking is
stable, so canon_engine C/1000 is BYTE-IDENTICAL to the base tip (.note and .mid). Over 4 keys x 13
seeds, 25 change and 27 are byte-identical; every change replaces a smed==0 subject, and two are
the direct-gap guard firing on a pair whose seats had split an octave.

## E010 and the Bob -> Chaz checkpoint

Eight pieces at C/1010 (four audition genres x master/branch): 0 ERRORS on all eight. Warnings
A vs B: canon_engine 7/5, third 4/4, fifth 2/10, contrary 2/2. The fifth's jump is `parallel_perfect`
and `exposed_second` between the canon LEADER (voice 1) and the composed FREE BASS (voice 2) --
and the same kind pre-exists on master (canon_engine A carries 3 parallel_perfect at this very
seed), so it is not a fault class this change introduced.

BOB, on both sides, blind, independently: NOT FIT TO AUDITION. And he praises the subject in both
("the best thing in the file"; "the only stretch with a personality"). Every fault he names is
architectural and identical either side:

- no chromaticism at all (159/175 white notes) -- `key_plan: single` + the inferred grid kept in
  the home key, the 2026-09-05 scope ruling that DROPPED harmonic travel;
- the texture opens all at once -- VERIFIED: track 1 enters bar 1, and the delayed image (track 0)
  AND the free bass (track 2) both enter at bar 3, on both pieces;
- the close reads bolted on, with the lead changing hands at the bar line -- `close: appended`;
- the bass circles with no direction -- the bass register trajectory, also dropped 2026-09-05;
- unison/octave collapses -- `canon_gate.soft_counts` COUNTS unisons as a cost term, never forbids.

CHAZ: not one of Bob's faults lies in the subject draw. Four of five are consequences of the
2026-09-05 scope ruling or of the appended close. Selection is now correct and no longer blind --
and the checkpoint's own verdict is that subject selection is NOT the binding constraint on canon
quality. That is the useful result, and it is the operator's to act on.

## Findings filed

- #0364 the canon RHYTHM mine assumes the canonic pair is actuator ordinals 1-2; the detector shows
  it is not (1087/8's pair is ordinals 3 and 1 at perfect match, so ordinal 2 is not canonic at
  all). That table is LIVE data every canon subject is drawn from; re-mining moves every canon, so
  it is its own ear-gated session.
- #0365 the seat is chosen from the 2-bar subject and applied to the 8-bar solved dux.

## Outstanding, not fixed here

- `annotation.vocab._VOICE_FULL` is `{0: soprano, 1: bass}` -- a TWO-voice table the piece
  checker's fault renderer applies to N-voice output, so "bass and voice 2" on a 3-voice canon
  means voices 1 and 2 and the real bass is called "voice 2". Actively misleading in fault reports.
- `tools/dcp_frames.yaml` is dirty in the MAIN CHECKOUT on the falsified #0363 premise ("a 3/4
  canon has nothing to draw" -- canons read no library). Operator's tree; untouched.
