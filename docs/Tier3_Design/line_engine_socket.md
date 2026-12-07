# Tier3_Design — The Line-Engine Socket (one pluggable contract for bass and soprano)

> **SUPERSEDED 2026-08-14 (VM migration, #0280).** This socket design was never completed, and the
> lineages it proposed to unify are gone: the `line_engine` Form and the "Fortspinnung tower"
> (`src/figuration/fortspinnung/`) it folds in were both deleted in the VM migration (commit 2bf281de),
> and the bar-tiled figuration family with them. The `device_schedule` VM took over as the note-making
> spine of those figure lineages (other Forms, such as `imitative`, `canon` and `solo_line`, keep their
> own engines). Read the "Fortspinnung tower" / `figuration/fortspinnung/` references below as deleted code;
> kept as design record. The socket's own test-only remnants went at the parts core's K3
> (address-or-delete): the dialogue driver (`realize_dialogue.py`), `advance_carrier`,
> `CarrierToken.swap`/`.boundary` and its `lead_seat`, and `LineRoles.tradeable`/`.yields_on_parallel`.
> `LineRoles`, `CarrierToken`, the companion table and the follower stay (`src/realizer/realize_roles.py`,
> `realize_carrier.py`, `realize_companion_table.py` with `_COMPANIONS`/`companion_of`, `realize_follower.py`).

Status: DESIGN (E001 — full end-to-end design before code; E002 — interfaces frozen here).
No code in this document.

Owner engines unchanged: the `device_schedule` VM (planner), the `cadence` engine, the
subject generator, `HarmonicGrid`, `spell_and_emit`, and `find_pair_parallels` (the single
L017/D013 authority). This document adds **one contract** the note-making lines are written
against, and folds the fortspinnung carrier-swap dialogue — the one engine that resisted it —
into that contract. The mechanism was proven by a standalone spike (`§9`).

This is a forward design. It specifies the socket as the way line engines work; it does **not**
describe a migration against, or a comparison with, prior output (E008 — no byte-identity, no
golden diffing, no "sounds like the old one" gate). Each engine's acceptance is its own
falsifiable checkers (`§8`).

---

## 0. Verdict — one socket, because a line is its role, not its register

The composer grew **13 bass engines and 39 soprano engines** across three lineages that share
no interface. The unification is not two contracts (bass, soprano) but **one**: every one of
them is a **monophonic line generated over a harmony slice, seated in a register window, and
voice-led against the other lines already placed** through `find_pair_parallels`. Bass vs
soprano is a *role* (`D011` — a line is its role, never a register name), carried as data. The
proof that they are one problem is the carrier-swap dialogue, where the two lines **trade**
lead and follower mid-piece: they can only trade if they are the same contract.

Two consequences fall straight out of the socket and are first-class here, not afterthoughts:

- **Basso continuo** is a follower under a *fixed external upper line* — `placed[upper] =
  soloist` — identical to a follower under an internally-realised lead. No new engine.
- **The carrier-swap follower** — scheduled, threaded, soft-cost — fits the pure per-run socket
  with an additive contract delta (`§9`) and a sub-bar window (`§5`).

---

## 1. Problem and root cause — three lineages, one shared tail

The note-making lines split into three incompatible worlds:

1. **Fortspinnung tower** (`figuration/fortspinnung/`) — per-**chord**, emits `PeriodEvent` on a
   `RegisterProfile` chord-tone ladder, threads a **mutable** `PeriodThreads` scratch object.
2. **Bar-tiled figuration family** (`figuration/`, dispatched by `render_figuration`) — per-**span**/
   per-**bar**, emits `Note` in diatonic-position space via `key_pos_midi`/`PosMidi`, roles bound
   by `figuration_span_frame._line_roles` off `spec.lead_role`.
3. **Recipe realizer** (`realizer/`) — per-**run**, emits `RawNote`, deterministic `Locus`
   selection, no mutable state (`V001`), round-trip-verified by `assert_run_realizes`.

They diverge on four axes: output type (`PeriodEvent` / `Note` / `RawNote`), coordinate frame
(absolute-MIDI ladder / diatonic position / raw), granularity (chord / bar / span / run), and
**who owns the upper line** (melody-first vs figure-dependent vs both-voice).

**Root cause (one sentence):** there is no contract a line is written against — each lineage
invents its own inputs, output type, register frame, and veto plumbing, so a bass engine and a
soprano engine cannot be swapped, and neither can accept an external soloist.

The **one thing all three already share** is the emit tail: `spell_and_emit` +
`find_pair_parallels` + `assert_in_range`. The socket is built around that shared tail. The
recipe realizer already **is** the socket in embryo (`Realizer = Callable[[RealizeCtx],
list[RawNote]]`, dispatched by the `_REALIZERS` table); this design extends it to host every
line, rather than inventing a new interface (`A002` one engine, `A007` DRY).

---

## 2. The contract

Two realizer kinds, one shared context and one shared tail. Both are pure functions
(`A008`, `A005`) returning `RawNote` runs; the span driver spells and vetoes once.

```python
RawNote = tuple[Fraction, Fraction, int, int]   # (onset, dur, natural_midi, degree_1based)

Runner    = Callable[["RunCtx"],       list[RawNote]]   # the figure line (EXISTS: _REALIZERS)
Companion = Callable[["CompanionCtx"], list[RawNote]]   # the held/moving under-or-over line

@dataclass(frozen=True)
class RunCtx:                 # today's RealizeCtx (realize_context.py:63), unchanged
    recipe: MinedFigureRecipe; slot: HarmonicSlot
    win_start: Fraction; win_end: Fraction        # a WINDOW (§5), not necessarily a whole bar
    metre: tuple[int, int]; frame_key: str
    roles: LineRoles                              # role, not register (§3)
    locus: Locus                                  # deterministic position -> value (A005/V001)
    fig_base_pos: int; run_ordinal0: int; notes_before: int; drive_to_finest: bool

@dataclass(frozen=True)
class CompanionCtx:           # (+ DELTA) generalises drone_bar into the holder socket
    slot: HarmonicSlot
    win_start: Fraction; win_end: Fraction
    roles: LineRoles
    placed: Mapping[int, tuple[RawNote, ...]]     # (+ DELTA) every voice ALREADY committed,
    #                                               keyed by voice index — the veto input AND
    #                                               the external-soloist port (continuo)
    carry: CarrierToken                           # (+ DELTA) immutable threaded memory (§4)
    intensity: str                                # held | sparse | moving | drone | tacet

def companion_of(name: str) -> Companion: ...     # NEW dispatch seam mirroring realize_figure:
#   {"drone": drone_bar, "follower": echo_follower, "walk": walk_companion, "tacet": tacet}
```

**Emit/veto tail (single authority).** Whatever a runner or companion returns is spelled by
`spell_and_emit` and checked by `find_pair_parallels` (within-span `realize_emit.py`, cross-span
`realize_seam.py` — since `prelude_voices.md` §10 S1.5b R0 the voice-keyed `seam_carry.py`: a spun
span reads only a spun close, against which its held-support families veto their second voice, and
a pedal span's seam is only LOGGED) — `L017`. No engine re-implements the veto. A companion that must avoid
parallels does so by **filtering its candidate set** through that same authority (`§4`), never by
a private predicate.

**`placed` is the uniform partner input.** One field replaces three legacy shapes
(`lead_mids/lead_durs`, the `fig_at/fig_before` closures, `mel_midi`+`existing_voice`). Every
veto case reads it: the follower vetoes against `placed[lead]`; a melody-first bass against
`placed[melody]`; a continuo companion against `placed[upper] = soloist`; the 2.5-voice inner
line against **both** `placed[figure]` and `placed[walk]` at once.

---

## 3. The role model — capabilities are data

`RealizeRoles` carries the line's identity, not a register name (`D011`), and its
**capabilities** are declared data, not runtime asserts:

```python
@dataclass(frozen=True)
class LineRoles:
    voice: int                      # 0-based index this line writes
    is_upper: bool                  # L004: voice 0 stays above voice 1
    partner_voices: tuple[int, ...] # voices this line vetoes against in placed
    tradeable: bool                 # may this role be led from the low register? (replaces the
    #                                 runtime `assert lead_role == 'soprano'` traps)
    yields_on_parallel: bool        # which line yields on a clash: False = fixed line (a ground,
    #                                 an external soloist); the partner yields instead
```

`tradeable` turns the held-bass families' current runtime trap into a planner-readable fact.
`yields_on_parallel=False` models both the sacred ground ostinato and the external soloist with
one flag — the fixed line is committed first into `placed`, the companion yields around it.

---

## 4. The carrier-swap follower — the crux

The fortspinnung dialogue is the one line that is **scheduled** (lead/follower flips per chord),
**threaded** (carrier memory that resets at each swap), and **soft-cost** (an echo-pull +
smoothness argmin). Its exact objective, read from `answer.py`:

```
cost(m) = 100*[is_parallel_perfect_pair(lead_before, foll_prev, lead_now, m)]
        +   3*|sign(m - foll_prev) - sign(lead_now - lead_before)|      # echo: move with the lead
        +   1*|m - foll_prev|                                           # smoothness
        argmin over m in the follower's own-side chord-tone ladder, ties -> lower rung.
```

Four traits meet here; each is handled as follows.

**(1) Soft-cost, but the hard authority stays single.** The `100*[parallel]` term is **deleted**
from the ranking and lifted into the **candidate filter**: candidates are the chord tones on the
follower's own side that `find_pair_parallels` clears; if none clear, the filter **widens the
ladder** in bounded steps and, if still none, **throws** (`ParallelUnavoidable` — a real
over-constrained register, fixed at source, `L017`, never a silent parallel). The remaining cost
— `echo(3) + smooth(1)` — ranks **only among already-clean** candidates. So the follower is a
selection among legal notes; `find_pair_parallels` is the one hard authority, and the round-trip
fault class is untouched because every candidate is a chord tone.

**(2) Per-chord role flip → the driver, per window.** The lead/follower role is not on the
engine and not span-static. The span driver assigns `runner_voice`/`holder_voice` per **window**
from the schedule bool (`lead_is_high(i, chords_per_lead)` piece-global, or `PlanStep.lead_high`
planner-leg-local). The engine only obeys its `LineRoles`.

**(3) Threaded memory → an immutable token, threaded by return.** `PeriodThreads` becomes a
frozen `CarrierToken`, threaded exactly as `pack_runs` threads `run_ordinal`/`notes_before` and
as the role-keyed `SpanCarry` threaded the cross-span seam until `prelude_voices.md` §10 S1.5b R0
(since then the voice-keyed `SeamCarry`, which the span-render loop builds from what each span
rendered, `seam_carry.span_close`, rather than taking it back from the driver):

```python
@dataclass(frozen=True)
class CarrierToken:
    prev_foll: int | None; prev_lead: int | None    # dialogue memory
    lead_seat: int | None                            # the figure seat
    low_seat: int | None                             # the descending bass — SURVIVES a swap
    seam_lead: int | None; seam_foll: int | None     # the surviving physical vertical (#0122)
    def swap(self)     -> "CarrierToken": ...  # null prev_foll/prev_lead/lead_seat; keep low+seam
    def boundary(self) -> "CarrierToken": ...  # dialogue-only reset (static<->dialogue texture)
```

The differential reset is exact: a carrier swap clears the dialogue answer and the figure seat
while the descending bass and the physical seam survive; the static↔dialogue texture boundary is
a distinct constructor. The `#0122` seam bridge is native — `seam_lead`/`seam_foll` are always-on
token fields, never cleared at swap, so the stretch-opening seat (chosen `prev`-less by
nearest-anchor) vetoes against the surviving vertical even though the melodic thread reset.

**(4) Sub-bar granularity → the chord window (`§5`).**

**The follower is companion-EXEMPT.** It is never fed to `assert_run_realizes`. A follower on a
5/16 chord has a denominator-16 duration, which the frame-band hold contract
(`FRAME_DENOM_MAX = 4`) rejects — a literal hold-check **throws**. The companion is exempt
exactly as `drone_bar` is today (the span driver figure-checks only the runner window). This is the
one place the mechanism's naive framing was wrong; the spike (`§9`) asserts the exemption is
mandatory, not optional.

---

## 5. The sub-bar chord window

The socket's harmonic grain becomes the **chord window**, not the whole bar. `_bar_base_positions`
yields a **slot sequence per bar** (the chord windows), which must agree with the piece
`HarmonicGrid`; a length-1 sequence is exactly today's pedal-GATHER (one slot per bar), so the
existing single-slot path is the degenerate case. Within one window a voice is **wholly** runner
or **wholly** follower, so a mid-bar carrier flip falls **between** windows and the runner
contract applies per window, unchanged. `pack_runs` is duration-agnostic and threads an absolute
onset cursor, so a mid-bar window tiles into runs and `is_strong_beat_onset` stays correct against
the true bar.

**Gap-free runner windows (invariant).** The follower samples the lead via `lead_sampler`; a
window whose runner leaves a rest would let the follower sample a stale pitch across the gap.
Therefore a runner window's run grain must **divide** the window span (or `drive_to_finest` fills
it). This is a construction invariant on the runner, asserted at pack time — not a follower
concern.

---

## 6. Determinism

Two deterministic mechanisms coexist and are both legal:

- The runner's `Locus.stream_index` — a pure index into a mined distribution (no RNG, `A005`),
  threaded immutably by `dataclasses.replace` (`pack_runs`) and `SpanCarry` (the voice-keyed `SeamCarry`
  since S1.5b R0).
- The follower's **argmin** — also pure (no RNG). It is not position-indexed and does not use
  `Locus`; it is a separate deterministic kernel living inside the companion. Its only "state" is
  the `CarrierToken` values, passed in explicitly and returned — no hidden mutation (`V001`).

No engine reads a render-time clock or RNG. Within-run reproducibility (`A005`) holds by
construction; there is no comparison with any prior run (`E008`).

---

## 7. Scope boundaries — what stays above the socket

The socket is one **line** contract. Two things are deliberately outside it and stay upstream:

- **Thematic-object generation.** `subject_generator.generate` produces a whole-piece frozen
  `GeneratedSubjectPair` (degrees + pitch-levels, MIDI deferred), stated then fragmented by
  `exordium`/`entry_planner`/`episode`. That is a per-piece object, not a per-window line; it
  remains the mandatory upstream pass and feeds the socket only its realised fragments.
- **Co-optimised pair-producers.** The episode CP solver (`solve_episode_pair`) and the
  both-voice span renderers generate two lines together against a soft cost — they are **not** a
  single-line realizer. They are a named producer category **above** the socket, reachable from
  the span driver, using the same emit/veto tail. Naming them honestly keeps the socket's
  single-line contract clean rather than overloading it.

---

## 8. Tests & acceptance (E003/E004)

Acceptance is falsifiable checkers, specced before the code (`E003`). Musical acceptance is
proxy properties, not a diff against past output (`E008`). Each engine on the socket ships the
`E004` quartet (positive/negative technical, positive/negative musical). For the follower, the
proofs are the spike's five checks, promoted to fixtures:

1. **Determinism** — two independent runs are identical (`A005`/`V001`).
2. **Hard veto** — `find_pair_parallels(runner, companion) == []` in every window **and across
   the carrier-swap seam**.
3. **Hold-exemption** — the companion is never passed to `assert_run_realizes`; a literal
   `assert_run_realizes('hold', follower)` **raises** on the 5/16 duration (the negative-technical
   fixture that proves the exemption is mandatory).
4. **Reset** — after `swap()` the opener seats via the seam-veto branch and is clean against the
   surviving vertical.
5. **No soft fallback** — the hard filter widens to a clean tone, and **throws** when none exists;
   the negative-musical fixture is an all-parallel chord that must raise, never emit a parallel.

Negative-musical fixtures per engine reject a drone, a directionless walk, and a palindrome
(`E004`). Tests run at the gate (`E009`), not between edits.

---

## 9. Feasibility evidence — the spike

A standalone throwaway (`spike_carrier_swap.py`, delivered to `d:\downloads\spike\`, importing
nothing from the repo) runs the reconciled mechanism end to end over a 4-chord dialogue stretch
with one mid-bar carrier swap. All five checks of `§8` pass. It confirms the mechanism is
**implementable**, not merely expressible, and surfaced the mandatory hold-exemption correction.
The spike is not part of the build; it is the design's proof obligation discharged.

Verdict: **implementable with an additive contract change** — `assert_run_realizes` and the
runner contract are untouched.

---

## 10. Contract delta (the new surface)

Six additive changes; nothing existing is rewritten in-place:

1. `CompanionCtx` wrapping the run context with a `placed` field (every already-committed voice)
   — the veto input and the external-soloist port.
2. A **companion dispatch seam** (`drone | follower | walk | tacet`) — none exists today; the
   holder is a hardcoded `drone_bar` call.
3. Per-**window** roles (`LineRoles` resolved from the schedule bool), off span-static
   `RealizeRoles`.
4. A sub-bar **slot sequence** per bar agreeing with the `HarmonicGrid` (length-1 = today's
   gather).
5. The frozen `CarrierToken`, threaded by return, with differential `swap()`/`boundary()` and
   always-on seam fields.
6. `find_pair_parallels` as the **hard candidate filter** (widen-or-throw); `_W_PARALLEL` deleted
   from the ranking cost.

Every new module is `M008`-bound (≤80 SLOC / ≤30-line functions); the realizer package is already
decomposed this way. No layer boundary is crossed (`A006`/`A009`) — this is within-executor
vocabulary, so it is import-legal.

---

## 11. Deferred

- **The `walk` and `tacet` companions** beyond the follower: the walking bass and the solo/tacet
  chord are the same socket with a different companion; specced here (`§2`), built after the
  follower.
- **Continuo realization as a texture** is designed in `continuo_realization.md`. Continuo is a
  THREE-voice `render_surface` texture: a soprano lead (voice 0) plus ONE subordinate monophonic
  RH companion (voice 1) and a narrow root bass (voice 2), both produced by one new `ACCOMPANY`
  producer and co-spelled with the lead in a single `spell_and_emit`. An adversarial pre-mortem
  plus an API-discovery pass established that this engine has no "untracked fill" (every note is a
  scored, monophonic, all-pairs-checked voice); the companion is voice-led (hard veto) against both
  outer lines at source. It rides the surface algebra's lower-voice registry, not the socket's
  `_COMPANIONS` seam, because `render_surface` already co-emits and co-spells. The multi-note
  chordal RH is a genuine N-voice texture and is deferred there.
- **Pair-producers** (`§7`) keep their own contract; unifying them with the single-line socket is
  explicitly not attempted here.
