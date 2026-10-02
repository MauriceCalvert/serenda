## 2026-10-02 (11:31) — A3b.2 stopped at Bob: solved co-run cured A3b.1's vertical faults; weak-onset clashes and mirror refit remain (A3b.3 = design session)

---

# A3b.2 -- STOPPED AT BOB (2026-10-02 ~13:30, lane A session 2e239f0f, under his /goal delegation)

**Verdict: A3b.2 does not land either.** It cured every high-confidence fault A3b.1 introduced. Bob still names
introduced faults on co-run bars in four of five pieces, all lower in confidence, so the change ends by the rule. The
build stays on `s/nvoice-parts` (`7ddeb1bb1`, over master `1f97f0e11`), gated to Bob:
- tests 1633 pass, lawcheck and M008 clean;
- Q1 `D:\q1\a3b2_before` / `a3b2_after`: exactly the 12 registered `.note` move; every other spun piece is
  byte-identical (the LineProfile restatement proved); every moved bar inside revision 4.2's list; E010 0;
- metric parallels in the panels: 0.

## What A3b.2 cured (Bob's A3b.1 faults, now unnamed)
| site | before | after |
|---|---|---|
| Eb_23 b20 and b22 | parallel major sevenths, beat 1 | C5 over G#3, then G5 over G3 |
| C_9 b13-14 | tritone leaps onto sevenths | gone |
| Bb_1 b23 | "four of six semiquavers dissonant" | Bob: "no parallel fifths or octaves anywhere, checking every semiquaver" |
| Eb_7 b24 | "two chords at once, a grind" | unnamed; Eb_7 FIT |
| 006 b22 | "neither clearly leads" (R1) | read as a real left-hand turn |

Measured on the panels (`gate/vertical_a3b2.out`): co-run tritones 19 -> 2; on-beat dissonances 7 -> 2; leaps beyond
an octave 4 -> 0.

## What Bob names now on co-run bars (introduced; each verdict otherwise rests on inherited faults)
| piece | bars | Bob | confidence |
|---|---|---|---|
| 006 | b22 (C bar) | struck clashes between the walking figure's quavers and the co-runner (G#5/A2 major seventh, B5/C#3 seventh, F#5/E3 ninth); b21 D/C# minor ninth | the intervals are in the data |
| Eb_23 | b21 (F bar) | the figure's G natural struck as a tritone against the co-runner's Db at beat 3.5; b20 and b22 bass stutters (Ab Ab) and bare octaves | medium / low |
| C_9 | b11-12 (B bars) | "both hands run semiquavers, and the left hand goes nowhere ... noodling, not a second line" -- the mirror Bob CREDITED in A3b.1 | medium |
| Bb_1 | b22 (C bar) | the left hand "wriggles rather than leads" | low |
| Eb_7 | -- | FIT, narrowly; nothing co-run-specific | -- |

## Diagnosis (the session's attribution; Chaz's revision-4 root stands)
1. **Weak-onset struck dissonance.** The `attack` tier charges skeleton and beat onsets only (revision 4.1 F5, the
   critic's scope). In a C bar the figure WALKS, each of its quavers a structural note, and in 6/8 those quavers are
   subdivisions. So 006 b22's struck sevenths and ninths, and Eb_23 b21's tritone at beat 3.5, are unpriced. Every
   common attack of two running parts is a vertical, so this is a scope question.
2. **The derivation and the harmony disagree at the root.** Diatonic inversion about the pinned root maps the bar's
   triad {0,2,4} onto {0,5,3}, the IV triad (Chaz). Under the solve, `sits` (a skeleton note off the chord) outranks
   `contour`, so in a B bar the mirror is refit to chord tones. That refit is the hover and stutter Bob calls
   noodling (C_9 b11-12, Bb_1 b22, Eb_23 b20/b22). Under A3b.1 the mirror stayed literal and dissonant. Neither
   reading gives a consonant MIRROR: with the head opening on the root and the co-run pinned to the root, an exact
   diatonic mirror cannot state the triad.
3. **Not a knob.** Re-ranking `contour` over `sits`, or widening the band, would trade one named fault for another --
   the hard stop the method names.

## What the next design must answer (A3b.3, its own session -- not built)
- **How Bach's co-run mirrors keep the harmony.** Measure the four members (863, 821, 860, 868; `bach_corun_detail`)
  for:
  - the second line's opening degree against the head's;
  - the inversion's axis (root, third or fifth) or a non-mirror relation;
  - the interval class at EVERY common attack, beat and sub-beat.
- **The two candidate cures, each predicted on paper first:**
  - (a) the co-run's derivation inverts about the axis that maps the bar's triad onto itself, and the pin moves to the
    co-run's opening chord tone (root, third or fifth) chosen by that axis;
  - (b) `attack` charged at every common attack, with Bach's sub-beat rate as the diagnostic.
- **Gate:** the same five pieces, Bob blind; and 006 republished only after its bars 28-30 are fixed (his ruling).

## Decision taken (session, his veto stands)
A3b stays on its branch. Lane A moves to M4: its design registers on master WITHOUT A3b (M4's paths are the imitative
and woven ones, which A3b does not touch). A3b.3 is the next session's, or this lane's after M4.
