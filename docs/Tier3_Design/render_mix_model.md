# Render Mix Model — instrument, consort, and the REAPER host

Status: BUILT (2026-06-26) — M0-M5 implemented per the companion spec
`docs/Tier4_Specs/render_mix.md` (instrument-mix + consort loader split, the
lead-timeline duck with the stretto exemption + dB ride, and the REAPER host
generator). The engraved `.note` is byte-identical to the pre-mix corpus (the
binding feeds the compass clamp exactly as `instrumentation:` did); the M3 duck magnitudes
(`-5 dB` + a `6`-velocity bite + `120 ms` ramp, in `data/consorts/bfo_wind_trio.yaml`)
are first-guess and await an operator audition. Field-level contracts in the
companion spec. Builds on `docs/Tier3_Design/performance_render_model.md`
(the target-agnostic performance layer) and `docs/Tier4_Specs/performance_render.md`.
This document adds the **mix**: how a *specific instrument* articulates, how the
*voices of an consort* sit together, and how the whole thing is driven to audio
through **REAPER**. It is the data model behind the BFO solo-flute consort tuning
done by hand on 2026-06-26, generalised so every knob is data (A003), not code.

## 0. Why (the felt problem)

Two things forced this.

1. **The mix is hardcoded.** The note-length fills (legato / non-legato /
   staccato), the staccato velocity bite, the accompaniment softening — every
   one was a constant in `exordium_writer.py`, tuned by re-editing Python and
   re-rendering. New instruments, new consorts, and even a different taste on
   the *same* instrument all mean a code change. That is exactly the
   rules-as-data line A003 draws.

2. **Balance is structural, not static.** The decisive operator note: an
   accompaniment voice should *drop back when another voice is leading*, and
   "who is leading" is a **high-level** fact — the counterpoint's lead handoff,
   which the composition already computes (`FormalPlan.entries[*].lead_voice`,
   the texture LeadSchedule, the thematic spans). A fixed `voice 0 = lead`
   fader stack cannot express it: in real counterpoint the subject passes
   between voices, and the mix must follow. A consort that does not duck under
   its own lead is the "lifeless noodling" already on record — life is lead
   handoff and conversation, and the mix has to honour it.

So the mix is two data layers (instrument character, consort relationships)
plus a host adapter (REAPER), and the consort layer's balance is **driven by
the composition's lead timeline**, not pinned per voice.

## 1. Four orthogonal axes

A render is the composition of four independent descriptors. Each answers one
question; none overlaps. Collapse any two and a change in one forces edits in
the other.

| Axis | File | Answers | Varies per |
|---|---|---|---|
| **Target** *(exists)* | `data/humanisation/targets/<engine>.yaml` | what MIDI dialect the engine speaks (dynamic by velocity or CC, articulation by length or keyswitch, chord roll) -- NAMED by each instrument mix, never by the operator (2026-09-29) | render engine |
| **Instrument mix** *(new)* | `data/humanisation/mix/<instrument>.yaml` | how this instrument *articulates* (note lengths, staccato bite), and which target its patch speaks, with the patch's own switch keys -- the mix is 1:1 with its fx_source, so it is where the patch's dialect is declared | instrument-in-a-library |
| **Consort** *(new)* | `data/consorts/<name>.yaml` | *who* plays each voice (the binding, ex-`instrumentation:`) **and** how they sit together (lead/duck, pan) | consort |
| **REAPER host** *(new)* | `reaper.yaml` | how to drive REAPER to audio, and where the opaque plugin state lives | machine |

The separation is real, not bureaucratic: a BFO flute and a Spitfire flute speak
different CC/keyswitch *dialects* (target) yet may *articulate* alike
(instrument); the same flute *leads* in a solo and *cushions* in a trio
(consort, not instrument); and none of that is about REAPER (host). A BFO flute
on Hauptwerk would change only the target; voicing it as a quartet instead of a
trio would change only the consort. (As built, 2026-09-29: the switch KEYS turned out to be the
patch's, not the engine's -- each VPO `-KS` patch places them to clear its own compass, the
Philharmonia cello at 24/25 -- so they live in the instrument mix, and the mix names its target.
The operator's `--target` flag, one dialect for every voice, is retired.)

The **Consort** is the one descriptor that crosses the A005 engraving line. It
carries the **instrument binding** (which voice rides which instrument — the role
the genre's inline `instrumentation:` list once played, which the consort **supersedes** — the key is refused since K1,
and was deleted with its brief field (`ResolvedBrief.instrumentation`) at K12, a retired knob: a `.brief` carrying
`instrumentation: null` is refused as input;
a genre names `consort: <name>` and the consort is the single source of truth
for who plays what) *and* the render-time mix (duck/pan). The loader **splits** it
(§4): the binding facet feeds the planner's `Scoring` / compass clamp
(composition-time, re-engraves), the mix facet feeds the render layer
(post-engraving, byte-identical notes). It is a thin layer that *references* the
existing instrument libraries — it never redefines compass (A007).

## 2. `reaper.yaml` — the host port (A006)

The only machine-specific file. It is the adapter to REAPER (the infrastructure
the domain must not import): the executable, the headless render figure, the MIDI
encoding conventions, and — critically — the map from an *instrument name* to the
saved REAPER project that holds its **opaque plugin state**.

```yaml
executable:   "C:/Program Files/REAPER (x64)/reaper.exe"
launch_flags: [-newinst, -nosplash]   # fresh isolated instance, no splash
render_verb:  -renderproject             # renders, then self-exits
channel_per_voice: true                # voice i -> MIDI channel i+1; separates cloned instances
midi_ppq:     480                       # ticks/QN in the emitted <SOURCE MIDI>
tail_ms:      1500                      # release/hall padding after the last note
render_format: inherit                  # inherit the base project's <RENDER_CFG> | wav24 | wav16
fx_sources:                             # instrument name -> saved .rpp with that instrument's FX state
  bfo_solo_flute: "D:/Downloads/flute.rpp"
reverb_bus:                             # the ONE shared room, configured once (§6.3)
  "D:/IR/baroque_hall.rpp"              # saved aux: ReaVerb+IR (100% wet) + pre-delay + return EQ
```

Keeping the SINE/sampler state **out of the data and only referenced** is
deliberate and permanent: data can never author a plugin's binary state, so that
one configuration stays a human step, once per instrument (§8.2). The
`reverb_bus` is the **same boundary**: the convolution room (ReaVerb + the IR WAV
+ pre-delay + return EQ) is dialled in by ear once and saved as an aux track; the
generator clones that one bus and routes the sends, but never authors the room.
Everything else REAPER needs, the generator writes.

## 3. Instrument mix — the articulation character

Portable (no machine paths). The played length of a note as a fraction of the
gap to the next note in the same voice: `< 1` leaves a re-attack gap, `1`
releases exactly on the next onset. This is where every number tuned by hand
lives. Since 2026-09-29 a fill at or below 1 is the label's length at the note's
reference weight (the mean over its own written grid in the bar): the player's shaping
(`NoteArticulation.shaping`, spec §5.1) plays each note `min(1, fill x shaping)`, so the
metric lift, the phrase-end breath and a leap's detachment survive the fill and the bar
keeps the mean the ear tuned.

A `fill > 1` is a CONNECTION into the next note, overlapping it across a pitch
change (spec §1.1, §5.1). A note is released no later than the voice's next
re-attack of its own pitch, however many notes later that comes (so an adjacent
repeat is ceilinged at 1), because an overlap on one key makes the writer's
`note_on` precede the previous `note_off` and the release silences the new note
(`exordium_played_length._connection_fill`, guarded by
`humanisation.performable.assert_no_stolen_note`). From 2026-09-15 to 2026-09-17 no
fill could exceed 1 (operator ruling, #0382): the patches loaded then had no legato
trigger to glide with, and the render tempered each voice channel with one
pitch-wheel bend, which could not tune two sounding notes. The temperament moved
into the patch (#0469) and the operator lifted the cap. Every shipped label fill
stays at or below 1; the one shipped connection is the cello's `string_ring: 1.5`,
which holds a note the bow crosses UP away from under the next one (the ear asked
for it 2026-09-18, *"i don't hear the bow changing strings when playing broken
chords"*; it landed with the Philharmonia cello 2026-09-28).

```yaml
# data/humanisation/mix/recorder_bass.yaml (M1's bfo_solo_flute numbers)
target: vcsl
articulation:
  legato:     {fill: 0.60}
  staccato:   {fill: 0.20, velocity_boost: 20}
default_fill:   0.40            # a label the instrument does not distinguish
# (no rest_threshold: retired 2026-09-29 -- a written rest is the performance's rest_follows)
```

The label set is the one the performance layer already chooses
(`articulation_label`: legato / tenuto / staccato / non_legato). `fill` and
`velocity_boost` per label is the whole instrument character; a crisp baroque
flute and a broad romantic one differ only in this table.

## 4. Consort — the binding, dynamic roles, and balance

The consort is the single, named selection for *who plays what* (superseding the
genre's inline `instrumentation:`). It assigns an instrument to each voice and defines the
**treatment** of the two structural roles — *lead* (the voice currently carrying
the material) and *duck* (everyone else). It does **not** pin which voice is
which; that is the lead timeline (§5). It is **portable** (no machine paths — the
opaque `fx_source` stays in `reaper.yaml`, §2) and **thin**: each per-voice key
*references* a stem in an existing library; the consort never redefines what
those files own (A007).

```yaml
# data/consorts/sine_recorder_trio.yaml
formation: trio_3             # the ensemble class (data/formations/): parts, bodies, bands
voices:                       # send = depth into the shared room (§6.3); pan is DERIVED (below)
  - {index: 0, part: line_1, instrument: recorder_alto,  profile: recorder, mix: bfo_recorder, send: 0.18}
  - {index: 1, part: line_2, instrument: recorder_tenor, profile: recorder, mix: bfo_recorder, send: 0.22}
  - {index: 2, part: line_3, instrument: recorder_bass,  profile: recorder, mix: bfo_recorder, send: 0.28}
# a row on a multi-actuator instrument (a keyboard) also names its `actuator:` (right_hand / left_hand)
# "who leads when" is NOT configured here — it is read from the composition's
# FunctionSchedule (§5); the consort only defines the lead/duck treatment.
balance:
  ramp_ms: 120                # lead<->duck transition at each handoff; clamped to
                              # fit short spans (§8.4) so a fast stretto never clicks
  lead:                       # the foreground voice in a span
    level_db: 0.0
  duck:                       # every non-leading voice in that span
    depth_db: 3.0             # OWNS the balance: how far UNDER THE LEADING VOICE it sits.
                              # Omit it for the house depth (data/humanisation/balance.yaml).
                              # It was an absolute `level_db: -5.0` until 2026-09-18, which the
                              # static seat was added to -- so one number meant a different
                              # audible depth per seat, and every consort had copied THIS
                              # example without auditioning it (render_mix.md 4.3)
    velocity_trim: 14         # attack BITE only, kept small (§8.5) — not a 2nd fader
    articulation_override:    # and more legato, so it cushions instead of clashing
      default_fill: 1.0       # held right up to the next onset. Never above 1
                              # (#0382, §3): the sustained consorts' former 1.02
                              # overlap glided nothing on today's patches and put
                              # two notes on one tempered channel
      staccato: {fill: 0.55}
# instrument -> data/instruments/*.yaml           (compass/reach — COMPOSE, A005)
# profile    -> data/humanisation/instruments/*.yaml (timing/dynamics — RENDER)
# mix        -> data/humanisation/mix/*.yaml       (played-length fill/bite — RENDER, §3)
```

- The three per-voice references resolve into the three existing libraries. Only
  **`instrument`** (with the row's `part` and `actuator`) crosses the engraving line —
  the loader hands the planner the `FormationBinding` alone (the formation and each
  part's instrument stem and actuator → `scoring_from_formation` → `Scoring`, the
  #0074 compass clamp); `profile` / `mix` / `pan` /
  `balance` reach only the render layer, so they can never perturb the engraved
  notes. The split is enforced at the loader, not by convention.
- **The binding supersedes `instrumentation:`** (operator ruling 2026-06-26; since K1 of
  the parts core the key is refused at brief resolution -- since K12 a retired knob, refused even
  null, its brief field deleted -- and a genre naming no consort
  composes on the default binding, `data/formations/_defaults.yaml`). The genre
  selects `consort: <name>`; the consort's voice order is top-to-bottom, the
  same ordering `instrumentation[i]` meant. The genre still owns **Texture** (`voice_count`,
  simultaneity); the consort owns the **Instrumentation binding** + the mix. They join at
  the voice count, which **must validate equal** — a 3-voice consort on a 4-voice
  genre is an authoring error caught at load, naming both counts.
- Selecting a different consort whose instruments have different compasses (or a
  different voice count) **re-engraves** — an consort is a composition *input*,
  not a render skin swapped over fixed notes. Re-voicing the *same* instruments
  (duck/pan/profile only) leaves the notes byte-identical.
- **`pan` + `send`** are static placement — a voice's seat in the room. `pan` is
  the lateral seat (track pan), and since 2026-09-16 it is **derived, never authored**: a
  global stereo rule places every consort's voices by body count and the formation's body order
  (register order at every shipped consort; the bodies are the formation's since the parts core's K9b) (operator
  rulings "consorts should always be well spread stereo", "Spread by register";
  `docs/Tier4_Specs/render_mix.md` §5.3), and the loader refuses an authored `pan`. `send` is the **depth**: the amount fed to the one
  shared reverb bus (§6.3), more send pushing the voice further back. Neither
  changes with the lead. The close-mic'd samples are dry by design; `send` is the
  only depth cue, so it is the per-voice knob that stages the consort in space.
- **`balance.lead` / `balance.duck`** are the dynamic part. The *leader of a
  span* plays its instrument's articulation at `level_db: 0`; the others are
  ducked `level_db` lower, attack-trimmed, and pushed toward legato so they sink
  under the lead. When the lead hands off (§5), the duck follows in time.
- A voice can be permanently weighted (e.g. a continuo) by giving it a role in
  the lead timeline that never reaches `lead`; no special case is needed.

This is the layer the operator asked for: "instruments going quieter when
another is leading." The *amount* is data (the resolved `depth_db`, authorable per voice, per
consort, per instrument and house-wide); the *timing* is the composition's.

## 5. The lead timeline — who leads when (the high level)

> **Corrected 2026-09-15 — the lead source this section describes no longer exists.** The
> contrapuntal-function model was excised at `86f059ca` (2026-06-28): `FunctionSchedule`, the
> plan's `function_schedule` field and `data/texture/*.yaml` are gone, and its design doc
> `contrapuntal_function_model.md` (cited below) was retired at `6d27e2b8`. The lead timeline is
> now `lead_timeline` (`src/mix/mix_resolve_timeline.py:34`, re-pointed 2026-09-30 at the parts core's WS;
> chosen by `src/mix/resolve.py`'s `_timeline`):
> a phrase's leader is the lead voice of the most recent subject entry. A plan with no entries reads
> its owner schedule (`owner_timeline`) or else its figuration carriers (`carrier_timeline`) instead;
> the old "voice 0 when the plan has no entries" default is refused since the parts core's K3
> (nvoice_parts.md S80, A26; render_mix.md §4.1). `LeadSchedule` stayed. Read every `FunctionSchedule` / `function_schedule` mention
> in this file (§4, §5, §8, §9) as the as-built record, not the live path.

The pivot of the whole model, and it **already exists**. The composition is the
only thing that knows the counterpoint, and it has already drawn the lead: the
**`FunctionSchedule` on the `FormalPlan`** (the contrapuntal-function layer,
`contrapuntal_function_model.md` §3.2, attached at `driver.py`) assigns every
`(voice, phrase)` a function, with **exactly one `lead` per phrase** — a
structural invariant (`FunctionSchedule.__post_init__`: no headless or two-headed
texture). Drawn once in the planner under A005, replayed in the executor:
first-class and deterministic.

Projected through the **phrase grid** (`driver._phrase_bounds`, which partitions
`[0, total)` contiguously), it is a **total, gapless, time-native `(span,
leader)` timeline** — no assembly, no precedence rule, no gaps: every instant has
exactly one lead. The other "sources" are upstream or redundant, not parallel:
`LeadSchedule` is **subsumed** by the function layer (its own docstring says so),
and `entries.lead_voice` is *fed by* `LeadSchedule` upstream. The mix resolver
reads `function_schedule.lead_for(phrase_index)` per phrase and applies
`balance.lead` to the lead, `balance.duck` to the rest.

### The subject-statement exemption (stretto)

The single-lead schedule discards one thing the duck must honour. In a
**stretto**, two voices state the subject at once but only one is the phrase's
`lead` — the other would duck *while stating the subject*. Operator ruling
(2026-06-26): **a voice stating the subject is never ducked**, so a stretto's
piled-up entries all stay foreground (the stretto is the point). The resolver
layers an **exemption mask** over the timeline: any voice inside an entry span
(`FormalPlan.entries[*]`, keyed by its `lead_voice`) is held at `lead` regardless
of its function-schedule role. This is the one real, non-redundant job left for
the entries source — and it requires widening `driver._thematic_spans` to carry
the per-span `lead_voice` it currently drops. (As built, the mask reads the plan's
entries directly, `mix_resolve_timeline.entry_lead_intervals`, not
`driver._thematic_spans` (now `driver_sidecar._thematic_spans`, the humaniser's, which keeps the
claimed bars): render_mix.md §4.2. Since the parts core's WS, 2026-09-30,
`nvoice_parts.md` S10.6 items 150-151, an entry is keyed by its `EntrySpec.sounding_parts`
when set, else its `lead_voice`: a stretto names both parts that sounded its subject, its lead
then the part that answered it -- a woven one the weave deployed since WS, the duetto's and the
invention's since WS2 (items 163-164) -- and both stay un-ducked, which keying on the
planned `lead_voice` alone had not done. Since WS2 the span is the entry's SOUNDING window,
`common.entry_window` (its claimed bars, entered late by `start_offset` and reaching `overhang`
past them, item 165), so a stretto's answer stays un-ducked to its last note.)

Handoffs land on **phrase boundaries** (the function layer's unit); a subject
entering mid-phrase waits for the boundary. Accepted, not fixed — the phrase is
the lead unit.

This is the same fact the dynamics `voice_balance` term already leans on (melody
/ thematic forward); the mix promotes it from a per-note nudge to a **structural,
time-varying level ride**, which is what makes a shared downbeat read as "the
flute leads, the others accompany" rather than three equal attacks.

## 6. Realisation — abstract intent to MIDI / REAPER

The mix produces, per voice, two new things on top of the performance layer's
`dynamic` curve:

1. **A mix-level curve** (the duck). A second `ControlCurve` per voice — reusing
   the performance layer's breakpoint machinery — stepping between `lead` and
   `duck` `level_db` along the lead timeline, ramping over `balance.ramp_ms` at
   each handoff (clamped to fit short spans, §8.4), not a click. Realised
   target-agnostically: a `level_cc` (CC7 volume) for a MIDI target, or a
   **track-volume automation envelope** written into the generated `.rpp` for the
   REAPER host. The performance `dynamic` (CC1) is the *player's* shaping; this
   level is the *mixer's* — orthogonal, multiplied at the engine.
2. **Per-span articulation + velocity** already realised by the played-length
   phrasing (`_apply_played_length`, formerly `_apply_keyswitch_phrasing`), now
   reading `fill`/`trim` from the instrument + the active role instead of
   constants -- for every consort render, not only keyswitch targets (operator
   2026-07-09).

`pan` is a static track pan (VOLPAN) in the generated project. Nothing in 1–2 is
new MIDI vocabulary — it is the existing curve/keyswitch emitter parameterised
by data.

### 6.3 The shared reverb bus (depth staging)

The close-mic'd library is deliberately dry; the job is to seat every instrument
in **one coherent virtual space**. Coherence is the whole point, so the room is a
**single shared reverb instance fed by all voices** — never a reverb per track,
which renders several incompatible rooms. The generator realises this as REAPER
routing, reusing the configure-once boundary (§2, §8.2):

1. **One aux track, cloned from `reverb_bus`.** The saved bus carries ReaVerb +
   the convolution IR at **100% wet**, a **pre-delay** (~20–40 ms, keeping the dry
   attack clear so the sound doesn't turn to mush), and a **return EQ** (high-pass
   ~150–250 Hz, gentle top roll-off — so the tail sits behind the instruments and
   low rumble doesn't build). The generator copies that bus verbatim and strips
   its identity exactly like a voice track; it never authors the room.
2. **A send per voice, not an insert.** Each voice track keeps its dry signal and
   feeds the aux through a REAPER send (`AUXRECV` on the bus, referencing the
   voice track) at the voice's `send` level. **Send amount is the depth control** —
   more send pushes a voice further back. Dry stays on the track; wet lives only
   on the bus.

The **invariant** is structural, the analogue of "one lead per phrase": exactly
one reverb bus per render, every voice routed to it. The generator asserts it;
the data cannot ask for a per-track room. Like the level ride, this is render-only
(post-engraving) — it changes no notes.

**Which** room that one bus is, is selected per consort (finding 0323): a consort
names `reverb_room: <name>` and the host resolves it through `reaper.yaml`'s
`reverb_rooms` map (name → committed bus `.rpp`), falling back to the default
`reverb_bus` when it names none. The organ consort selects the Lady Chapel room; a
chamber consort omits the field and gets St Margaret's. Only the SELECTION moves to
the consort — the single-instance invariant above is untouched, and each room's IR
path stays baked in its own saved bus (the configure-once boundary, §8.2). `reverb_room`
is a whole-consort render field, so it rides `ConsortMix`, never the planner's `FormationBinding`.

## 7. Determinism

Every value is data and every input (the composition, the lead timeline) is
deterministic, so a piece + a set of four descriptors renders identically every
time — the mix sits past the A005 engraving boundary like the rest of the
performance layer, but stays pinnable. The lead timeline is a pure function of
the FormalPlan; the duck is a pure function of the timeline and the consort.

## 8. What the goal requires that this design does not yet solve

Stated up front (CLAUDE.md "Designing"). Build-blocking gaps first, then the
decisions to pin, then what is deliberately out of scope.

1. **Per-voice instruments — the consort is the binding, but two consumers
   still assume one instrument.** Resolved shape (operator ruling 2026-06-26):
   `data/consorts/<name>.yaml` is a first-class bundle that **supersedes**
   `instrumentation:` and is *split at the loader* across the A005 line — the `instrument`
   stems feed the planner's `Scoring`/compass clamp (compose), the `profile` /
   `mix` / `pan` / `balance` feed the render layer (§4). What that resolution does
   *not* yet build:
   - **The bundle, the loader-split, and the count guard.** There is no consort
     loader yet, no `consort:` key on the genre, and nothing validates
     `len(voices) == voice_count`. The split must be machine-enforced (the planner
     receives the `instrument` stems *only*, never a render field) or a careless
     consumer breaks byte-reproducibility. This is the composition-side half and
     it precedes the host half.
   - **`reaper_render.py` clones one prototype, not N.** The host generator picks
     the *first* `<TRACK>` (`_find_first_track`) and `_clone`s that single
     prototype across every voice (`build_project`, the
     `_voice_track_node(prototype=prototype, …)` loop). Per-voice instruments need
     the prototype chosen **per voice** — parse one base project/template per
     distinct instrument from the host's `fx_sources` map and key it in as
     `prototype_for(instrument_of(voice_i))`, not clone one N times.

   Until both land the consort is the BFO trio's degenerate case (one
   instrument); the count guard is what makes a mixed consort fail loud rather
   than silently mono-timbre every voice on voice 0. §9 M4b.
   **[2026-09-16]** Both landed (render_mix.md §2.1, §5.5). The clone-one path survived
   only as the consort-less `--template` route, which is now deleted by operator ruling
   (#0412): every render names a consort.

2. **The opaque plugin state stays human — and the copy-not-author mechanism is
   what makes that safe.** `fx_sources` references a saved project per instrument
   because the sampler's binary state — the `<FXCHAIN>` base64 chunk — can never
   be authored as data. The generator only ever *copies* that chunk verbatim and
   strips the per-instance identity around it (`_strip_leaf_lines(track, "FXID")`
   and resetting the header to a bare `<TRACK>` so REAPER reassigns the GUID),
   which is exactly what lets cloned/per-voice instances coexist without
   colliding. Permanent boundary, not a TODO — data drives everything except that
   one human setup.

3. **The lead timeline — resolved: it already exists; the residual is the
   stretto exemption.** The earlier framing here (no first-class timeline;
   assemble from `lead_schedule > entries > thematic`; spec the stretto and gap
   ambiguities) was wrong. The timeline *is* `FormalPlan.function_schedule ×
   phrase grid` (§5): first-class, drawn under A005, gapless, and **one lead per
   phrase by construction** — so the gap ambiguity dissolves and the two-headed
   ambiguity is resolved upstream by the planner. Today's duck still pivots on the
   static pin `is_lead = (ch == _LEAD_VOICE_CHANNEL == 0)`; M3 replaces that with
   the schedule. What remains to build/spec:
   - **Widen `driver._thematic_spans` to carry `lead_voice`.** It returns
     `(start, end)` only today; the stretto exemption needs the per-span leader.
     (Not built: the mask reads the plan's entries directly, over each entry's own
     sounding window, never the humaniser's thematic spans -- the subject-statement
     exemption above, render_mix.md §4.2.)
   - **The stretto exemption mask** (operator ruling 2026-06-26: keep both
     subject-voices un-ducked). The resolver holds any voice stating an entry's
     subject at `lead` over that entry's sounding window, overriding the
     function-schedule duck. Falsifiable: a stretto fixture where the second entry
     is *not* ducked.
   - **Phrase-granularity is accepted, not fixed.** Handoffs land on phrase
     boundaries; a subject entering mid-phrase waits for the boundary. The phrase
     is the lead unit, so this is a documented property, not a defect.

4. **The handoff ramp — resolved: data field + clamp (agreed 2026-06-26).** The
   lead↔duck transition is the consort field `balance.ramp_ms` — milliseconds,
   tempo-independent like `tail_ms` / `chord_roll_ms` — with an obvious default.
   The resolver clamps the *effective* ramp at each handoff so it can never exceed
   the span it sits in: a handoff gives each side **at most half the shorter
   adjacent span**, so two adjacent handoffs can never overlap and every span
   keeps a flat plateau at its target level. A fast stretto handoff just gets a
   proportionally shorter (steeper) ramp — never a click, never an overshoot. The
   invariant (ramp fits, plateau preserved, no overlap) is the contract; the exact
   half-span constant is a Tier4 detail. Part of §9 M3.

5. **The duck's three attenuators — resolved: one owner each (agreed
   2026-06-26).** A ducked note is potentially attenuated three ways — note-on
   velocity (`velocity_trim`), mix level (`duck.depth_db`), and the player's own
   `dynamic` curve — and on a SINE keyswitch target both velocity and CC1 move
   perceived loudness (CC1 = dynamics on SINE), so naively they compound to
   inaudible. Ownership rule:
   - **`depth_db` owns balance.** The lead/accompaniment loudness relief is
     delivered *entirely* by the mix-level ride. To change the balance, change
     `level_db` and nothing else.
   - **`velocity_trim` owns attack bite only.** It softens the ducked voice's
     attack transient so a shared downbeat does not clash — a small nuance, *not*
     how the voice is made quieter. On an engine where velocity also moves
     loudness (SINE) it is bounded small, so its incidental loudness is seasoning,
     not a second fader.
   - **the `dynamic` (CC1) curve owns shape.** The player's phrase/crescendo
     shaping; the duck never writes it. Level multiplies against it at the engine
     (§6.1), orthogonal.

   Build consequence: today's hardcoded duck is `velocity_trim` + articulation
   only, with **no level ride at all**. So M3 does not *add* `level_db` on top of
   the approved BFO balance — it **re-apportions**: the balance cut moves into
   `level_db` while `velocity_trim` drops to a bite nuance, so the ear-approved
   total duck is preserved, not doubled. Ear-gated. (This ownership split is also
   why item 7 leans away from CC7 — CC7 would re-enter the loudness contest.)

6. **Reverb — now in scope: one shared convolution send bus (operator ruling
   2026-06-26, reversing the earlier deferral).** The room is realised as a single
   shared ReaVerb aux fed by per-voice sends (§6.3), with `send` as the depth knob
   (portable consort data) and the saved `reverb_bus` carrying the IR + pre-delay
   + return EQ (host, configure-once — Option A, reusing the §8.2 boundary). What
   this still needs built:
   - **`reaper_render.py` grows the bus + send topology.** Today it only writes
     voice tracks; it must clone `reverb_bus` as one extra aux and emit an
     `AUXRECV` per voice at the voice's `send` level — the first time the generator
     touches REAPER track-send routing.
   - **The single-bus invariant is asserted, not optional.** Exactly one reverb
     aux per render; the generator rejects any attempt at a per-track room.
   - **`send` joins the portable consort schema** (next to `pan`); its unit
     (0..1 fraction vs send-dB) is a Tier4 pin. Pre-delay / EQ stay baked in the
     saved bus, not data (the Option-A trade).

7. **Level realisation is a choice to pin.** CC7 volume vs a written track
   automation envelope: CC7 is target-agnostic but can fight an engine's own gain
   staging (and on SINE joins the loudness contest of item 5); a track envelope
   (`<VOLENV>` in the generated `.rpp`) is exact for the REAPER path but
   REAPER-only. Recommendation: **track-volume automation for the REAPER host** —
   exact, visible, and outside the CC loudness contest; CC7 only if a non-REAPER
   MIDI target ever needs it.

## 9. Staged build (each stage data-validated and ear-gated)

- **M0 — descriptors + loader (the split point).** The new schemas + a validated
  loader (defensive against faulty YAML), wired to nothing. The loader is where
  the consort is split across the A005 line — it must expose the `instrument`
  binding and the render facet through *separate* surfaces so the planner can
  never reach a render field. Falsifiable: the loader rejects a bad fill / unknown
  role / missing instrument / `len(voices) != voice_count`.
- **M1 — instrument mix replaces the constants.** Move the `_KS_*` fills /
  boost / rest-threshold out of `exordium_writer.py` into
  `mix/bfo_solo_flute.yaml`; the keyswitch phrasing reads the instrument. Byte
  reproduction of the current BFO render proves the move is faithful.
- **M2 — consort supersedes `instrumentation:` (binding + pan + fixed lead).** The genre
  selects `consort: <name>`; the binding facet feeds `Scoring` (so the existing
  consort path / compass clamp is driven by the consort, not the inline
  `instrumentation:`), and the render facet wires voices → pan + a *static* lead voice
  (today's `voice 0`) with the lead/duck treatment. The existing `instrumentation:` corpus
  must byte-reproduce when expressed as an equivalent consort (the migration is
  faithful), and the count guard rejects a mismatched pairing. Proves the binding
  and the role machinery before the timeline.
- **M3 — the lead timeline.** Replace the static `_LEAD_VOICE_CHANNEL` pin with
  `FormalPlan.function_schedule × phrase grid` into the dynamic duck level ride,
  plus the entry-span stretto exemption (§5). Falsifiable: a stretto fixture where
  neither subject-voice ducks. Audible test: the lead hands off at phrase
  boundaries; the accompaniment ducks under whoever holds the subject.
- **M4 — `reaper.yaml` + the host generator.** `reaper_render.py` reads
  `reaper.yaml`, writes the level automation + pan, and (M4b) supports per-voice
  base tracks (§8.1).
- **M5 — the shared reverb bus (§6.3).** `reaper_render.py` clones `reverb_bus`
  as one aux and emits an `AUXRECV` per voice at its `send` level. Falsifiable:
  the generator asserts exactly one reverb aux and rejects a per-track room; a
  fixture with two voices at different `send` levels lands them at different
  depths in the *same* room. Ear test: one coherent space, instruments staged
  front-to-back by send, dry attacks intact.

`render_mix_model.md` pins the contracts; the field-level specs live in the
companion `docs/Tier4_Specs/render_mix.md` (ratified alongside this design).
