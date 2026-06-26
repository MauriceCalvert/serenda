# Render Mix Model — instrument, ensemble, and the REAPER host

Status: DESIGN (2026-06-26). Builds on `docs/Tier3_Design/performance_render_model.md`
(the target-agnostic performance layer) and `docs/Tier4_Specs/performance_render.md`.
This document adds the **mix**: how a *specific instrument* articulates, how the
*voices of an ensemble* sit together, and how the whole thing is driven to audio
through **REAPER**. It is the data model behind the BFO solo-flute consort tuning
done by hand on 2026-06-26, generalised so every knob is data (A003), not code.

## 0. Why (the felt problem)

Two things forced this.

1. **The mix is hardcoded.** The note-length fills (legato / non-legato /
   staccato), the staccato velocity bite, the accompaniment softening — every
   one was a constant in `exordium_writer.py`, tuned by re-editing Python and
   re-rendering. New instruments, new ensembles, and even a different taste on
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

So the mix is two data layers (instrument character, ensemble relationships)
plus a host adapter (REAPER), and the ensemble layer's balance is **driven by
the composition's lead timeline**, not pinned per voice.

## 1. Four orthogonal axes

A render is the composition of four independent descriptors. Each answers one
question; none overlaps. Collapse any two and a change in one forces edits in
the other.

| Axis | File | Answers | Varies per |
|---|---|---|---|
| **Target** *(exists)* | `data/humanisation/targets/<engine>.yaml` | what MIDI dialect the engine speaks (dynamic CC, keyswitch map, chord roll) | render engine |
| **Instrument mix** *(new)* | `data/humanisation/mix/<instrument>.yaml` | how this instrument *articulates* (note lengths, staccato bite) | instrument-in-a-library |
| **Ensemble mix** *(new)* | `data/humanisation/ensembles/<name>.yaml` | how the voices *sit together* (lead/duck treatment, pan) | ensemble |
| **REAPER host** *(new)* | `reaper.yaml` | how to drive REAPER to audio, and where the opaque plugin state lives | machine |

The separation is real, not bureaucratic: a BFO flute and a Spitfire flute speak
different CC/keyswitch *dialects* (target) yet may *articulate* alike
(instrument); the same flute *leads* in a solo and *cushions* in a trio
(ensemble, not instrument); and none of that is about REAPER (host). A BFO flute
on Hauptwerk would change only the target; voicing it as a quartet instead of a
trio would change only the ensemble.

## 2. `reaper.yaml` — the host port (A006)

The only machine-specific file. It is the adapter to REAPER (the infrastructure
the domain must not import): the executable, the headless render verb, the MIDI
encoding conventions, and — critically — the map from an *instrument name* to the
saved REAPER project that holds its **opaque plugin state**.

```yaml
executable:   "C:/Program Files/REAPER (x64)/reaper.exe"
launch_flags: [-newinst, -nosplash]   # fresh isolated instance, no splash
render_verb:  -renderproject           # renders, then self-exits
channel_per_voice: true                # voice i -> MIDI channel i+1; separates cloned instances
midi_ppq:     480                       # ticks/QN in the emitted <SOURCE MIDI>
tail_ms:      1500                      # release/hall padding after the last note
render_format: inherit                  # inherit the base project's <RENDER_CFG> | wav24 | wav16
fx_sources:                             # instrument name -> saved .rpp with that instrument's FX state
  bfo_solo_flute: "D:/Downloads/flute.rpp"
```

Keeping the SINE/sampler state **out of the data and only referenced** is
deliberate and permanent: data can never author a plugin's binary state, so that
one configuration stays a human step, once per instrument (§8.2). Everything
else REAPER needs, the generator writes.

## 3. Instrument mix — the articulation character

Portable (no machine paths). The played length of a note as a fraction of the
gap to the next note in the same voice: `< 1` leaves a re-attack gap, `> 1`
overlaps and triggers a sustained library's Mono legato glide. This is where
every number tuned by hand lives.

```yaml
# data/humanisation/mix/bfo_solo_flute.yaml
articulation:
  legato:     {fill: 0.60}
  non_legato: {fill: 0.40}
  tenuto:     {fill: 0.55}
  staccato:   {fill: 0.20, velocity_boost: 20}
default_fill:   0.40            # unlabelled / unknown
rest_threshold: 0.30           # gap-after > this*inter_onset = a real rest; keep the natural attack
```

The label set is the one the performance layer already chooses
(`articulation_label`: legato / tenuto / staccato / non_legato). `fill` and
`velocity_boost` per label is the whole instrument character; a crisp baroque
flute and a broad romantic one differ only in this table.

## 4. Ensemble mix — voices, dynamic roles, balance

The ensemble assigns an instrument to each voice and defines the **treatment**
of the two structural roles — *lead* (the voice currently carrying the material)
and *duck* (everyone else). It does **not** pin which voice is which; that is the
lead timeline (§5).

```yaml
# data/humanisation/ensembles/sine_consort_trio.yaml
voices:
  - {index: 0, instrument: bfo_solo_flute, pan: -0.2}
  - {index: 1, instrument: bfo_solo_flute, pan:  0.2}
  - {index: 2, instrument: bfo_solo_flute, pan:  0.0}
lead_source: entries          # where "who leads when" comes from (§5): entries | lead_schedule | thematic
balance:
  lead:                       # the foreground voice in a span
    level_db: 0.0
  duck:                       # every non-leading voice in that span
    level_db: -5.0            # drop back in the mix
    velocity_trim: 14         # softer attack (loudness still rides the dynamic CC)
    articulation_override:    # and more legato, so it cushions instead of clashing
      default_fill: 1.02      # overlap -> glide
      staccato: {fill: 0.55}
```

- **`pan`** is static placement (a voice's seat on the stage), realised as the
  track's pan; it does not change with the lead.
- **`balance.lead` / `balance.duck`** are the dynamic part. The *leader of a
  span* plays its instrument's articulation at `level_db: 0`; the others are
  ducked `level_db` lower, attack-trimmed, and pushed toward legato so they sink
  under the lead. When the lead hands off (§5), the duck follows in time.
- A voice can be permanently weighted (e.g. a continuo) by giving it a role in
  the lead timeline that never reaches `lead`; no special case is needed.

This is the layer the operator asked for: "instruments going quieter when
another is leading." The *amount* is data (`duck.level_db`); the *timing* is the
composition's.

## 5. The lead timeline — who leads when (the high level)

The pivot of the whole model. A **lead timeline** is a list of `(span, leader)`
over the piece: at each moment, which voice carries the material. It is **read
from the composition, never invented by the mix**, because the composition is
the only thing that knows the counterpoint:

- **Imitative entries.** `FormalPlan.entries[*]` already carry `lead_voice`,
  `bar`, and `entry_bars` — a clean `(span, leader)` per subject statement.
- **Episodes.** The texture LeadSchedule (round_robin / woven) assigns the lead
  through episodes; its output is the same `(span, leader)` shape.
- **Thematic spans.** `driver._thematic_spans` already marks where a voice
  states the subject (used today by the dynamics balance term) — the coarse
  fallback when a finer schedule is absent.

The mix resolver builds one timeline from these, then, per voice per span,
applies `balance.lead` if that voice is the span's leader and `balance.duck`
otherwise. The `lead_source` field selects the finest available source.

This is the same fact the dynamics `voice_balance` term already leans on (melody
/ thematic forward); the mix promotes it from a per-note nudge to a **structural,
time-varying level ride**, which is what makes a shared downbeat read as "the
flute leads, the others accompany" rather than three equal attacks.

## 6. Realisation — abstract intent to MIDI / REAPER

The mix produces, per voice, two new things on top of the performance layer's
`dynamic` curve:

1. **A mix-level curve** (the duck). A second `ControlCurve` per voice — reusing
   the performance layer's breakpoint machinery — stepping between `lead` and
   `duck` `level_db` along the lead timeline (with a short ramp at each handoff,
   not a click). Realised target-agnostically: a `level_cc` (CC7 volume) for a
   MIDI target, or a **track-volume automation envelope** written into the
   generated `.rpp` for the REAPER host. The performance `dynamic` (CC1) is the
   *player's* shaping; this level is the *mixer's* — orthogonal, multiplied at
   the engine.
2. **Per-span articulation + velocity** already realised by the keyswitch
   phrasing (`_apply_keyswitch_phrasing`), now reading `fill`/`trim` from the
   instrument + the active role instead of constants.

`pan` is a static track pan (VOLPAN) in the generated project. Nothing here is
new MIDI vocabulary — it is the existing curve/keyswitch emitter parameterised
by data.

## 7. Determinism

Every value is data and every input (the composition, the lead timeline) is
deterministic, so a piece + a set of four descriptors renders identically every
time — the mix sits past the A005 engraving boundary like the rest of the
performance layer, but stays pinnable. The lead timeline is a pure function of
the FormalPlan; the duck is a pure function of the timeline and the ensemble.

## 8. What the goal requires that this design does not yet solve

Stated up front (CLAUDE.md "Designing").

1. **Per-voice instruments.** The schema supports `flute / clarinet / bassoon`
   per voice (each names its own `mix/<x>.yaml` and `fx_source`), but
   `reaper_render.py` currently *clones one* configured track across voices. It
   must instead instantiate a *different* base track per voice — the in-place /
   multi-base path. Until then the ensemble is restricted to one instrument
   (the BFO trio's degenerate case).
2. **The opaque plugin state stays human.** `fx_sources` references a saved
   project per instrument; the sampler's binary state can never be authored as
   data. This is a permanent boundary, not a TODO — the data drives everything
   except that one setup.
3. **The lead timeline is not yet a first-class composition output.** The pieces
   exist (`entries.lead_voice`, the LeadSchedule, thematic spans) but there is no
   single `lead_timeline` artifact on the `FormalPlan`/sidecar. The resolver
   must either consume a new first-class timeline (cleanest) or assemble one from
   the three sources (with the precedence `lead_schedule` > `entries` >
   `thematic`). Assembling it is where the ambiguity (overlapping leaders, gaps
   between sections) lives, and must be specced before build.
4. **Reverb / FX sends are out of scope here** (operator decision: level + pan,
   not bus routing). A later ensemble could add per-voice sends, but that pulls
   REAPER bus/track-send topology into the generator and is deferred.
5. **Level realisation is a choice to pin.** CC7 volume vs a written track
   automation envelope: CC7 is target-agnostic but can fight an engine's own
   gain staging; track automation is exact for the REAPER path but REAPER-only.
   The spec must choose (recommendation: track-volume automation for the REAPER
   host — exact and visible; CC7 only if a non-REAPER MIDI target needs it).

## 9. Staged build (each stage data-validated and ear-gated)

- **M0 — descriptors + loader.** The three new schemas + a validated loader
  (defensive against faulty YAML), wired to nothing. Falsifiable: the loader
  rejects a bad fill / unknown role / missing instrument.
- **M1 — instrument mix replaces the constants.** Move the `_KS_*` fills /
  boost / rest-threshold out of `exordium_writer.py` into
  `mix/bfo_solo_flute.yaml`; the keyswitch phrasing reads the instrument. Byte
  reproduction of the current BFO render proves the move is faithful.
- **M2 — static ensemble (pan + fixed lead).** Voices → instruments, pan, and a
  *static* lead voice (today's `voice 0`) with the lead/duck treatment. Proves
  the role machinery before the timeline.
- **M3 — the lead timeline.** Consume `entries.lead_voice` (+ episodes) into the
  dynamic duck level ride. The audible test: the lead audibly hands off; the
  accompaniment ducks under whoever holds the subject.
- **M4 — `reaper.yaml` + the host generator.** `reaper_render.py` reads
  `reaper.yaml`, writes the level automation + pan, and (M4b) supports per-voice
  base tracks (§8.1).

`render_mix_model.md` pins the contracts; the field-level specs land in a Tier4
companion once this design is ratified.
