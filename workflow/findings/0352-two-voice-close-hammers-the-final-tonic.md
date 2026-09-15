---
id: 352
slug: two-voice-close-hammers-the-final-tonic
severity: medium
disposition: implemented
scope: cadence.finals_geometry
rules: [D012]
blocked_by: []
---

## Problem

The appended close of a **2-voice** canon hammers the final tonic as a stream of **32nd notes** for
three beats before the final long note. In `canon_third C/1000` the dux plays **28 attacks of C3**
across bars 17-18 — a machine-gun repeated pitch, not a cadence:

```
bar 17 beat 1.00  C3  1/8
bar 17 beat 1.50  C3  1/16
bar 17 beat 1.75  C3  1/16
bar 17 beat 2.00  C3  1/32     <- and 24 more 32nds, every one C3
   ...
bar 17 beat 4.88  C3  1/32
bar 18 beat 1.00  C3  whole
```

No checker fires. `checker.repetition` exempts a period-1 loop as a pedal point by design
(`_MIN_PERIOD_EVENTS = 2`, "a single reiterated pitch ... which the pedal exemption spares"), which
is right for a real pedal under a live surface and wrong for a voice drumming the tonic into the
final bar with nothing above it.

## Scope

> **SUPERSEDED by the 2026-09-05 update below: the invention does it identically, so the
> variable is `voice_count 2`, not the canon.**

**2-voice canons only.** Measured across every engine canon at C/1000: the longest same-pitch run is
**28** in `canon_third` and `canon_contrary` (both `voice_count 2`) and **1-2** in every 3-voice
accompanied canon. It is confined to the last two bars — the appended close — and the composed BODY
of all of them has a longest same-pitch run of **1**.

## Pre-existing, and independent of the span schedule

Composed on `master` @`aa621aa8` and on `s/canon-repeat` (the span-schedule rebuild, section 11.7):
the run is **28 notes ending bar 18 in both**, unchanged. The body around it changed completely
(body-only 8-gram coverage 52.0% -> 0.0%); the close did not. The close is not the canon solver's
output and the rebuild neither caused nor cured this.

## Evidence / repro

```bash
python tools/compose.py --genre canon_third --home-key C --seed 1000 --out <dir>
```

then read the dux (`track 1`) rows of the `.note` from bar 17. 0 errors, 0 warnings — it is
completely invisible to the fault machinery.

## Where to look

`cadence.close_append.append_final_cadence` and the cadence render pipeline, on the 2-voice path;
the unified close landed at `31c17bbf` (`docs/Tier3_Design/unified_close.md`). The question is why
the close's figuration collapses onto one pitch when there is no third voice to carry the harmony —
a 3-voice close does not do it. Related open close items: #0346 / #0347 / #0348.

## Related

- Finding #0349 and `canon_engine.md` section 11.7: the BODY's repetition, a separate root, fixed.
- Finding #0351: the repetition gate's real-Bach false positives, the other blind spot this
  session's measurements surfaced.

## Update 2026-09-05 — NOT canon-only; the invention does it identically

The Scope section above ("2-voice canons only") is **refuted by measurement**, and this finding is
therefore NOT canon-stream work: it survives the canon reduction/restructure and stays open.

`compose --genre invention --home-key C --seed 1000` (37 bars, 701 notes, **0 errors**, 2 warnings)
— a 2-voice, non-canon genre — produces the same artefact in the same place, at the same size:

```
bar 36 beat 1.00  C3  1/8
bar 36 beat 1.50  C3  1/16
bar 36 beat 1.75  C3  1/16
bar 36 beat 2.00  C3  1/32     <- and 24 more 32nds, every one C3
   ...
bar 36 beat 4.88  C3  1/32
bar 37 beat 1.00  C3  whole
```

Longest same-pitch run, lower voice (track 1): **28**, entirely inside the last two bars; the upper
voice reads 5. Identical count, identical rhythm (1/8, 2x 1/16, 26x 1/32, then the final whole),
identical pitch role (the tonic), identical position (penultimate bar into the final).

So the variable is **voice_count 2**, not the genre and not the canon solver — which the finding
already suspected ("why the close's figuration collapses onto one pitch when there is no third voice
to carry the harmony"). The canon repro was simply the first place it was noticed. Two consequences:

1. The blast radius is every 2-voice genre the engine composes (`invention`, `duetto`, and the
   2-voice canons for as long as they exist), not a canon corner.
2. It is invisible to the fault machinery on the invention too — 0 errors — so the `checker.repetition`
   period-1 pedal exemption named in the Problem section is letting it through on the flagship
   2-voice genre, which raises this above the "canon cosmetic" it could have been read as.

Repro artefacts: `invention_C_1000.note`, composed at `s/findings-canon-wontfix` off `b5e79e44`.

## Resolution (2026-09-05) — a stratum sampled pitches, not notes

**Root cause.** The 2-voice retrieved close is the outer *strata frame*, and a stratum was a per-attack
**pitch sample**, not a note. `finals_geometry.verticals` deliberately samples every **sounding** pitch
at each attack (held notes included — that is what stops a sustaining voice being dropped into a false
unison), and `strata_lines` then emitted **one note per sample**. A pitch a source voice HOLDS across
k attacks is sampled k times, so it came out as **k re-attacks**. Bach's held tonic pedal under a
running upper voice became 26 consecutive 32nds of the same pitch.

That is also exactly why the finding measured 28 on 2-voice and 1–2 on 3-voice: the `n >= 3` draw uses
`finals_geometry.voice_lines` — the **true per-actuator voices with their real durations** — while only
the `n == 2` frame went through the lossy sampling. The asymmetry WAS the defect.

**Measured on the committed library (537 finals), before the fix:**

| | |
|---|---|
| 2-voice strata attacks that were re-articulated holds | **4854 of 16700 = 29.1%** |
| finals whose lower line carried a same-pitch run >= 8 | 72 / 537 (13.4%); >= 16: 18 (3.4%); max **32** |
| finals whose UPPER line did too | 36 / 537 (6.7%); max 24 |

So nearly a third of every retrieved 2-voice close was fabricated re-articulation, and the invention
was not a corner case — it was the median outcome.

**The fix, at source.** A stratum now carries the sounding note's **IDENTITY**, and consecutive samples
of the same note rejoin into one held note:

- `finals_geometry.identified_verticals(window)` — verticals whose sounding entries are `(midi, note_id)`,
  sorted `(-midi, note_id)` so ties are deterministic (A005). `verticals()` is now literally this with
  the identities projected away, so the stored artefact is byte-identical and there is one truth.
- `finals_geometry.strata_from_window(window, n)` replaces `strata_lines(vert, n)`: same geometry
  (`_strata_indices`, same short-vertical doubling), but consecutive samples of one note become one note
  whose span is their total.
- `cadence_retrieval._lines` reduces the entry's true **`voices`**, not the stored `verticals` —
  verified: `voices` reconstructs `verticals` **exactly for 536 of 537** finals (the one difference is
  the miner's 6-dp rounding on write), so nothing is lost and no re-mine is needed to adopt it.
- `tools/extract_bach_finals.py` gates on `strata_from_window` too, so the miner's legality check
  (#0343) judges **the same lines the draw will sound** — reducing the stored verticals would have
  judged a held note as a run of re-attacks.

**Identity, not pitch equality, is the test** — the discriminator that makes this a fix and not a blind
coalescer. A pitch Bach genuinely strikes twice has two identities and stays two notes. Of the 108
long runs in the library, **37 are genuine re-attacks** and survive untouched; only the 71 real holds
rejoin. `tests/cadence_finals_geometry_test.py` ships the must-reject pair: a held bass must come back
as ONE note, and a four-times-struck bass must come back as FOUR.

**Confirming compose — `invention C/1000`, predicted then run once:**

| | before | after |
|---|---|---|
| lower voice, longest same-pitch run | **28** | **2** |
| upper voice, longest same-pitch run | 5 | 2 |
| notes | 701 | 672 |
| bars / errors / warnings | 37 / 0 / 2 | 37 / 0 / 2 |
| body, bars 1–35 | — | **BYTE-IDENTICAL** |
| final drawn | — | **same final, same pitch sequence** |

The close's lower voice is now a whole-note C3 in bar 36 into the final C3 — Bach's held bass. The upper
line's pitch sequence is unchanged; its genuine re-attack at bar 36 beat 2.12 correctly survives while
its held head rejoins. `duetto G/1000` (the other 2-voice genre): 0 errors, longest close run 2.

**One behavioural consequence, measured and deliberate.** Rejoining changes what
`_no_unwarranted_chromatic` sees — a chromatic tone that was "followed by itself" now shows its real
resolution — so **21 finals newly clear that gate**, and across every (mode, metre, subdivision,
variant) combination **42 of 600 draws change** (7%; 558 unchanged). All the changes are on the SLOWER
surfaces (subdivision 1/8 and 1/4); the running 1/16 surfaces the invention/duetto/prelude use are
unchanged. One combination — `major 12/8, subdivision 1/16, variant 0` — went from **NO SURVIVOR**
(an L030 hard compose failure) to a valid draw, so the fix also removes a latent crash.

**Not re-mined.** The library still carries the DROP set the old flattened legality gate produced, so
it may be missing finals that are legal under the corrected reduction (a conservatively small pool,
never an invalid entry). Re-mining needs `canonical.db` and therefore the main checkout; it is the same
prerequisite #0347 carries and should ride with it.

Ear gate: the close of every 2-voice piece changes. Checker gate passed (0 errors on invention and
duetto); `docs/Tier3_Design/unified_close.md` reconciled in the same commit.

**Ear gate PASSED (operator, 2026-09-15).** Survey close-out tranche D delivered a two-voice close
listen at `ff98a95f`: `invention C/1000` and `duetto G/1000`, unhumanised `.mid` on harpsichord. Both
close with a held bass under the soprano turn. Operator verdict: "two_voice_close approved."
