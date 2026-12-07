# Spec — Render Mix (instrument / consort / host)

Start with the patch, the instrument mix, the consort and the REAPER host. Together they describe how the performance MIDI becomes sound. The field rules below give the contract for each of those inputs.

Design: `docs/Tier3_Design/render_mix_model.md` (RATIFIED 2026-06-26). This spec
pins the field-level data contracts, the lead-timeline resolver, and the
realise-to-REAPER rules. Normative where it says MUST; everything is **defensive
against faulty external YAML** (CLAUDE.md Coding — obvious defaults, else throw
with a message that makes the fix obvious).

The render-mix layer adds three descriptors to the existing **target** descriptor
(`docs/Tier4_Specs/performance_render.md`). Since 2026-09-29 the instrument mix NAMES the target
its patch speaks (§1), so no edge takes a target from the operator:

| descriptor | file | crosses A005? |
|---|---|---|
| instrument mix (§1) | `data/humanisation/mix/<instrument>.yaml` | no — render-only |
| consort (§2) | `data/consorts/<name>.yaml` | **the `instrument` binding does**; the rest is render-only |
| REAPER host (§3) | `reaper.yaml` | no — machine adapter (A006) |

All values below are a pure function of the composition + the four descriptors;
no RNG in this layer (§7). The engraved `.note` and the CP-SAT snapshot are
untouched by every rule here — the mix is post-engraving.

---

## 1. Instrument mix (`data/humanisation/mix/<instrument>.yaml`)

The articulation character: played note length as a fraction of the gap to the
next onset in the same voice. Portable — no machine paths. Since 2026-09-29 (the
Philharmonia cello landing, phase A) a fill at or below 1 is the label's length at the
note's REFERENCE weight — the mean over its own written grid in the bar — and each note
plays `min(1, fill x shaping)`, the performance's shaping (§5.1) lifting the weak beats,
breathing at a phrase end and detaching a leap; over a bar of one note value the fill
keeps the mean the ear tuned. A fill above 1 (a connection, the string ring) plays as
authored. An instrument's `treble_fill` (2026-11-16, `mix.mix_treble_fill`) raises a connection
fill with pitch -- itself at and below `from_key`, the block's `fill` at and above `to_key`,
linear between -- before the shaping and the re-attack ceiling; a detached fill is untouched.
The piano's treble holds its key longer because its strings die sooner.

```
ArticFill = frozen dataclass:
    fill:           Fraction          # > 0; played length / inter-onset
    velocity_boost: int = 0           # >= 0; added to note_on velocity (lead only)

InstrumentMix = frozen dataclass:
    name:           str
    target:         RenderTarget      # REQUIRED: the MIDI dialect this patch speaks (`target:`)
    by_label:       dict[str, ArticFill]   # label -> fill; labels ⊆ ARTIC_LABELS
    default_fill:   Fraction          # a label the instrument does not distinguish
    keyswitch:      dict[str, int]    # the patch's own switch keys; label -> MIDI note
    accompanying_registration: str | None  # mix stem of the LIGHTER registration played when it
                                      # accompanies solo instruments (§5.3); None = this mix everywhere
    duck_depth_db:  float | None      # this INSTRUMENT's duck depth under the leader (§2, §4.3);
                                      # None = the consort's / house depth applies
    string_ring:    StringRing | None # the ring on a string CROSSING; None = rings nothing
    high_shelf:     HighShelf | None  # the post-sampler high-shelf (mix.mix_tone_shelf: freq_hz, non-zero
                                      # gain_db); timbre only; None = no shelf
    treble_fill:    TrebleFill | None # a connection fill rising with pitch; None = flat
    fixed_registration: bool = False  # an organ registration: a static seat, no role gain or role
                                      # articulation (§5.3, "Held accompaniment"); `organ` sets it

StringRing = frozen dataclass (mix.mix_string_ring):
    instrument:     str               # the mix stem, whose instrument file holds the strings
    fill:           Fraction          # > 1 and <= MAX_FILL; the fill on an UPWARD crossing
    geometry:       StringGeometry    # the instrument's own string set
    open_strings:   OpenStrings | None  # the `open_strings` block; None = the mix authors none

OpenStrings = frozen dataclass (mix.mix_open_strings, 2026-09-29):
    enabled:         bool             # THE PER-INSTRUMENT SWITCH; off = the block changes nothing
    ring_either_way: str              # open_strings (unfretted) | every_note (fretted)
    ring_either_way_fill: Fraction    # > 1 and <= the StringRing's fill; the ring on a DOWNWARD
                                      # crossing off such a string (2026-09-30)
    resonance:       SympatheticResonance

SympatheticResonance = frozen dataclass (mix.mix_open_strings):
    decay_s:        float             # T60 at a string's fundamental, 0.01..10 s
    decay_high_s:   float             # T60 at decay_high_hz, 0.01..decay_s
    decay_high_hz:  float             # 20..20000 Hz
    level_db:       float             # a steady partial ON a string's fundamental is answered
                                      # this far under itself; -120 <= level_db < 0
```

**The open strings** (`open_strings`, the operator's queue of 2026-09-28, built 2026-09-29;
`docs/Tier5_Guides/bowed_string_dynamics.md` §8.2 holds the measurements). Switched on, two
things change, both from the instrument's own string set: a note on a string NOTHING DAMPS rings
whichever way the bow crosses away from it (`ring_either_way: open_strings` -- an open string on an
unfretted fingerboard, the fingertip damping a stopped note, which keeps the upward-only rule;
`every_note` -- any note of a fretted instrument, the fret terminating the string as the nut does),
at `string_ring` crossing up and at the block's own `ring_either_way_fill` crossing down (2026-09-30,
the operator's *"more subtle"*: a downward ring sounds over the line, so it is never the longer; the
cello's is 1.25 against its 1.5), and the render adds a sympathetic resonator bank on the voice's
track (§5.7). Every
instrument's switch lands OFF and is turned on only after the operator has heard that instrument
with it: the cello's is ON since 2026-09-30 (his *"approved"*, bowed_string_dynamics.md §8.4), every
other instrument's is off (the violin later, with special care). A switched-off block changes no
byte of any render; a switched-on one changes no `.note` -- only the played lengths and the sound.

**The ring of the string the bow leaves** (`string_ring`, operator ear 2026-09-18: *"i
don't hear the bow changing strings when playing broken chords"*). A bowed note does not
stop when the bow leaves it: the string goes on vibrating until the hand takes it again,
so a broken chord — bowed UP across the strings — leaves its bass note sounding under
the figure above. That ring is why one line on a cello reads as two voices; without it an
arpeggio is a chain of separate dabs. A note the bow crosses UP away from therefore plays
`string_ring` (a connection fill, > 1) instead of its label's fill.

**Upward only** (the same ear, same day, on a render that rang across every crossing:
*"mushy... the other strings sound like an electronic synthesiser"*). A ring left on a
HIGHER string sits on top of the line instead of under it, is the shortest and most
quickly damped, and on a sampled instrument beats against the note above it — chorus, the
synthetic tell. Measured on the solo prelude of the deleted weave engine (2026-09-18, the
record the rule was chosen on): every crossing gave 440 rings, 307 of them on the top two
strings; upward only rang 197, 2.3 a bar, none above G3. On the passage engine's C3
preludes (2026-09-28) upward only is 3.4–5.1 crossings a bar, every one starting on the C,
G or D string; the F minor seed 1006 the operator heard and landed rings 89 of its 295 notes.
Three pairs
therefore keep their label's fill — one string (the finger stops what the bow is already
sounding), a hand shift along one string (the bow never left it), and a crossing down.

Which string a note is stopped on is **not** a render opinion: `mix.mix_string_ring` reads
the instrument's own authored string set (`data/instruments/<stem>.yaml`,
`reach.method: strings`) and `playability_string_geometry.string_left_ringing` answers from
it — the highest string a pitch lies at or above, which is forced in the low register where
the ring lives. The string set travels inside the `StringRing`, so it is present exactly
when the ring is. Absent on
every plucked, struck and blown instrument: nothing rings behind them.

`ARTIC_LABELS = {legato, tenuto, staccato, non_legato}` — the set the performance
layer already chooses (`articulation_label`; the set is `common.constants.ARTICULATION_LABELS`).
The M1 `bfo_solo_flute.yaml` reproduced the writer's then constants exactly (§8): legato
0.60, non_legato/default 0.40, tenuto 0.55, staccato 0.20 + boost 20 (and a
`rest_threshold` 0.30, retired 2026-09-29, below); that file no longer ships -- the recorder
mixes carry its legato, staccato and default numbers.

### 1.1 Validation (falsifiable — a fixture MUST exist that each rejects)

- every `fill` > 0; a `fill <= 0` throws naming the label (a zero-length note is
  never intended — a written rest is the performance's `rest_follows` (§5.1), not `fill: 0`).
- `fill` MUST be `<= MAX_FILL` (= 2.0): above that a fill is an authoring slip, not an
  overlap. One refusal (`mix.mix_fill.assert_fill`) guards every fill the render reads.
  (The ceiling was 1.0 from 2026-09-15 to 2026-09-17, #0382: the render's per-channel
  temperament bend could not tune a note held into the next. The temperament is tuned
  into the patch since #0469, and the operator lifted the cap.)
- `velocity_boost` in `0..MIDI_DATA_MAX`; default 0.
- every key in `by_label` ∈ `ARTIC_LABELS`; an unknown label throws naming it and
  listing the legal set (A003 drift guard).
- `default_fill` > 0 and `<= MAX_FILL`.
- (2026-09-29) a key the schema does not name is refused, naming it — `rest_threshold`
  among them: it was a fraction of the PERFORMED gap above which the render took a note for
  one followed by a rest, and the performed gap already holds the gate and the rubato, so a
  note in a ritardando read as a rest (the ported #0487). Whether a written rest follows is
  the score's fact, carried by the performance (`NoteArticulation.rest_follows`).
- `string_ring`, when authored, is `> 1` and `<= MAX_FILL`: at or below 1 the note stops
  at the next onset and rings nothing, which is not a ring but a mis-authored fill. It is
  loaded as one `StringRing` that carries its string set, and a `string_ring` on a mix stem whose instrument
  declares no `strings` actuator throws naming the file it looked for (it would ring
  nothing, silently).
- (2026-09-29) `open_strings`, when authored, requires `string_ring` (the open strings ring for the
  string's own length) and holds exactly `enabled`, `ring_either_way`, `ring_either_way_fill`,
  `resonance`; `enabled` is a bool (the switch is never a default), `ring_either_way` one of
  `open_strings` / `every_note`, `ring_either_way_fill` a fill (`mix.mix_fill`) above 1 and no longer
  than `string_ring` (2026-09-30),
  `resonance` exactly its four numbers inside the resonator's slider ranges above (REAPER would
  clamp a value outside them without a word) with `decay_high_s <= decay_s` and `level_db < 0`,
  and the instrument has at most `SYMPATHETIC_STRING_SLOTS` (6) strings. Fixtures:
  `tests/open_strings_test.py`.
- a missing `by_label` entry for a label ⇒ `default_fill` (not an error — the
  instrument simply does not distinguish that label).
- (2026-09-29) `target:` is REQUIRED, a `data/humanisation/targets/` stem; a missing or empty
  one throws naming the key and the directory, an unknown one the loader's not-found. The mix
  stems are exactly `reaper.yaml`'s fx_sources, one mix per patch, which is why the patch's
  dialect is declared here.
- `keyswitch` is present EXACTLY when `target.artic_mode == "keyswitch"` (a map on a
  duration patch would sound its keys as notes; a keyswitch patch with none plays its default
  switch throughout), and a map names EVERY label in `ARTIC_LABELS` (a missing label would
  play whichever switch latched last). Fixtures: `tests/instrument_mix_test.py`.

---

## 2. Consort (`data/consorts/<name>.yaml`)

The single named selection for *who plays what* + how the voices sit together.
**Supersedes** the genre's inline `instrumentation:` (operator ruling 2026-06-26; the key is
refused at brief resolution since K1 of the parts core): a genre names `consort: <name>` and this
file is the source of truth for the binding. A genre naming no consort composes on the default
binding (`data/formations/_defaults.yaml`: harpsichord, formation `keyboard_2`).

```
ConsortVoice = frozen dataclass:
    index:      int          # 0-based voice slot = the formation's part index (= old instrumentation[i])
    part:       str          # the formation part this row binds, row i = part i (COMPOSE — A005)
    instrument: str          # stem in data/instruments/*.yaml      (COMPOSE — A005)
    profile:    str          # stem in data/humanisation/instruments/*.yaml (RENDER; humanises THIS voice)
    mix:        str          # stem in data/humanisation/mix/*.yaml  (RENDER, §1); the AUTHORED registration
    send:       float        # in [0, 1]; reverb send = depth (§5.4)
    level_db:   float | None # in [DUCK_DB_MIN, LEAD_DB_MAX]; AUTHORED static loudness seat (§5.3); None = unity.
                             # Refused on a keyboard's hand: the left-hand rule derives those seats (§5.3)
    duck_depth_db: float|None# in [0, -DUCK_DB_MIN]; THIS VOICE's duck depth under the leader (§4.3);
                             # None = none authored, the consort's / instrument's / house depth applies
    actuators:  tuple[str, ...]  # the actuator(s) of a multi-actuator instrument the part rides
                             # (COMPOSE — A005): `actuator: right_hand` names one; a HAND-FREE part
                             # (nvoice_parts.md S2.4 (2)) names two or more, `actuators: [right_hand,
                             # left_hand]`; required on a keyboard; () = a single-actuator instrument
    placeholder: bool        # default false; a compose-time partner the consort is not auditioned with:
                             # the §5.3 rules count sounding bodies only. Render-side; silences nothing
    held_duck_db: float      # default 0.0, >= 0; the extra depth of a HELD accompaniment note under
                             # its partner's lead ("Held accompaniment", below); render gain only
    # NOT authored (operator rulings 2026-09-16): pan and duck. A voice row naming either is refused at
    # load; the global rules of §5.3 derive them, and the final mix and level, onto ConsortMix.

DuckTreatment = frozen dataclass:
    depth_db:      float | None                # in [0, -DUCK_DB_MIN]; OWNS balance; None = the house depth
    velocity_trim: int                         # in [0, MAX_TRIM]; attack bite only
    articulation_override: dict[str, ArticFill] | None   # overlay on the duck's InstrumentMix
    default_fill_override:  Fraction | None     # overlay on default_fill when ducked

Balance = frozen dataclass:
    ramp_ms: float                  # >= 0; lead<->duck transition (§4.3)
    lead:    LeadTreatment          # level_db (in [0, LEAD_DB_MAX]); attack at instrument fills
    duck:    DuckTreatment

Consort = frozen dataclass:
    name:    str
    formation: str                       # stem in data/formations/*.yaml (COMPOSE — A005)
    voices:  tuple[ConsortVoice, ...]    # len == voice_count; index == position
    balance: Balance
    reverb_room: str | None = None       # logical room NAME (§5.4); None = the host default room
    accompanying_keyboard_db: float | None = None  # in [DUCK_DB_MIN, 0]; this consort's accompaniment
                                         # cut (§5.3 B2); None = the house value in balance.yaml
```

A consort names its `formation:` (`data/formations/<name>.yaml`) and each row its `part:` (row i =
part i). `actuator` names the actuator a row seats its part on, and every row on a multi-actuator
instrument names one: the keyboard consorts (`harpsichord`, `organ`, `clavichord`, `piano`,
`harpsichord` with `three_fixed` or `four_fixed`) seat the foundation part on `left_hand` and every other part on
`right_hand`; the obbligato texture (`flute_harpsichord`) binds one hand per part. The two hands of
one keyboard share its body, so every one-keyboard check holds
(`docs/Tier3_Design/consort_hand_binding.md` §2). A `band: own` part (a hand held for the whole
piece, `flute_harpsichord`'s `rh` / `lh`) PLANS in that hand's own band rather than the keyboard's
union (#0400, `consort_hand_binding.md` §9) -- the hands keep their registers while either may still
reach into the other's keys; a `band: body` part (a keyboard's wandering hands) plans in the union.
The former one-keyboard form (a keyboard consort naming no hand) is refused.

`profile` humanises its own voice (per-voice humanisation, 2026-09-15): the effective spec is
`<profile>/<style>` per voice under the caller's one style, a single string when every voice
shares a profile. The profiles must agree on the tempo terms (every `rubato_*` field and whether
timing is enabled); the velocity window is fitted per instrument
(`consort_hand_binding.md` §3).

`reverb_room` is a whole-consort RENDER field (finding 0323): the name of the
convolution room this consort renders through, resolved at render time through
`reaper.yaml`'s `reverb_rooms` (§3, §5.4). `None` (the field absent) renders through
the host's default `reverb_bus`. The organ consort names `reverb_room: organ` (the
Lady Chapel room); every other consort omits it and gets St Margaret's. Being a
render field it rides `ConsortMix`, never the `FormationBinding` — the room can never
perturb the engraved octave/compass (the A005 boundary, §2.1).

Constants (`common/constants.py` if they carry normative force across the loader
and the resolver, else module-private): `DUCK_DB_MIN = -24.0`, `LEAD_DB_MAX = 6.0`,
`MAX_TRIM = 32`, `MAX_RAMP_MS = 2000.0`.

The dB values the global rules APPLY are not constants at all — they are data, in
`data/humanisation/balance.yaml`, read by `mix/balance_house.py` (operator ruling 2026-09-18,
*"ducking must be data in a yaml, adjustable for each instrument and voice, not hard-coded"*):
the house `duck_depth_db`, and the two seats of §5.3 (`keyboard_bass_seat_db`,
`accompanying_keyboard_db`). The duck depth resolves most-specific-first — the consort VOICE's
`duck_depth_db`, else the CONSORT's `balance.duck.depth_db`, else the INSTRUMENT mix's
`duck_depth_db`, else the house value, which always exists. The left-hand seat
(`keyboard_bass_seat_db`) is the rule's own and global. The accompaniment cut
(`accompanying_keyboard_db`) is a house default that a measured consort may override with its own
`accompanying_keyboard_db` (`Consort.accompanying_keyboard_db`, applied in
`mix.consort_accompaniment._voice_level`; `trumpet_organ` authors -12.5).

### 2.1 The loader split (the A005-boundary contract — MUST be machine-enforced)

`load_consort(name)` MUST return **two distinct surfaces**, never one blended
object:

```
FormationBinding = frozen dataclass:      # the ONLY thing the planner receives (common.domain_formation_binding)
    formation: Formation                   # the formation the consort names
    rows:      tuple[PartBinding, ...]     # row i = part i: PartBinding(part, instrument, actuators)
    # .instruments: each part's instrument stem, in part order

ConsortMix = frozen dataclass:                    # the ONLY thing the render layer receives
    profiles, mixes, pans, sends, levels, ducks, duck_depths, balance, reverb_room,
    held_duck_depths                              # no instrument-compass data
    # pans: the stereo rule; levels: the left-hand seat rule; mixes / levels / ducks: the accompaniment
    # rule on top (§5.3), derived ONCE in
    # load_consort, so the humanisation (.human.mid) and the REAPER project read the same values
```

- The planner-facing `FormationBinding` carries **the compose-side instrument map only**
  (the formation, each part's instrument stem and the actuator its row seats it on) — no
  `level_db`, `pan`, `send`, `profile`, or `mix`. A render field reaching the
  planner is the failure this split prevents (it would break byte-reproducibility
  by perturbing the engraved octave/compass decisions). Falsifiable: a test
  asserts `FormationBinding` exposes no render attribute, and that the function
  building `Scoring` accepts only `FormationBinding`.
- `FormationBinding` feeds `driver_scoring.scoring_from_formation`, the one scoring builder
  (one `driver_capability.part_instrument` per part) → `Scoring.assignments` → the #0074
  compass clamp. A genre naming no consort composes on the default binding
  (`data/formations/_defaults.yaml`, `common.formation_binding.load_default_binding`; its rows' humanise
  `profile:` is read apart, as the render half, by `load_default_profiles` -- the parts core's K9b). The subject
  draw's register gate (`subject_source_register_admits`) scores the same binding, so a hand-bound
  part is its hand there too.

### 2.2 Validation (falsifiable)

- `len(voices) == voice_count` of the selected genre — a 3-voice consort on a
  4-voice genre throws naming **both** counts. (The count guard, §8.1.)
- `index` values are exactly `0..voice_count-1`, each once; a gap or duplicate
  throws.
- every `instrument` resolves to `data/instruments/<stem>.yaml`; every `profile`
  to `data/humanisation/instruments/<stem>.yaml`; every `mix` to
  `data/humanisation/mix/<stem>.yaml`. A missing file throws naming the path
  (the former `instrumentation:` registry-validation rule, extended to three libraries).
- the named `formation:` loads and row i binds its part i (`part:`).
- every `actuator` is one its instrument declares (`mix.consort_actuators`): an actuator
  the instrument does not declare, an `actuator` on a single-actuator instrument,
  `actuator: null`, a multi-actuator instrument with no `actuator`, and one hand held by two
  `band: own` parts each throw naming the fix (`band: body` parts share their seating hand).
- `send` in `[0, 1]`; `level_db` in `[DUCK_DB_MIN, LEAD_DB_MAX]`
  (default `0.0` = unity); out of range, or a non-number (a `bool`), throws.
- an authored `pan` or `duck` throws, naming the global rule that derives it (§5.3), as does a `level_db`
  on a hand of a keyboard body of two or more voices, and a consort whose every voice is a
  `placeholder`; so do five or
  more sounding bodies (no stereo rule), two keyboards beside a solo instrument, and an accompanying seat
  pushed below `DUCK_DB_MIN`. (A body whose parts are not contiguous in part order is the formation
  loader's refusal, `common.formation_rules`; the stereo rule no longer re-checks it, K9b.)
- `balance.duck.depth_db` in `[0, -DUCK_DB_MIN]` (absent = the house depth); `lead.level_db` in
  `[0, LEAD_DB_MAX]`; `velocity_trim` in `[0, MAX_TRIM]`; `ramp_ms` in
  `[0, MAX_RAMP_MS]`. `velocity_trim` near `MAX_TRIM` is legal but the working
  value is small (§5.1, the ownership rule keeps balance in `depth_db`).
- `balance.duck.level_db` — the retired pre-2026-09-18 key — throws by NAME. It was an absolute
  level the voice's seat was added to, the opposite sign against a different reference, so a
  descriptor still carrying it is refused rather than silently re-read as a depth. So does a
  NEGATIVE `depth_db` (or `duck_depth_db`) anywhere: a depth is a distance below the leader.
- `articulation_override` keys ⊆ `ARTIC_LABELS` (same guard as §1.1).
- `balance.duck.default_fill` and every `articulation_override` fill in `(0, MAX_FILL]`
  (the §1.1 fill guard; the duck default had no upper bound before #0382).
- migration faithfulness: the existing `instrumentation:` corpus expressed as an
  equivalent consort MUST byte-reproduce (the binding is the same map).

---

## 3. REAPER host (`reaper.yaml`)

The machine adapter (A006) — paths and REAPER conventions. The one file the
domain must not import.

```
ReaperHost = frozen dataclass:
    executable:         str            # path to reaper.exe; MUST exist at render time
    launch_flags:       tuple[str,...] # default (-newinst, -nosplash)
    render_verb:        str              # default -renderproject
    channel_per_voice:  bool = True    # voice i -> MIDI channel i+1
    midi_ppq:           int = 480      # > 0
    tail_ms:            int = 1500     # >= 0
    render_format:      str            # "flac24" (default) | "flac16": the FLAC bit depth
    tuning:             TuningSpec     # the temperament every render plays (finding #0366)
    fx_sources:         dict[str, str] # mix stem -> saved .rpp (opaque FX state); one per patch (§1.1)
    reverb_bus:         str | None     # DEFAULT room aux .rpp (ReaVerb+IR+pre-delay+EQ); None disables reverb
    reverb_rooms:       dict[str, str] # room NAME -> saved bus .rpp; the per-consort room selection (§5.4)
```

```
TuningSpec = frozen dataclass:            # reaper.yaml `tuning:` -- REQUIRED, no default
    scale:              str    # Scala .scl, repo-relative (resolved against the repo root) or absolute
    tonic:              str    # the pitch class the scale's 1/1 sits on (a KEY_PC name)
    reference_hz:       float  # A4 as every fx_source's Sforzando globalTuning sets it; > 0 (415)
```

Sforzando's own Scala microtuning never reaches the audio (#0366), so `reaper_render` tunes the
temperament into each voice's patch (#0469, `publisher.temperament`): every voice track's
Sforzando slot is repointed at a copy of its library patch, written beside it as
`<patch> (<scale stem> on <tonic>).sfz`, whose every key's `tune=` is the sample's own correction
plus the key's tempered offset (`publisher.sfz_temper`), anchored on A. No temperament travels in
the MIDI; a voice's pitch wheel and its simultaneous notes are free. The fx_source keeps only the A4 reference pitch (Sforzando's `globalTuning`), which does
apply; `reference_hz` declares it so it can be checked.

**The temperament gate** (#0412) runs before REAPER is invoked, and answers two questions with
one authority each:

1. *Every voice loads its patch tuned to the declared temperament* — each Sforzando slot in the
   project text must name a tuned copy holding exactly its library patch tuned
   (`publisher.temperament.assert_tuned_patch`).
2. *Each tuned patch sounds its offsets at full size, in every register it can sound, at
   `reference_hz`* — `publisher.temperament_certificate.assert_certified`: the consort's
   certificate must exist -- `data/tuning/certificates/<consort>.yaml`, or
   `<consort>--<layout>.yaml` for a consort with layouts (every keyboard consort:
   `harpsichord--two_hands.yaml`, `organ--trio.yaml`; `mix.consort_layouts.certificate_owner`)
   -- must have been measured
   under the current key (`publisher.certificate_key`: per voice its index, mix, fx_source hash,
   the hashes of every SFZ file its tuned patch copy loads, its sounding compass — the instrument's
   compass cut to the keys the patch has samples for — and, while its instrument's open strings are
   switched on, its resonator bank (the JSFX's hash and every slider, §5.7); per consort the scale's hash, tonic,
   `reference_hz` and the 12 offsets), and must pass the rule on its
   stored measurements: every band's slope within 0.25 of 1 by three standard errors with its
   per-key means within a quarter of the offsets' RMS of that line, and every voice's A4 within
   half a semitone of `reference_hz`.

A certificate is measured by `tools/certify_temperament.py --consort <name>`: the consort's
probe (`publisher.temperament_probe` — octave bands tiling each voice's sounding compass, 40
notes a key) rendered through the consort's own tracks twice, with generated patches at the
declared temperament and equal temperament. Both arms use the same fixed sample selection.
The probe fits each note's log-spectral shift against its twin (`publisher.probe_shift`) per
band (`publisher.probe_reading`). The per-piece audio reading (`publisher.temperament_measure`,
`tools/measure_temperament.py`) remains a diagnostic, since recorded pitch offsets can confound
its estimate (#0409).

`reverb_room_for(room)` resolves the bus a render clones: `None` (the consort names
no room) → `reverb_bus` (the default, St Margaret's chamber, which may itself be
`None`); a named room → `reverb_rooms[room]`, throwing if the host has no bus for it
(finding 0323). A consort selects its room with its own `reverb_room:` field (§2).

### 3.1 Validation

- `executable` and (when set) `reverb_bus`, the SELECTED `reverb_rooms` value, and
  every `fx_sources` value MUST be existing files **at render time** (not load time —
  the descriptor may be authored on another machine); a missing path throws naming it.
- each `reverb_rooms` value MUST be a non-empty path string (structure/ranges checked
  at load; the file existence is the render-time check above, for the room actually
  selected).
- every `instrument` named by the active consort MUST have an `fx_sources` entry
  (else the host cannot realise that voice); a missing entry throws naming the
  instrument and the consort (§5.5, the per-voice base-track requirement).
- `midi_ppq > 0`; `tail_ms >= 0`; `render_format` ∈ {`flac16`, `flac24`}, default `flac24` (WAV was
  dropped 2026-07-08). The generator writes that FLAC `<RENDER_CFG>` into every project it builds,
  replacing the fx_source's saved one (all saved at 16-bit); `inherit` was retired 2026-09-16 (operator:
  "render 24bit").
- `tuning` MUST be present. `tuning.scale` MUST be a 12-degree, octave-closing Scala file
  that exists **at render time**; `tuning.tonic` a pitch name; `tuning.reference_hz > 0`; no
  other key (a leftover `bend_range_cents` throws, #0469).
  Every library patch a render loads MUST be one the tuner models: a `transpose`,
  `pitch_keytrack`, `note_offset`, `octave_offset`, `pitch`, `#include` or `#define` throws
  naming it (else a key's offset would land on another pitch class).
- A render (not `--no-render`) MUST pass the temperament gate above before REAPER runs: a voice
  loading anything but its patch's current tuned copy throws naming the patch; a missing or
  stale certificate throws naming the command that certifies; a certificate failing the rule
  throws as a render defect. Fixtures:
  `tests/temperament_test.py` and `tests/reaper_render_test.py` (the library patch, a copy tuned
  to another temperament, a stale or hand-edited copy — each rejected), `tests/sfz_temper_test.py`
  (each unmodelled opcode rejected), `tests/temperament_certificate_test.py` (no tuning, a
  half-size one, another pitch standard, missing, stale, hand-edited — each rejected; a full-size
  tuning, noise-free and under a VPO-sized random detune, held), `tests/certificate_key_test.py`.
- Every render MUST name a consort: the genre's `consort:`, or `--consort`. A `--mid` without
  `--consort` throws before its MIDI is read; a `--genre` whose brief resolves no consort
  throws before it is composed; each names `--consort <name>`. The consort-less `--template`
  clone-one route is deleted (operator ruling 2026-09-16). Fixtures: `tests/reaper_render_test.py`.
- `reverb_bus: None` ⇒ reverb disabled (no aux, sends ignored) — a valid, explicit
  configuration, not an error.

The opaque plugin state (the `<FXCHAIN>` base64 of a SINE instrument or ReaVerb)
is **referenced, never authored** (design §8.2): the generator copies the chunk
verbatim and strips per-instance identity (§5.5).

---

## 4. The lead-timeline resolver (`mix/resolve.py`, new)

Builds, per voice, the **mix-level ride** (the duck) from the composition and the
consort. Pure function of `FormalPlan` + `Consort` (§7).

### 4.1 The timeline (no assembly — it already exists)

The lead timeline is the most recent subject ENTRY projected through the phrase grid
(`mix.mix_resolve_timeline.lead_timeline`, #0108 -- the foreground follows whoever last
took the subject). Corrected 2026-09-15 to the code: this section used to specify
`FormalPlan.function_schedule.lead_for(p)` and to say `entries.lead_voice` is not
consulted; the resolver has read the entries since #0108.

```
subject_parts(e) = e.sounding_parts if e.sounding_parts is not None else (e.lead_voice,)
lead_timeline: list[(span_lo, span_hi, leader)]
  = [ (phrase.start, phrase.end, subject_parts(latest entry starting at or before phrase.start)[0])
      for phrase in phrase_grid ]
```

- `phrase_grid` is `driver._phrase_bounds` (exact `Fraction` spans, contiguous
  over `[0, total)`).
- **An entry's subject parts** (`mix_resolve_timeline._subject_parts`) are its
  `EntrySpec.sounding_parts` when set, else its `lead_voice` alone. `sounding_parts` is set only
  on a stretto entry -- its lead, then the part that answered it -- where the body is realised.
  On the woven path, on a planned stretto the WEAVE DEPLOYED: its lead, then its follower (on
  `weave_stretto.stretto_parts`, the foundation then the first part), written after the weave by
  `driver_weave.sounded_strettos` from the strettos the weave's search recorded
  (`weave.weave_deployed`), because only the search knows whether a planned stretto deployed or was
  substituted by a statement on the planned lead. On the block path (the duetto, the invention), on
  every `stretto` and `mirror_stretto` entry: its lead, then the companion the plan seats beside it
  (the second key of `EntrySpec.octaves`), written by `entry_renderer.rendered_strettos` through
  `common.imitative_parts.entry_parts` (the seating rule the renderer sounds), because the entry
  renderer sounds a planned stretto exactly on those two parts, the companion answering the subject (or its inversion) `delay`
  later; its first part is the planned lead, so the block path's leader is unchanged.
  `lead_voice` stays the PLANNED lead.
  `_subject_parts` asserts two or more distinct parts where `sounding_parts` is set. (Since the parts
  core's WS, 2026-09-30, `nvoice_parts.md` S10.6 items 150-151, on his ruling item 148, "Fix mix
  after W"; the block path since WS2, the same day, items 163-164. Until WS the leader was the
  entry's `lead_voice`, so from published 010's bar 20 the
  bass recorder, the planned lead holding one note, stayed forward while the bassoon and the flute
  sounded the stretto.)
- A phrase before the first entry takes the first entry's leader. The timeline is
  **total and gapless**. A plan with **no** entries is **refused** here: the old default, "a
  subject-free genre names no entries, so voice 0 (the figural top) leads", is gone
  (nvoice_parts.md A26, K3) — an entry-less plan reads one of the two records below.
- **Who leads is read from exactly ONE record** (`mix.resolve._timeline`, nvoice_parts.md S80,
  §8.1), in this order:
  1. subject **ENTRIES** (the imitative and woven Forms) → `lead_timeline`, above;
  2. else the plan's **OWNER SCHEDULE** (`FormalPlan.owner_schedule`, handed in as
     `resolve_mix_plan(owners=…)`; the spun Forms — prelude, praeludium, arch) →
     `mix.mix_resolve_carrier.owner_timeline`: each owner turn's PART leads its bars;
  3. else the figuration spans' **CARRIERS** (the Forms with figurations and no owner schedule —
     the periodic dances, the canons, the solo line, the chromatic panels) → `carrier_timeline`:
     each span's figure rides its `FigurationSpec.lead_part`, or the formation's FIRST part
     (`Formation.first_in_order()`, handed in as `resolve_mix_plan(first_part=…)`) where it names
     none -- and none of these Forms names one (the rank roles it read, `register.span_frame.span_roles`,
     retired at the parts core's K5, nvoice_parts.md S10.6 item 57; the layout's TOP seat it fell to,
     retired at K12, item 155).

  A plan publishing entries AND an owner schedule is **refused** (which record leads is not yet
  decided, S80). The rendered result is identical for every shipped piece.
- Why an entry-less plan needs its own record (finding #0483, 2026-09-18): a figuration model
  publishes `entries=[]` — `PlanSpans` has the imitative model fill entries and the figuration
  models "do the reverse" — so reading entries alone used to collapse the whole prelude and
  praeludium line to "voice 0 throughout", straight through the carrier swap, whose entire
  subject is which hand holds the figure. The owner schedule (`planner.device_schedule_owner`,
  `prelude_arch`) is that hand, bar by bar, and each span it stamps carries the same part as its
  `lead_part` (K3). Both figure timelines are the same `(lo, hi, leader)` shape and **total and
  gapless**: a gap before the first turn or span takes the first's leader, and a later bar
  nothing covers — the appended final cadence, an anacrusis — holds the leader before it.
- **Per-voice duck exemption** (operator ruling 2026-09-15, `flute_harpsichord`: "flute
  can't duck here"). A consort voice whose `ConsortMix.ducks` entry is false is LEAD over the
  whole piece whatever the timeline says: its fills and velocity are its instrument's own and its
  level ride stays flat at `balance.lead.level_db`. The other voices' lead spans are
  computed exactly as without it. The flag is DERIVED, never authored (§5.3, rule B3): false for
  every solo instrument a keyboard accompanies, true everywhere else (the timeline above).

### 4.2 The subject-statement exemption (stretto)

A voice **stating the subject is never ducked**, even where the function schedule
marks it non-lead (operator ruling 2026-06-26). The mask is each entry's SOUNDING window:

```
exempt(voice, t) = any(voice in subject_parts(e) and window(e) contains t
                       for e in FormalPlan.entries)            # subject_parts: §4.1
window(e)        = [claimed + e.start_offset, claimed + e.entry_bars * bl + e.overhang)
                   where claimed = (e.bar - 1) * bl            # common.entry_window.entry_window
```

The window is the entry's claimed bars, entered late by `start_offset` where the entry before it
overhangs this bar (#0526), and reaching `overhang` past them where a delayed entry's follower still
owes its whole subject (#0500); the end is measured from the CLAIMED bar, never from the slid start.
It is stated once, `common.entry_window.entry_window`, the window the entry renderer stamps into
(`entry_renderer.md`) and the checker's span grid judges against (`driver_spans.plan_spans`). Zero
offsets give the claimed bars exactly, so off the delayed path nothing changes. A part stating the
subject therefore stays un-ducked for as long as it states it, a stretto's answer included, on both
paths (since WS2, 2026-09-30, `nvoice_parts.md` S10.6 item 165, his answer "Whole answer, all
paths": the window was `[(bar-1)*bl, (bar-1+entry_bars)*bl)`, older than #0500's overhang and #0526's
slide, and every stretto's answer runs past its claimed bars -- in the Q1 duetti half of it -- so it
stepped down mid-statement, published 010's flute included). The lead timeline (§4.1) still takes
each entry at its claimed start.

The exemption is realised from each entry's subject parts (`sounding_parts` when set, else
`lead_voice`; §4.1) + their windows (`entry_lead_intervals`), independent of
`driver_sidecar._thematic_spans` (the humaniser's thematic spans, which keep the claimed bars:
`nvoice_parts.md` S10.6 item 167). (Since the parts core's WS, 2026-09-30, `nvoice_parts.md` S10.6 items
150-151; it read `FormalPlan.entries[*].lead_voice` alone, so a deployed woven stretto's subject
parts other than its planned lead ducked, both of them at published 010's bar 20, unless the consort
never ducks that part (§4.1), against the stretto ruling below.) The effective
role at `(voice, t)` — a subject statement wins the foreground **outright**
(#0105, from Bob's M3 audition: a subject voice must be heard *over*, not merely
*beside*, the lead):

```
any_subject(t) = any voice states the subject at t          # union of exempt(*, t)
role(voice, t) = LEAD  if exempt(voice, t)                  # a subject voice always leads
               = LEAD  if voice == leader_at(t) and not any_subject(t)
               = DUCK  otherwise                            # incl. a non-subject function-lead
                                                            #   while another voice speaks the subject
```

When TWO voices state the subject at once (a real stretto), both are `exempt` and
both `LEAD` (the operator's stretto ruling: the stretto is the point). A
non-subject function-lead is suppressed only *while* a subject is sounding
elsewhere; outside subject statements it leads normally.

A stretto is one entry, not two: its two subject parts are both `exempt` over the entry's window
(`sounding_parts`) -- a deployed WOVEN stretto's since WS, the duetto's and the invention's (the
entry renderer's `stretto` and `mirror_stretto`) since WS2 (`nvoice_parts.md` S10.6 items 163-166,
his ruling 2026-09-30: until then they exempted only the planned `lead_voice`, their answering part
named only as an `octaves` key, so on a consort, the keyboard consorts included, that part ducked;
measured at WS, item 151). On the woven path the window is the PLANNED one: exact where the weave
deploys at the planned `delay` (published 010: 1/2), over-covering by the difference where it
deploys earlier (X's sinfonia and CS `recorder_trio`: 1/4 against a planned 1/2, so the answering
part stays forward a quarter-bar past its subject); T1 makes the woven stretto honour its plan
(item 140), which makes it exact.

### 4.3 The mix-level ride + ramp clamp

**The duck is a CONTRAST against whoever is leading, not a step to an authored level**
(operator ruling 2026-09-18, from the harpsichord renders — *"the follow hand ducks too
much"*). Until then the curve stepped to one authored `duck.level_db` and §5.3's static seat
was added on top, so ONE authored number meant as many audible depths as the consort had
seats: on the two-hand harpsichord (right hand seated `0`, left `-3`) a `-5` duck put the
following right hand at `-5` and the following LEFT hand at `-8`, and the same handoff read
`8 dB` one way and `2 dB` the other.

Per voice, a breakpoint curve in the **dB domain** (reusing the performance
layer's breakpoint machinery, but valued in `level_db`, not `[0,1]`), over the common
refinement of every voice's lead spans — on each atomic interval the set of leading voices,
and so the reference, is constant (`mix/mix_resolve_reference.py`):

```
ref(t)       = max over the voices LEADING at t of (levels[i] + balance.lead.level_db)
follow(i,t)  = min( levels[i], ref(t) - depth(i) )       # never ducks UP past its own seat
ride(i,t)    = follow(i,t) - levels[i]                   # what the VOLENV / CC7 carries
```

- the curve steps to `balance.lead.level_db` over LEAD spans and to `ride(i,t)` over DUCK
  spans for that voice;
- `depth(i)` is the voice's resolved duck depth (§2, most-specific-first);
- the ride is **relative to the voice's seat** because the seat is a separate gain stage at the
  render edge (VOLPAN against VOLENV, §5.2/§5.3); returning the absolute level would count the
  seat twice;
- the `min` with the voice's own seat is what keeps an ear-tuned accompaniment seat intact: a
  voice already further back than `depth` needs no further relief, and its ride goes flat. A
  keyboard seated `-6` under a soloist therefore stays at `-6` and no longer stacks to `-9`;
- a moment with NO leading voice throws (the role is total by §4.2), never picks a level;
- a ride past `DUCK_DB_MIN` throws, naming the depth and the seats that produced it;
- at each role change (a *handoff* at boundary `b` between adjacent spans of
  durations `dA`, `dB`), the step is a linear ramp centred on `b` with half-width

  ```
  h_eff(b) = min(ramp_whole / 2, dA / 2, dB / 2)
  ```

  where `ramp_whole = ramp_ms / 1000 * (tempo_bpm / 60) / 4` (ms → whole-notes at
  the piece tempo). Clamping each side to half of **each** adjacent span
  guarantees two adjacent ramps never overlap and every span keeps a flat plateau
  at its target level (design §8.4). A handoff between two short spans simply gets
  a steeper ramp, never a click and never an overshoot.

### 4.4 The ownership rule (design §8.5)

The three attenuators are disentangled — each owns exactly one thing:

- **`depth_db` owns balance** — the mix-level ride of §4.3 is the *whole* loudness
  relief. Nothing else attenuates for balance.
- **`velocity_trim` owns attack bite** — a DUCK note's `note_on` velocity is
  `max(MIN_PLAYED_VELOCITY, velocity - velocity_trim)` -- floored at 2, not 1, because
  velocity 1 is the keyswitch arm's reserved mark (performance_render.md §3.2); kept
  small, never a second fader.
- **the `dynamic` (CC1) curve owns shape** — the resolver never writes it.

---

## 5. Realisation

### 5.1 Articulation + velocity (replaces the `_KS_*` constants)

`exordium_played_length._apply_played_length` (perf-render P3; formerly
`_apply_keyswitch_phrasing`) is reparameterised: for each voice it reads the voice's
`InstrumentMix` and its §4.3 role instead of module constants, and each note's
performance RECORD (`humanisation.target.NoteArticulation`, one per note keyed by its
humanised onset tick; since 2026-09-29):

- `label` — picks the fill (and, on a keyswitch patch, the switch key);
- `shaping` — the player's gate over the gate at the note's reference context
  (`humanisation.articulation.gate_shaping`): the reference keeps what the label encodes
  (melody, fast, peak, resolution — each cancels) and neutralises what no label does (the
  metric weight to the mean over the note's own written grid in its bar, no phrase end, no
  leap). The note plays `inter x min(1, fill x shaping)` for a fill at or below 1, and a
  fill above 1 (the ring) as authored. Before, `inter x fill` replaced the player's gate
  entire, so a consort voice played one length per label (the ported #0488: 102 short bows
  of the F minor 1006 cello prelude at one 0.85; after, 0.77-0.93 by metric position,
  phrase end and leap);
- `rest_follows` — whether a WRITTEN rest follows the note in its voice (its chord's
  longest member ending before the next attack, or the voice's end). Such a note, a chord
  member and the voice's last note keep their performed event whole, length AND velocity.
  Every other note of a voice that carries records is phrased; a missing record is refused.

The pass runs BEFORE the chord roll (`exordium_shape.shape_for_render`), because the records
are keyed by the humanised onsets the roll moves; the roll keeps each note's end. Played length is a note-LENGTH/velocity change,
not a keyswitch, so it applies to EVERY consort render -- the Sforzando
velocity/duration audition path included, not only keyswitch dialects (operator
2026-07-09). The keyswitch ARMING is gated on each VOICE's dialect -- its instrument mix's
target -- and reads that mix's own map (`exordium_dialect`); a voice on a VCSL patch arms
nothing, whatever its neighbours speak.

- fill table = `instrument.by_label`, overlaid by `duck.articulation_override`
  and `default_fill_override` when the role is DUCK;
- **LEAD, where the bow crosses UP: `instrument.string_ring` instead of the label's fill**
  (§1). The bow leaves a lower string and it goes on vibrating UNDER the next note — a
  physical fact of the instrument, so it is read from the instrument's own string set
  (`mix.mix_string_ring`), not from the label. A DUCKed voice does not take it: the
  duck's override REPLACES the instrument's table entire (below), because a follower's
  length is the mix's business. One string, a hand shift and a crossing down keep the
  label's fill -- except, with the instrument's `open_strings` switched on (§1), a crossing
  down off a string nothing damps (an open string; on a fretted instrument any note), which
  rings too;
- LEAD: a `staccato` note adds `velocity_boost`; DUCK: every note trims
  `velocity_trim` (§4.4);
- the "leave a note already followed by a real rest" rule reads the WRITTEN score
  (`rest_follows`, above); until 2026-09-29 it read `gap_after > inter x rest_threshold`
  off the PERFORMED gap (from 2026-06-26 the instrument's field, before that
  `_KS_REST_THRESHOLD`), which read a note in a ritardando as a rest (13 of 295 notes of
  the F minor 1006 cello prelude, 4 of them losing their string ring) and filled a small
  written rest (the ported #0487);
- **a fill above 1 connects into the next note, across a pitch change only**
  (the cap is lifted, operator 2026-09-17, after #0469 moved the temperament into the
  patch). `fill: 1.0` releases exactly on the next onset's tick (the writer orders
  `note_off` before `note_on` at one tick); a fill above 1 holds the note past it, but
  it is released when the voice takes THAT PITCH again, however many notes later
  (`exordium_played_length._connection_fill`) — one key, one string, one finger — and
  `humanisation.performable.assert_no_stolen_note` refuses any re-attack of a pitch still
  sounding. With the adjacent note repeating the pitch this is the 2026-08-15 rule
  unchanged (released exactly at the re-attack); the general form is what a ring reaching
  past the next onset needs, and every fill at or below 1 is untouched by it. The
  fills above 1 shipped today: the `piano` mix's `legato` and `default_fill` (1.16, with
  its `treble_fill` rising to 2 at C6) and the `piano` consort's duck `default_fill`
  (1.16, 2026-11-16); the `cello` mix's `string_ring` (1.5) and its open strings'
  `ring_either_way_fill` (1.25). Every other shipped consort duck and the `harp` mix sit
  at 1.0; restoring a connection there (1.02, florence 1.15, harp 1.15) is an ear call.
- **history: the connection fill, 2026-06-26 → 2026-09-15, capped to 2026-09-17.** A `fill > 1` was a
  CONNECTION into the next note, overlapping so a sustained library would glide
  instead of re-attacking (SINE era). Two refinements followed on 2026-08-15:
  (1) *a repeated pitch released at its re-attack* — the writer had emitted that
  key's `note_on` BEFORE the previous `note_off`, so the sampler's release
  silenced the note that had just started (94 overlaps per `output/canon` piece,
  16 on a repeated pitch, 4–12 ticks each: the "clipped note"), so the fill was
  ceilinged at 1 on a repeat (`_connection_fill`, then in `exordium_perf`; deleted with #0382's cap as
  an identity, restored when the cap was lifted) and
  `humanisation.performable.assert_no_stolen_note` was added on the writer's final event
  list, where it stays;
  (2) *the connection fill was kept only for SUSTAINED consorts* (operator ear) —
  on a plucked instrument it bought nothing but a blurred note-join, so the three
  harpsichord consorts' duck went to `default_fill: 1.0`, while "the sustained
  consorts keep 1.02 (florence 1.15)". **That second ruling is REVERSED** (operator,
  2026-09-15, #0382): the patches loaded now (VPO `-SOLO-PERF-KS-*`, VCSL sustains)
  carry no legato trigger, so the overlap selected nothing, and under the per-channel
  temperament bend every overlap was refused. Every consort duck is now ≤ 1.0 and the
  `harp` mix's `legato` / `tenuto` came down from 1.15 to 1.0. The 2026-08-15 note that
  "`piano` / `clavichord` / `organ` still carry 1.02" was already stale for two of
  them: `clavichord` sat at 1.0 and `organ` at 0.7; `piano` carried 1.02 until this
  ruling.

The static `_LEAD_VOICE_CHANNEL` pin is **deleted**; the role comes from §4.

### 5.2 Mix level → automation / CC

- **REAPER host**: the §4.3 dB ride is written as a track **`<VOLENV2>`** envelope
  in the generated `.rpp` — points `(time_s, gain)` with `gain = 10**(level_db/20)`.
  Exact, visible, and outside the loudness contest (design item 7). It must be `VOLENV2`, the
  track's MAIN (post-fader) volume envelope: `<VOLENV>` is REAPER's PRE-FX lane, and every voice
  track is a virtual instrument whose audio is GENERATED by the FX chain, so a pre-FX envelope
  has no input signal to scale. It was `<VOLENV>` from the start, so no REAPER render of any
  consort carried the duck until 2026-09-18 (finding #0484).
- **Plateaus are held, not interpolated through.** The point stream collapses each run of equal
  values to its FIRST **and LAST** point. A MIDI receiver holds the last value it was sent, so
  the closing point is redundant there; an envelope INTERPOLATES between points, so without it
  the level slides continuously to the next breakpoint instead of sitting flat and stepping at
  the handoff (#0484: measured as a 1.4 dB drift across the ten bars before a carrier swap).
- **non-REAPER MIDI target**: the same ride densifies to `level_cc` (CC7),
  `value = round(127 * 10**(level_db/20))` clamped `0..127`, via the existing
  `_dynamic_cc_points` machinery.
- **The two are one path.** `reaper_render` is handed a `.human.mid`, not a `MixPlan`, so it
  builds the `<VOLENV>` by STRIPPING CC7 out of that MIDI. The ride is therefore written as CC7
  by every render that has one, **whatever the voice's dialect, including none** — a voice with
  no dialect takes the house `DEFAULT_CC_RESOLUTION_PER_WHOLE` grid, the value a target defaults to
  anyway. Until 2026-09-18 the CC7 write was gated on `target is not None` (the gate meant for the
  DYNAMIC CC1 curve), and since the velocity-path instruments then named no target — a harpsichord
  render passed `--allow-flat-dynamics` precisely because it has no CC stream — the whole ride
  vanished silently from every harpsichord, organ, clavichord and piano render ever made
  (finding #0482). Since 2026-09-29 a velocity voice needs no such flag: the render gate (§5.6)
  judges each voice by its own dialect.

### 5.3 The static VOLPAN seat (pan + level)

`ConsortMix.pans[i]` → the track's `VOLPAN` **pan** field, and `ConsortMix.levels[i]` → the track's
`VOLPAN` **volume** field (linear `10**(level_db/20)`, `0.0 dB` = unity), in the generated
`.rpp`. Both are **static** — they never change with the lead; the dynamic role
ride is the separate `<VOLENV>` (§5.2), and the two **compose multiplicatively**: a voice
SOUNDS at `seat + ride` dB. That composition is why §4.3's ride is computed relative to the
seat rather than as an absolute level — and why, before 2026-09-18, one authored duck level
meant a different audible depth for every differently-seated voice. The static seat is
the only loudness lever on a velocity-deaf instrument (the Sforzando harpsichord
ignores note velocity, so `duck.velocity_trim` is inaudible there); it is where a keyboard's
hands are seated (rule K below), though since 2026-09-18 that seat is unity and the ride carries
the hand balance.

#### The global stereo and balance rules (operator rulings 2026-09-16)

"consorts should always be well spread stereo"; a single keyboard "Spread by register"; "make these as
global rules, applied everywhere", scope "Stereo and balance"; the keyboard's left-hand seat, "yes". All
are applied once, in `load_consort`, from instrument data; no consort authors a pan, a duck, or a
keyboard hand's level.

A **body** here is one performer: the formation's `PartSpec.body` (L004), never the instrument
(`nvoice_parts.md` §8.1, built at the parts core's K9b) -- a keyboard's hands are one body, the one violin of
`violin_duo` one body, and two flutes would be two bodies and two pans. `consort_bodies(consort, formation)`
reads the bodies in FORMATION order (the order their parts first appear; part index = track) and each body's
parts in its `BodySpec.order` (top to bottom); the formation loader already holds a body's parts contiguous in
part order (`common.formation_rules`), so the rules re-check no adjacency. A **keyboard** is a body whose
instrument file declares two or more actuators and which carries two or more sounding parts (the keyboard test
stays on the instrument, `nvoice_parts.md` §6.1; the part-count half since stage O: the organ trio seats three
single-line players -- manual I, manual II, pedal -- on one three-actuator instrument, three bodies and three pans,
none a keyboard). The foundation (the part a keyboard consort's row seats on `left_hand`) is always the formation's last
part and the last of its body's order -- the formation loader refuses anything else -- so a keyboard body's
last part is its bass. Only SOUNDING parts form bodies: a voice declaring
`placeholder: true` (a compose-time partner the consort is not auditioned with)
belongs to none and sits `0.0`. The declaration silences
nothing -- a render without `--voice` still sounds the placeholder.

**Stereo** (`src/mix/consort_stereo.py`):

| bodies | pans |
|---|---|
| S1, one body with 2+ actuators | by the body's order: the first `+0.35` (right) ... the last, the foundation, `-0.35` (left), the parts between evenly spaced (3 parts: `+0.35 / 0.0 / -0.35`) |
| S1, one body with one actuator | every voice `0.0` |
| S2, two | the first body in formation order `-0.5` (left), the second `+0.5` (right) |
| S3, three | the first two `-0.5` / `+0.5`, the third -- the last part's body, the foundation's -- `0.0` |
| S4, four | alternate sides in formation order, outside in: `-0.6`, `+0.6`, `-0.2`, `+0.2` -- every adjacent (crossing) pair on opposite sides (`nvoice_parts.md` §8.1; decided under the operator's delegation at R4, §10.6 item 5, for his asynchronous veto) |
| five or more | refused: no rule defined yet |

The pans are the same values the pre-K9b register-and-instrument grouping gave every shipped consort: a
keyboard body's order is its register order, and each shipped consort's bodies run top to bottom in formation
order with the foundation's last.

In a consort of several bodies every voice of a body takes the body's position (the hands of
`flute_harpsichord` both sit at `+0.5`).

**Left-hand seat** (`src/mix/consort_keyboard_seat.py`), rule **K**: a keyboard body of two or more voices
(the class S1's spread applies to) seats its bass -- the LAST sounding part of the body's order (K9b), the
foundation part its consort row puts on the left hand, never a register read -- `keyboard_bass_seat_db` under its other voices. That value is
**`0.0` since 2026-09-18** (operator's ear), so the rule seats every hand of a keyboard body at
`0 dB` and the DUCK carries the whole hand balance: whichever hand leads sits at unity, the other
`depth_db` under (§4.3). It held `-3 dB` until then, which double-counted the duck once the duck
began following the carrier — the seat and the depth were measuring the same thing. The rule stays, as the one
place a keyboard's seats are decided. The rule owns every seat of such a body, so an authored `level_db` on any of its voices
is refused. Every other voice keeps its authored `level_db` (unity when none): the `harp` declares one
actuator, so its authored `-3 dB` left-hand seat stands; `recorder_duo`'s bass recorder `-7 dB`.

**Balance** (`src/mix/consort_accompaniment.py`), wherever one keyboard body sounds beside one or more
solo (single-actuator) bodies:

- **B1** the keyboard plays its lighter registration when its mix declares one
  (`accompanying_registration` in `data/humanisation/mix/<mix>.yaml`: `harpsichord` -> `harpsichord_lute`);
  a mix declaring none keeps its mix. The declaration is render data, beside the mix it lightens, not in
  the compose-side instrument file (A005).
- **B2** a measured consort may override the house cut via its own `accompanying_keyboard_db`. Every keyboard voice's level is its seat (rule K) plus `accompanying_keyboard_db` (data,
  **-6 dB**): both hands `0 -> -6` (the left hand went `-3 -> -9` while rule K's seat was `-3`). Since 2026-09-18 that seat is the WHOLE
  relief while a soloist leads — §4.3's `min` sees the hand is already further back than the duck
  depth and leaves its ride flat, where it used to stack a second `-3` to `-9 / -12`.
- **B3** every solo voice's duck is false (§4.1).

Everywhere else each voice keeps its authored `mix`, its seat and its duck -- a consort of keyboards only too
(operator ruling 2026-10-03, `harpsichord` with `four_duo`: two harpsichords, no accompanist; its lines TRADE between the
players' like hands at subject entries, routed in the MIDI build after each line's phrasing, each seat's level ride
the ride of the line it carries -- `src/mix/duo_trades.py`, the formation's `trades`). Two keyboards beside a
solo instrument are refused. Both dB values above are read from `data/humanisation/balance.yaml`
(`mix/balance_house.py`), not written in the rules' code (operator ruling 2026-09-18). The left-hand
seat stays GLOBAL; the accompaniment cut is the house default a consort may override (B2,
`Consort.accompanying_keyboard_db`). Of these fields only the mix is keyed by the temperament certificate, and
the derived mix is the one the certificate was measured with.

### 5.4 The shared reverb bus (single-instance invariant)

The render clones **one** reverb room, selected per consort (finding 0323): the
generator resolves the bus `.rpp` via `ReaperHost.reverb_room_for(consort_mix.reverb_room)`
— the consort's `reverb_room:` name through `reverb_rooms`, or `reverb_bus` (the
default room) when it names none. Only the SELECTION is per-consort; the single-bus
invariant below is unchanged (one room, fed by all voices — never per-track, which
would be incompatible rooms). Each room's IR is committed in `fx_sources/ir/` beside its
bus. ReaVerb bakes an absolute path into the bus `.rpp`, which goes stale whenever the
checkout moves (#0240, #0470), so the generator never trusts it:
`publisher.reverb_ir.render_bus_text` takes the IR's file name from the chunk, finds it in
`ir/` beside the bus (refusing if absent), and writes its absolute path on this machine into
the cloned chunk (only the path and its length fields change; the rewrite is read back).
Before REAPER runs, the IR is read back out of the generated project and must exist
(`assert_impulse_response_present`) -- a missing IR hangs a headless render on a modal dialog.

When the resolved bus is set, the generator (`reaper_render.py`):

1. clones the resolved bus as **one** aux track (FX chain copied verbatim, identity
   stripped — §5.5);
2. emits one `AUXRECV` on that aux per voice track, referencing the voice's track
   index, with receive volume = the voice's `send` (linear `0..1`); dry stays on
   the voice track, wet lives only on the bus;
3. **asserts exactly one reverb aux** for the render. The generator MUST reject
   any configuration that would produce a per-track reverb (design §6.3). A `send`
   with a resolved bus of `None` (`reverb_bus: None` and no named room) is ignored
   (no aux to receive it).

### 5.5 Per-voice base tracks (supersedes clone-one)

The prototype is selected **per voice** from `fx_sources`, keyed by the voice's MIX stem:
`reaper_render._consort_specs` resolves `ReaperHost.fx_source_for(mix_stem, consort)`, and
`_voice_prototype` parses that saved `.rpp` once (memoised by path, its Sforzando slots
repointed at the tuned patch copies, §3) and takes its first `<TRACK>`. The track rides
`VoiceTrackSpec.prototype` (with the resonator bank, §5.7, and the high-shelf appended after
the sampler when the mix states them) into `build_project`. Each voice
track: FX chain copied verbatim, `<TRACK>` GUID dropped, `FXID` leaf lines
stripped (`_strip_leaf_lines`), so clones/instances coexist with fresh identity.
The degenerate single-instrument consort (all voices one instrument, a keyboard
consort) clones that one fx_source track once per voice. The consort-less `--template`
clone-one route this section superseded is deleted (operator ruling 2026-09-16): with no
consort there is no certificate to speak for the voices (§3, #0412), so such a render is refused.

### 5.6 The render gate (every voice speaks its patch's dialect)

`tools/reaper_render.py` runs `publisher.render_dialect` on every rendered voice BEFORE it builds
the project (which writes the tuned patch copies), so a refused render has no side effect
(2026-09-29, the Philharmonia cello landing's phase B; it replaced `assert_dynamics_present`, which
asked every voice alike for a moving CC1 and so had to be lifted, by flag, for every keyboard):

- **the MIDI** (`assert_voice_speaks`): every switch arm (velocity 1, `midi.midi_played`) is a key
  of the voice's mix map -- an old `.human.mid` armed at the violin's 36/40 is refused on the
  Philharmonia cello (24/25), where those keys sound as notes; a cc voice carries at least two
  distinct values of its target's `dynamic_cc` over its first 100 SOUNDING notes (arms are not
  counted), else it would render dead-flat (#0486, ported); a keyswitch voice arms at least once
  there, else every note plays the default switch. A velocity voice is asked for neither.
- **the patch** (`assert_patch_speaks`, on each library patch the voice's fx_source loads): a cc
  target's `dynamic_cc` is one the patch changes loudness on (`gain|amplitude|volume_(on)ccN`,
  `xf(in|out)_(lo|hi)ccN`; a CC condition such as the piano's `locc64` is not loudness), and a
  velocity target's patch rides no such CC; a keyswitch target's keys all lie in the patch's
  `sw_lokey..sw_hikey`, and a duration target's patch has no switch range.
- `--allow-flat-dynamics` survives only as a MANUAL flag for a deliberately flat, unarticulated
  measurement MIDI (`tools/measure_key_evenness.py --scale-mid`): it waives the moving-CC and
  arm-presence rules, never a foreign arm or the patch rule, and no code path passes it.

### 5.7 The sympathetic resonator bank (2026-09-29)

A voice whose instrument mix has its `open_strings` switched on (§1) gets a resonator bank as the
LAST effect of its track's FX chain, after the sampler and before the room send:
`src/publisher/fx_sources/jsfx/sympathetic_strings.jsfx`, one feedback comb per open string (a
delay of one period through a one-pole lowpass, so it answers every harmonic and its upper partials
die first), added to the voice's own sound (`reaper_render._with_resonance`). The render writes its
sliders (`publisher.sympathetic_strings.resonance_sliders`): each open string of the instrument's
own string set at the pitch the render plays that key -- `patch_intonation_reading.declared_hz`,
the temperament's offset at `reference_hz`, tuned exactly at the fundamental (the loop lowpass's
phase delay is taken out of the delay line) -- then the mix's `decay_s`, `decay_high_s`,
`decay_high_hz` and `level_db`. It is tuned to the DECLARED temperament whichever patch the voice
loads, so a certificate's library-patch twin carries the same bank.

- REAPER loads a JSFX only from its own resource folder's `Effects` (an absolute path in the
  project hangs a headless render on a dialog, measured 2026-09-29), so the render installs the
  committed file at `Effects/serenda/sympathetic_strings.jsfx` -- beside `reaper.exe` for a
  portable install, else under `%APPDATA%/REAPER/` -- rewriting any copy that differs and refusing
  unless the copy then equals it (`install_jsfx`). `.gitattributes` pins `*.jsfx` to LF, and the
  certificate key hashes that form.
- The bank is keyed into the temperament certificate while it is on (§3); with it off the key is
  exactly the key before the bank existed, so no certificate goes stale until an instrument is
  switched on. A voice with no bank keeps its prototype node itself: a switched-off render writes
  the project it wrote before.
- Fixtures: `tests/open_strings_test.py` (the sliders, the install, the key's pinned form) and
  `tests/reaper_render_test.py` (the bank after the sampler only when switched on).

---

## 6. Determinism

Every rule in §1–§5 is a pure function of the `FormalPlan` (itself deterministic
past the A005 boundary) and the four descriptors. The lead timeline is a pure
function of the ONE record §4.1 reads (`mix.resolve._timeline`: the subject entries, else the
owner schedule, else the figuration carriers) × `phrase_grid`; the duck ride is a pure function of
the timeline + the consort; the ramp clamp is arithmetic on span durations. No
RNG. Two renders of the same piece + descriptors are byte-identical. The mix sits
past the engraving boundary like the rest of the performance layer (design §7).

---

## 7. Test matrix (each row ships a fixture it must reject/accept)

1. **Instrument-mix loader rejects**: `fill: 0`; `fill: 2.5`; `velocity_boost: 200`; an
   unknown label key; any unknown top-level key, the retired `rest_threshold` among them; a
   `fill_for` / `boost_for` label outside `ARTICULATION_LABELS`; a `string_ring: 0.9` (at
   or below 1 it rings nothing) and a `string_ring` on a stem whose instrument file
   declares no `strings` actuator; an `open_strings` block with no `string_ring`, a missing or
   extra key, a non-bool switch, an unknown `ring_either_way`, a `ring_either_way_fill` that is not a
   number, at or below 1, above `MAX_FILL` or above `string_ring`, a resonance number that is not a
   number or lies outside its slider range, `decay_high_s > decay_s`, `level_db >= 0`, and more
   than six strings (`tests/open_strings_test.py`). Accepts a fill of exactly `1.0`, a connection fill
   above it (the #0382 cap was lifted 2026-09-17), and every shipped
   `data/humanisation/mix/*.yaml`.
2. **Consort loader rejects**: `len(voices) != voice_count` (names both); a
   duplicate/missing `index`; an authored `pan` or `duck`; a `send: -0.1`; a `duck.level_db`
   at all (the key retired 2026-09-18); a NEGATIVE `duck.depth_db` or voice `duck_depth_db`;
   a missing `instrument`/`profile`/`mix` file; a `duck.default_fill: 2.01` and a duck
   `articulation` fill of 2.01 (above `MAX_FILL`; `tests/consort_mix_test.py`). Accepts a duck
   `default_fill: 1.0`, a connection `default_fill: 1.02` (the #0382 cap was lifted 2026-09-17),
   a `depth_db: 0.0` (never duck), and every shipped `data/consorts/*.yaml`.
3. **Loader split**: `FormationBinding` exposes no render attribute; the
   `Scoring`-building function (`scoring_from_formation`) type-rejects a `ConsortMix`.
   (The A005-boundary guard, §2.1.)
4. **Migration byte-identity**: a `instrumentation:` genre and the equivalent `consort:`
   render byte-identical `.note` and `.rpp`; the engraved-note guard + CP-SAT
   snapshot stay green. (M2's record: since K1 the `instrumentation:` key is refused; K12 deleted it with
   `ResolvedBrief.instrumentation`, a retired knob refused even null.)
5. **M1 byte-identity** *(historical: the M1 record; `bfo_solo_flute.yaml` no longer ships, §1,
   so this row has no live fixture)*: the BFO render with the `_KS_*` constants vs with
   `mix/bfo_solo_flute.yaml` emitted identical MIDI (the constant→data move was
   faithful).
6. **Lead timeline**: a 3-voice fugue's resolved timeline equals
   `[(phrase.span, lead voice of the latest entry at or before it)]` for every phrase (§4.1); the
   union of spans is `[0, total)` with no gap and no overlap. Rejects: `lead_timeline` with no
   entries (A26, never a voice-0 default) and a plan with entries AND an owner schedule (S80);
   an owner schedule's timeline leads each turn's part, a gap before the first turn taking its owner.
   Since WS: an entry with `sounding_parts=(2, 0)` leads with part 2, one with `None` with its
   `lead_voice`; `_subject_parts` rejects `sounding_parts` of one part or a repeated part.
7. **Stretto exemption**: a stretto fixture (two entries overlapping) — the
   non-lead subject-voice's role is LEAD over its entry's window (it is **not**
   ducked); falsifiable against a resolver that consults only the function lead.
   Since WS: one entry with `sounding_parts=(2, 0)` exempts parts 2 and 0 over its window.
   Since WS2 (§4.2): the exemption covers each entry's SOUNDING window -- an entry with `overhang`
   1/2 is exempt to its claimed end plus 1/2, one with `start_offset` 1/4 from its claimed start
   plus 1/4; a block stretto (`sounding_parts=(0, 1)`, `overhang` 1/2) exempts BOTH parts over the
   whole window while the lead timeline still leads with part 0; on a real consort (`recorder_duo`)
   the answering part rides at the lead level over the overhang and below it past the window (read
   from the resolver, never a pinned dB). `entry_window` rejects an empty
   window (`start_offset` at or past `entry_bars * bl + overhang`), and the checker's entry span
   (`driver_spans.plan_spans`) IS `entry_window`; the block-path writer's own rows
   (`rendered_strettos`, `entry_parts`, the driver's block branch) are `entry_renderer.md`'s.
8. **Ramp clamp**: a handoff between two spans each shorter than `ramp_whole`
   yields `h_eff = min(dA, dB)/2`; two adjacent handoffs produce no overlapping
   ramp and a non-empty plateau in any span longer than its bounding ramps.
9. **Ownership**: under a duck, the `note_on` velocity drops by exactly
   `velocity_trim` and the `dynamic` CC1 stream is unchanged vs the un-ducked
   render (only `<VOLENV>`/CC7 carries the balance).
10. **Reverb single bus**: a 3-voice render produces exactly one aux with three
    `AUXRECV`s at the three `send` levels; the generator rejects a fixture that
    asks for per-track reverb; `reverb_bus: None` produces no aux.
11. **Per-voice base**: a mixed consort (flute + oboe + bassoon) instantiates a
    distinct base track per voice; a missing `fx_sources` entry throws naming the
    instrument.
12. **No overlap** (§5.1): under the shipped `wind_trio` duck (`default_fill`
    1.0) a ducked pair on the SAME pitch releases by the re-attack, and on DIFFERENT
    pitches releases exactly at the next onset (it glided past it at 1.02 until
    #0382). The writer's guard (`assert_no_stolen_note`) rejects a same-voice
    same-pitch overlap and accepts an overlap across a pitch change (a chord roll's).
13. **The per-note record** (§5.1, `tests/note_articulation_test.py`,
    `tests/perf_render_phrasing_test.py`, `tests/perf_render_chord_roll_test.py`): refuses a
    `NoteArticulation` with a label outside the set, a zero, negative or float shaping, or a
    non-bool `rest_follows`; a `VoiceCurves` holding a bare label; a missing record
    (`note_at`); a voice's last note claiming a successor; records naming some sounding voices
    but not all; a reprise with records; a roll delay at or past its note's length; and, at the
    source, a metric weight off `[0, 1]` and a profile whose `phrase_end_gate` is outside
    `(0, 1]`, `metric_articulation` outside `[0, 1)`, or `fast_passage_gate` / `melody_legato`
    not positive. Must-reject twins of #0487 (a gated note with no written rest is phrased; a
    small written rest keeps its release) and #0488 (a shaping of 3/4 plays 3/4 of the fill; a
    humanised bar plays its staccato at several lengths, and exactly one with the shaping forced
    to 1), and of the old roll order (a chord releases together; an in-voice chord is phrased
    against the next onset, not its roll gap).
14. **Render gate** (§5.6, `tests/render_dialect_test.py`): refuses foreign arms (36/40 on
    the cello map), a cc voice with no, a constant, or another CC's curve, a keyswitch voice that
    arms nothing, a patch whose switch range misses the map (both directions), a cc dialect on a
    velocity patch and the converse, a wrong dynamic CC, a keyswitch dialect on a patch with no
    switch range, a duration dialect on a switch patch, and half a switch range; accepts a
    velocity voice with no flag, a mixed consort voice by voice, and the VPO, Philharmonia and
    VCSL-piano patch shapes. `--allow-flat-dynamics` waives only the curve and the arms.

---

## 8. Phase map (mirrors design §9)

- **M0** — §1 + §2 schemas + `load_consort` (the §2.1 split) + validators; rows
  1–3 green. Wired to nothing.
- **M1** — §5.1 reads `InstrumentMix`; `_KS_*`/`_LEAD_VOICE_CHANNEL` deleted; row 5.
- **M2** — `consort:` supersedes `instrumentation:`; binding → `Scoring`; pan + a *static*
  lead role (today's voice 0) with lead/duck treatment; rows 4 + (static) 9.
- **M3** — §4 resolver replaces the static role: timeline + stretto exemption +
  ramp clamp + the dB ride; rows 6–8.
- **M4** — §3 `reaper.yaml` + §5.2/§5.3/§5.5 host generator (level `<VOLENV>`,
  pan, per-voice base tracks); row 11.
- **M5** — §5.4 shared reverb bus; row 10.

Each phase: targeted tests + full suite + the byte-identity guard (engraved-note
+ CP-SAT snapshot) before commit.

### Instrument dynamics and registration

An organ registration has a fixed level during a passage. A manual or pedal sound can have its own static seat and patch. Moving to another manual can change the registration. The organ mix's `fixed_registration` setting exempts its voices from role gain and role-based articulation changes. The renderer ignores embedded role CC7 on legacy or cross-rendered MIDI and uses the regulated organ patch at a fixed gain. It bypasses per-note loudness lanes for that mix. Sounding durations and phrasing still use ordinary performance articulation.

Harpsichord has little usable dynamic contrast. Piano, bowed strings, and winds can shape dynamics, subject to their articulation, register and technique. Winds can make a substantial change with breath within the stable-speaking range. Bowed strings can make a wider change with bow force and speed. Piano can make a wide change with touch. The initial mix depths are 1 dB for harpsichord and its lute stop and 4 dB for piano. Wind and string balance retains the existing authored values pending instrument-specific auditions. Depth sets the target contrast. Phrase ownership and the transition time determine whether the requested gain movement makes musical sense.

### Recorder short-note calibration

The alto recorder's short-note probe found a gap between steady-state regulation and initial audibility. The VCSL source patch declares a 300 ms amplitude release, which survives both level regulation and temperament. The existing 0.2–0.95 s window confirms the intended steady-state register rise, but does not measure the build-up within the first 100 ms. Diagnose short-note clarity with a separate attack-window and release comparison, using the same absolute gain across takes. The project-level loudness normaliser operates on the whole render. [Recorder SFZ diagnosis](../../workflow/completed/20261119-113906257279_trace-recorder-quiet-notes-to-the-sfz-attack-and.md) · [castellengo-1999-flute-like-transients](../Tier6_Reference/bibliography.md#castellengo-1999-flute-like-transients).

### Held accompaniment

A duet voice can author a positive `held_duck_db` in its consort row. The renderer multiplies the existing CC7-derived post-sampler gain by an attenuation that follows the partner's lead advantage. A note needs an 80 ms MIDI gate to qualify. The first 20 ms are kept at the existing ride, the extra depth ramps in over 40 ms, and it ramps out over 40 ms from note-off. With overlapping gates the strongest eligible attenuation wins. This field affects the rendered gain envelope only.

The violin–cello consort uses a depth of 2 dB on cello. Its violin patch has controller-dependent onset delay disabled through [the patch playback policy](../../data/tuning/patch_playback.yaml). The dynamics controller still controls gain. See the [loudness calibration reference](../Tier3_Design/loudness_calibration.md) for the basis of both choices.

### Project master and stem audit

The master fader is **0 dB (unity)** in every saved REAPER source and generated project, including the ensemble, isolated voices, and diagnostic probes. Project construction writes `MASTER_VOLUME 1 0 -1 -1 1`, independently of the source template. Consort track seats, role rides, and sends own the relative voice levels. The final programme gain is applied to the rendered file by the loudness normalizer.

Before publishing any comparison of voice loudness, inspect the master gain in the saved sources and in the generated ensemble and stem projects. Confirm common export gain, with individual stem normalization disabled. Record the master, the track seats and automation, the room sends, and any programme gain. Reject a cross-voice comparison if the shared gain reference cannot be established. When a diagnostic combines isolated stems, also check that their sum matches a dry ensemble render at the same track and master gains before relying on the result.

Report loudness differences in dB. For an absolute reading, report dB and state the meter and its reference, such as programme loudness measured with BS.1770 relative to digital full scale. Label sample peaks as dBFS and estimated true peaks as dBTP.
