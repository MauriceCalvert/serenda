---
id: 0333
slug: carrier-swap-register-seam
severity: medium
disposition: implemented
scope: src/planner/figure_register_trajectory.py, src/register/span_frame.py, src/realizer/spun_peer.py, src/realizer/spun_dialogue.py, src/common/peer_grammar.py, src/planner/peer_rhythm_source.py
rules: []
blocked_by: []
---

# The figure register trajectory threads `prev` through the ROLE, so a carrier swap lurches the
# track by a 10th–12th

At a carrier swap (soprano-led <-> bass-led) the running figure changes HANDS. The register
trajectory (`figure_register_trajectory.plan_figure_register`) threads its continuity anchor
`prev` through the FIGURE — a role that moves between voices — so the incoming hand is asked to
continue from where the OTHER hand left off. The track that carries the figure therefore jumps by
roughly the gap between the two register homes (soprano target 64, bass target 52, plus the
develop lift), which reads as a hole in the line.

This is the issue the module docstring already names and DELIBERATELY leaves unhandled ("WHAT THIS
CHAIN STILL GETS WRONG, MEASURED AND DELIBERATELY NOT CHANGED (2026-08-03) ... `prev` is threaded
through THE FIGURE ... at every swap the incoming hand is asked to continue from where the OTHER
hand left off. Bach does not"). It is filed now (operator ruling 2026-08-26) so it has an owner
and is not re-derived a fourth time. It is a SEPARATE class from #0331: that finding was the span
seam WITHIN one continuous voice (fixed by the state-bar joint cost); this is the seam ACROSS a
hand change.

## Evidence

**Corpus (the docstring's own measurement).** Over 50 two-actuator movements of `canonical.db`
(15 inventions + 35 preludes, 2,560 barlines, 618 hand changes) the incoming hand's displacement
from ITS OWN previous bar is a median 3.50 st against 17.00 st from the outgoing hand's; paired,
per-voice is smaller in 95.5% of hand changes and in 0 of 50 movements is it larger; and the
octave-fold of the per-role gap sits at chance — so Bach is NOT even octave-relating the incoming
hand to the outgoing seat, which is exactly what the current `_seated_root` chain computes.

**Perceptual (Bob, isolated, 2026-08-26, on `prelude_Bb_15` = seed 15).** Fed only the `.note`
file, Bob independently named the two carrier-swap seams as the piece's worst moments — the ones
where "the fabric tears":

- bar 6 (bass-led) close **G5 = 79** -> bar 7 (soprano-led) open **C4 = 60**, a 19-st drop; "the
  line then loiters there, low and a little sullen, through bars 7–9".
- bar 9 (bass-led) close **D4 = 62** -> bar 10 (soprano-led) open **A5 = 81**, a 19-st lift.

Bob's read: "a nineteen-semitone reset isn't voice-leading, it's the generator choosing a register
floor and ceiling with no memory of where the line just was." (He judged the same piece "fit to
hear", and did NOT flag the #0331 span seam at bars 11–12, which the state-bar joint cost had
just spread to a legal 13 st.) These seams are pre-existing — byte-identical in the pre-#0331
baseline — and are unchanged by the #0331 fix.

## Root cause (already traced in the docstring)

`prev` is keyed by the figure ROLE, not the voice INDEX. The docstring records that keying `prev`
per `roles.fig_voice` was written and measured: zero fault movement, but it systematically octaves
the bass figure DOWN (the direction the trajectory already over-drifts and the ear ruled on twice),
so it was left to the operator, not the module. The canonical fix must reconcile per-VOICE
continuity (each hand continues from its own last bar, per the corpus) with the register-home
ruling (#0244: a running spun bass lives in the bass) — design on paper first, and it is
ear-gated (a texture change in a direction the ear has already ruled on).

## Lineage (why this is newly-filed, not a re-file)

No OPEN finding owned this. The adjacent ones are all closed and addressed a DIFFERENT object —
the register leap WITHIN the figuration engine's own spun gesture, not the planner's per-role
`prev` threading across a hand change: `#0072` (archived, implemented) is the origin design that
made the figure TRADE between soprano and bass; `#0175` (archived, superseded) was the spun figure
leaping >2 octaves at a section seam on wide cells; `#0187`/`#0247` (archived) were spun-seat
register-leap batteries. The carrier-swap continuation was named in `figure_register_trajectory`'s
docstring as measured-and-deliberately-not-changed, and left to the operator without a finding of
its own — this fills that gap (operator ruling 2026-08-26).

## Not a fix target

Do NOT thread `prev` naively per voice UNDER THE OLD HARD LEASH (measured to octave the bass
down — the refused direction). Do NOT add a swap-seam clamp. The reconciliation is per-voice
continuity WITHOUT moving the register home.

## Partial resolution — the per-role root (2026-08-26, worktree `s/span-seam-register`)

The primary root named in the title — `prev` threaded per ROLE — is fixed. `plan_figure_register`
now threads continuity per figure VOICE (`prev_by_voice[roles.fig_voice]`), so the incoming hand
continues from its OWN previous bar, never the outgoing hand's seat. This was safe to enable ONLY
because #0331's state-bar joint cost (`|m - home| + |m - prev|`) landed first: the home term keeps
a hand on its own register home, so per-voice continuity no longer octaves the bass down (the
failure that deferred this for years, measured under the old hard leash). Verified over `prelude`
seeds 1-24: 6 planned bars move, bass means unchanged (Bb/18 44.4 → 43.7, the rest within 0.3), no
fault or warning added; inventions 1000-1004 identical error surface. Bob (isolated, seed 15)
no longer flags b6→7 — the soprano figure that snapped to C4 now continues its own line at C5.

## Remaining — the marching-at-swap sub-case, and its deeper root (2026-08-26 session)

Per-voice continuity does NOT touch a MARCHING bar: a `descend` span opening at a swap states its
register home-first (the +12 lift, "open high, march down"), so where a descend span BEGINS right
at a hand change its high opening still lurches from the outgoing low hand — `prelude` Bb/15 b9→10
(soprano accompanies down to D4=62, then the figure hands to it and opens A5=81, 19 st), which Bob
still flags. Confirmed on current code (`da692ab8`): a fresh compose of seed 15 is byte-identical
to the pre-#0331 baseline at bars 8–11, so #0331/#0333-partial never touched this seam.

### Corpus measurement (`data/mined/inventions`, note-level, all 15 two-part inventions)

68 carrier-swaps. The incoming figure's OPENING pitch measured against the incoming voice's OWN
last sounding note before the bar:

| cut | n | median | \|median\| | p10 / p90 |
|---|---|---|---|---|
| all swaps (control) | 67 | −1.0 | 3.0 | −10 / +5 |
| descending-at-swap | 15 | **0.0** | 3.0 | −2 / +5 (max +7) |
| — vs the *outgoing* hand (the "lurch") | 15 | +14.0 | 17.0 | −19 / +25 |

**Bach opens the incoming figure at the incoming voice's OWN register (median 0), never lifted a
register above it.** The control matches the docstring's independent `canonical.db` figure of
3.50 st (method cross-validated). The large "lurch vs the outgoing hand" (+14) is inherent — two
hands sit in different registers — and Bach does NOT avoid it; it is not the defect. (Probe:
session scratchpad `swap_probe.py`.)

### Root, traced

Both engines anchor the upper instrument at the SAME home — `FIGURATION_UPPER_TARGET_MIDI` = 64.
At Bb/15 b9 the upper voice ACCOMPANIES (the moving peer, `spun_peer`, sits at its home seat 64,
dips to D4=62); at b10 it CARRIES the figure, planned at 64 + `_DEVELOP_HOME_LIFT["descend"]` = 76
→ seat F5=77 → opens A5=81.

The continuity data already reaches realize: `spun_carry` threads the upper voice's b9 exit into
b10 — but only the D013 parallel-veto consumes it; the figure seat takes the PLANNED lifted target,
blind to where the instrument's line actually is. And the peer's register is realize-time
(`spun_seat._support_octave`, `_bar_bases`), NEVER planned — and it DEPENDS on the figure's already-
chosen octave (it seats the support to clear the figure). So one instrument's register is set by TWO
authorities across a swap, and they are mutually dependent across the barline: the peer's octave
depends on the figure's planned octave (clearance), while the figure's swap-ENTRY octave should
depend on the peer's previous-bar octave (continuity). No single pass owns that cycle. The naive
cure — the seat reading `spun_carry`'s rendered pitch — is the `_thread_bar_octave` "infer octave
from rendered notes" anti-pattern L025/A005 deleted; register must stay PLANNED.

### Design — OPEN. Handed to a fresh pass (`D:/Downloads/swap_register_problem_for_fable.md`, 2026-08-26)

Two approaches were designed and one built; both are insufficient, and the reasons pin the real
problem (the §3 entanglement above). Do NOT re-propose either without addressing why it failed:

- **Blanket lift-suppression at the swap-entry bar** (built, tested). Drop `_DEVELOP_HOME_LIFT` at a
  swap and thread the entry off the incoming voice's HOME CONSTANT (64/52). Fixes Bb/15 (b10 81→69,
  seam +19→+7), error/warn table byte-identical across Bb seeds 1–24 — but REGRESSES **seed 4** (a
  new +14 bass seam at b16→17). Root: the incoming voice does not sit at its home constant while
  accompanying — seed 4 b15 the bass-led upper peer sat at 67–72 (lifted by `_BASS_LED_SUPPORT_LIFT`
  = 12), so the baseline's lifted entry D5=74 CONTINUED it and home-dropping to 62 undershot, and the
  bass peer chased the low figure down. **The lift is right when the peer sat high and wrong when it
  sat at home; a blanket rule cannot be correct.** This proves the entry must track the peer's ACTUAL
  register, not a constant.
- **Plan the peer register too** (`support_seat` hoisted to a shared `register/` module, the
  planner threads `prev_by_voice` through accompanying bars off the planned peer SEAT). BUILT and
  TESTED this session, and **REFUTED by seed 15.** The seat/line split does not deliver the target:
  the corpus target lives in the peer's **LINE** (its close), but the planner can only own the peer's
  **SEAT** (its base), and they diverge by an octave in the case that matters. Seed 15 b9 (bass-led):
  the upper voice is the peer; its planned base is ~76 (`walk_target` 64 + `_BASS_LED_SUPPORT_LIFT`
  12), but its LINE legitimately descends — 70,69,67,**62** — converging toward the bass figure at
  ~53. The corpus wants the b10 entry at the peer's close (62 → open ~69); threading the base (76)
  opens it at 81 — unchanged, no fix. The `±_PEER_BAND` wander is not symmetric noise: here it is
  −14, driven by contrary motion, exactly at the seam Bob flagged. And a `|m−home|+|m−peer_base|`
  joint cost "rescues" seed 15 only by coincidence — its HOME term (64) happens to sit near the close
  (62) for this seed; it tracks home, not the peer, so it is the refuted home-constant in disguise
  and fails wherever the peer's close ≠ home. (The `support_seat` hoist itself is a clean,
  byte-identical refactor and is reusable by either path below; it was reverted with the rest.)

**The reframe that resolved it (measured, `swap_register_answer.md`).** "Close or centre" is the
wrong question: in Bach they coincide. The deciding measurement (mined inventions + `canonical.db`,
263 two-actuator movements) found — (a) the accompanist does NOT dive into a swap specially
(pre-swap bar indistinguishable from any accompanying bar; our seed-15 dive is inside Bach's
envelope), so the peer's contour is not the defect; (b) which object the entry "tracks" where close
and centre diverge is a genre split (inventions track centre 7:2, preludes track close 15:5, all
two-actuator a 72:75 dead heat) — so NO rule may hinge on it; (c) what is robust: divergence is rare
(~25%) and small (|median| 2–2.5), and in Bach the close, centre and entry sit in ONE compact ~5 st
neighbourhood. Ours sit 14–19 apart. **Compactness — not anchor-choice — is the property to
engineer**, in two halves with information flowing only plan → realize.

## Partial resolution — Part 1 (plan side), IMPLEMENTED + ear-approved 2026-08-26

`plan_figure_register` now classifies a develop span that OPENS at a carrier swap and suppresses
`_DEVELOP_HOME_LIFT` for the WHOLE span, seating at the plain `fig_target`; the entry bar takes the
#0331 joint cost off the voice's OWN last-carry thread (`prev_by_voice`, unchanged — no peer-seat
threading, the refuted §above), its continuation bars keep the marching rule at the plain home.
Corpus-licensed both directions (descend-at-swap median 0/+1, ascend −2/−3, never at ∓12).

- Seed 15 b9→b10 **81 → 69** (+19 → +7); whole-span suppression holds (b10 69, b11 74, b12 76 —
  no +12 re-seam at bar 2).
- Error/warn table byte-identical across Bb 1–24; seed 4 byte-identical; state-swap path untouched
  (Bb/15 b6→7 holds its C5 entry).
- Side-effect, **ear-approved**: the ascend suppression opens a bass-led swap at its home instead of
  an octave below, raising the bass mean 1–3 st on ~6 seeds (seed 10 +3.0). Operator auditioned
  seed 15 (fix) + seed 10 (bass) to `.mid` and accepted both.
- Modest alone on the population: swap-seam vs the peer's close |median| 7 → 6 (corpus ~2–3). The
  compactness is Part 2's.
- Tests: `tests/figure_register_seam_test.py::check_swap_opening_develop_span_suppresses_the_lift_whole_span`
  (must-reject: the old lifted `(76, True)` at the entry).

## Resolution — Part 2 (realize side), IMPLEMENTED + ear-approved 2026-08-26

The peer's seam close now approaches the planned entry: in the last bar of a HAND-OVER span (one
whose adjacent successor spun span rides the figure in the other voice — `register.span_frame.
handover_bars`, stamped onto `PeerBarGrammar.handover_bars`), the peer's FINAL onset gains a
ranking term toward the next bar's planned figure target (`register_targets`, read plan→realize —
L025 legal, it reads a PLANNED value, never a rendered pitch). The peer becomes that figure next
bar, so it leads its close INTO its own entry — Bach's prelude seam-rise gesture. The term ranks
UNDER the safety+obligation keys (consonance, clearance, root) and OVER the melodic line, so it
chooses WHICH safe stepwise octave to approach by and can never buy a clash, a collision, or a
swallowed quality tone.

- **Population reaches Bach's compactness**: swap-seam vs the peer's close |median| 7 (baseline) →
  6 (Part 1) → **3 (Part 2)**, the corpus figure; tails −13/+12 → **−8/+8**; tears (|d|>12) **16 → 6**.
- Error/warn table byte-identical across Bb 1–24; bass means ≈ Part 1's (already ear-approved).
- Safety-first is honest: where the incoming voice's final onset is a strong beat with a single
  consonant option (seed 15 b9) the close does NOT move — the term is correctly unbuyable against
  safety. The population moves because most hand-over bars have freedom at their final onset.
- Carrier: `PeerBarGrammar.handover_bars` (Option C — no `FigurationSpec` field, no M008 hit, no
  `SecondVoiceRequest` threading). Five dialogue-local touch points: the `handover_bars` helper
  (`span_frame`), the model stamp (`device_schedule_model` → `stamp_peer_grammar`), the peer
  closure (`spun_dialogue._make_moving_peer`), and the `approach_midi` term through `spin_bar_peer`
  → `_ranked_peer_positions`.
- Tests: `tests/spun_peer_test.py::check_approach_leans_the_close_toward_the_planned_entry` (the
  term leans the close to the entry over the register seat; `approach_midi=None` is byte-identical)
  and `::check_approach_never_beats_the_safety_keys` (the reject fixture — the term never buys the
  figure-blocked octave).

**Both parts landed and ear-approved.** Operator auditioned Part 1 (seed 15 fix + seed 10 bass) and
Part 2 (seed 15 + 20, Part 1 vs Part 2) to `.mid` and accepted each. Finding CLOSED.

Also observed by Bob on seed 15: b22→23 (a pre-cadence descent to tight two-voice spacing) — a
separate pre-cadence-register concern, NOT a swap; out of this finding's scope, its own future work.
