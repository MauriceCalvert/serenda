# consorts

One **consort** per file. Each keyboard has one file with `layouts`, `default_layouts` by voice count, and a `default_voice_count` for tools that do not start from a brief. A brief records `consort`, `voice_count`, and the selected `consort_layout`. Mixed ensembles with one fixed arrangement keep a single `formation` and `voices` list. In the CLI, `--voices` requests a genre-supported count and `--consort-layout` requests an explicit layout.

For keyboards the certificate owner is `<consort>--<layout>`. Certify an explicit layout with `--consort <name> --consort-layout <layout>`. The organ's `ground`, `trio` and `toccata` layouts retain distinct part and mix bindings. The harpsichord's `four_hands` and `four_duo` layouts bind one and two players respectively.

Each file: `<name>.yaml` binds a genre's voices to real instruments and to their
render treatment -- which player sounds each voice, how it is seated in the mix (pan, reverb
depth, static level), and the dynamic lead/duck balance between voices. A genre names one with
`consort: <stem>` (`data/genres/`); the consort replaced the flat `instrumentation:` list (retired at
the N-voice parts core's K1, deleted at its K12).

The loader (`src/mix/consort_loader.py`, `load_consort`) SPLITS the file into two objects that
share no data -- the machine-enforced A005 boundary (render fields can never reach the planner):

- the planner-facing `FormationBinding` -- the consort's formation and each part's instrument row,
  scored by `driver_scoring.scoring_from_formation` into the compass clamp (it fed the clamp exactly as
  the retired `instrumentation:` list had, byte-identical engraving). `brief_resolver_instrument.py`
  reads the binding's single-line stems (`FormationBinding.single_line_stems`) via `load_consort_binding`.
- the render-facing `ConsortMix` -- the per-voice profiles / mixes / pans / sends / level seats /
  ducks and the balance, consumed by `reaper_render` and the mix resolver. Its pans, and its mixes,
  levels and ducks, are DERIVED there by the global rules below, once, so the humanisation and the
  REAPER project agree.

Dataclasses and validation: `src/mix/consort_descriptor.py` (`build_consort`, `ConsortVoice`,
`Consort`) and `src/mix/consort_balance.py` (`Balance`, `LeadTreatment`, `DuckTreatment`). Each
voice's `instrument` / `profile` / `mix` stem MUST resolve to a file in `data/instruments/`,
`data/humanisation/instruments/`, and `data/humanisation/mix/` respectively, or the load throws
naming the path (`validate_consort_libraries`). The voice COUNT must equal the selected genre's
`voice_count`, and the indices must be exactly `0..N-1` in order (a gap or duplicate throws).

A keyboard consort (`harpsichord`, `organ`, `piano`) binds the SAME instrument to every part --
one polyphonic player -- and seats each part on a hand: the foundation on `left_hand`, every other
part on `right_hand` (its formation's parts are `band: body`, so the hands wander and plan in the
keyboard's union band). A duo/consort (`violin_cello`, `recorder_quartet`) binds one instrument per part,
each its own player in its own compass. The ORGAN TRIO (`organ / trio`, stage O) binds ONE instrument,
`organ_two_manual`, to three players: each row seats its part on its own actuator (manual I, manual II, the
pedal), and the formation makes each a separate body -- three single-line players on one organ, none a keyboard
(a keyboard is a body of two or more parts on a multi-actuator instrument, nvoice_parts.md S6.1). The sound a part plays is its row's `mix` stem's fx_source
(`reaper.yaml` `fx_sources`), so every row with `mix: cello` -- `cello_solo`, the duos
`violin_cello` and `flute_cello`, and `violin_solo`'s
placeholder -- plays the one generated Philharmonia cello since 2026-09-28 (the VPO cello before).
A MIXED consort (`flute_harpsichord`) binds a keyboard HAND
per keyboard part beside single-line instruments: the flute on part 0, the harpsichord's `right_hand`
and `left_hand` held for the whole piece by parts 1 and 2 (`band: own`), the two hands still one
player (docs/Tier3_Design/consort_hand_binding.md). The planner receives the consort as a FORMATION
BINDING (`common.domain_formation.FormationBinding`, scored by `driver_scoring.scoring_from_formation`,
docs/Tier3_Design/nvoice_parts.md S2.3).

## Every consort renders under a temperament certificate

A consort renders only while `data/tuning/certificates/<name>.yaml` holds its **temperament
certificate** (finding #0412): the evidence, measured once on a probe rendered through the
consort's own tracks with and without the Werckmeister bends, that every voice sounds them at
full size in every register it can sound, at A4 = 415 ([its readme](../tuning/certificates/_readme.md)).
A new consort needs one before its first render, and editing a voice's `index`, `mix` or
`instrument` (its compass) makes the certificate stale, so the render refuses until the consort is
re-certified:

```
.venv\Scripts\python.exe tools\certify_temperament.py --consort <name>
```

`send`, `level_db`, `profile` and `balance` cannot move a pitch and are not keyed: tune them by ear
freely. Nor are the derived pan and duck.

## Stereo and balance are global rules, never authored (operator rulings 2026-09-16)

"consorts should always be well spread stereo"; a single keyboard "Spread by register"; "make these as
global rules, applied everywhere"; the keyboard's left-hand seat, "yes". The loader derives them for
every consort (docs/Tier4_Specs/render_mix.md section 5.3) and REFUSES a voice row that authors `pan` or
`duck`, or a `level_db` on a keyboard's hand.

The rules count SOUNDING voices only. A voice marked `placeholder: true` -- a compose-time partner the
consort is not auditioned with, `violin_solo`'s cello -- belongs to no body and sits centre. It changes
nothing composed or rendered: a render still sounds it unless `--voice` leaves it out.

- **Stereo** (`src/mix/consort_stereo.py`). A body is the formation's body (`PartSpec.body`, the
  performer), never the instrument (the parts core's K9b): two flutes would be two bodies. Bodies are
  read in formation order, each body's parts in its `order`. One body with two or more actuators (a
  keyboard) spreads by that order: the first part +0.35, the last (the foundation) -0.35, the parts
  between evenly spaced. One single-actuator body: centre. Two bodies: the first -0.5, the second +0.5.
  Three: the first two -0.5 / +0.5, the third (the foundation's body) 0.0. Four or more: refused. A
  body's parts share its position.
- **Balance** (`src/mix/consort_accompaniment.py`). Where one keyboard accompanies solo instruments, the
  keyboard plays its mix's `accompanying_registration` if it declares one (harpsichord -> harpsichord_lute),
  every keyboard voice sits 6 dB under its seat, and the solo voices never duck. A hand seated that far
  back takes no further duck (below): 6 dB is already past the house depth.
- **Left-hand seat** (`src/mix/consort_keyboard_seat.py`). A keyboard body of two or more voices (the class
  the keyboard spread applies to) seats its bass -- the last sounding part of its body's order, the part
  the consort seats on the left hand -- `keyboard_bass_seat_db` under its other voices. That value is UNITY since
  2026-09-18 (operator's ear), so every hand of a keyboard body seats at 0 dB and the DUCK carries
  the hand balance: whichever hand leads sits at unity, the other `depth_db` under. The
  rule owns those seats, so a
  `level_db` authored on any hand of such a body is refused. Every other voice keeps its authored
  `level_db`: the harp declares one actuator, so its -3 dB left-hand seat stays authored.

| consort | pans | levels (dB) | derived mix / duck |
|---|---|---|---|
| `harpsichord`, `clavichord`, `piano` | +0.35 / -0.35 | 0 / 0 | as authored / all duck |
| `organ` | +0.35 / -0.35 | 0 / 0 | fixed registration / neither hand ducks |
| `harpsichord / three_fixed` | +0.35 / 0.0 / -0.35 | 0 / 0 / 0 | as authored / all duck |
| `harpsichord / four_fixed` | +0.35 / +0.117 / -0.117 / -0.35 | 0 / 0 / 0 / 0 | as authored / all duck |
| `harp`, `violin_duo` (one single-actuator body) | 0.0 / 0.0 | as authored (harp 0 / -3) | as authored / all duck |
| `violin_solo` (one sounding body; the cello a placeholder) | 0.0 / 0.0 | as authored | as authored / all duck |
| every duo (`violin_cello`, `flute_cello`, `oboe_violone`, `recorder_alto_bassoon`, `recorder_duo`) | -0.5 / +0.5 | as authored | as authored / all duck |
| `wind_trio`, `recorder_trio` | -0.5 / +0.5 / 0.0 | as authored | as authored / all duck |
| `organ / trio` (manual I, manual II, pedal: three one-part bodies on one three-actuator organ, none a keyboard) | -0.5 / +0.5 / 0.0 | 0 / 0 / 0 | fixed registration / no duck |
| `recorder_quartet` (consort_4: soprano, alto, tenor, great bass -- four bodies, S4) | -0.6 / +0.6 / -0.2 / +0.2 | 0 / 0 / 0 / 0 | fixed registration / no duck |
| `florence` (consort_4: soprano, alto, bass recorder, bass viol -- four bodies, 2026-10-03) | -0.6 / +0.6 / -0.2 / +0.2 | 0 / 0 / 0 / 0 | fixed registration / no duck |
| `harpsichord / four_duo` (keyboard_duo_4: TWO harpsichords, two parts each; keyboards only, so no accompanist, 2026-10-03) | -0.5 / -0.5 / +0.5 / +0.5 | 0 / 0 / 0 / 0 | as authored / all duck |
| `harpsichord / four_hands` (keyboard_4_hands: ONE harpsichordist, two hands, every vertical within reach; one keyboard body spread by register, S1; 2026-10-03) | +0.35 / +0.12 / -0.12 / -0.35 | 0 / 0 / 0 / 0 | as authored / all duck |
| `flute_harpsichord` | -0.5 / +0.5 / +0.5 | 0 / -6 / -6 | hands `harpsichord_lute`; flute never ducks |

## Top-level keys

- `formation` -- **required.** The ensemble class this consort plays (`data/formations/<stem>`,
  nvoice_parts.md §2): its parts, the body (player) of each, and each body's constraints. Read by the
  consort loader (`mix.consort_loader`), which builds the planner's `FormationBinding` from it.
- `voices` -- **required.** A non-empty list, one entry per voice, in the formation's PART order (row i
  plays part i).
- `balance` -- optional mapping (defaults applied when absent): the dynamic lead/duck treatment
  shared by all voices.

## voices[] -- per-voice binding

Each entry is a mapping (`ConsortVoice`). The first four keys are **required**; the seats are
optional with unity defaults.

- `index` -- **required.** 0-based voice slot = the TRACK = the formation's part index (`>= 0`), never a
  register rank: a part keeps its index when it crosses another. Entries are sorted by index; the set
  must be exactly `0..N-1`.
- `part` -- **required.** The formation part this row plays (row i = part i, checked by the loader).
- `instrument` -- **required.** A `data/instruments/` stem: the COMPOSE instrument whose compass
  clamps this part. With `part` and `actuator`, the only fields the planner sees.
- `actuator` -- the actuator of a multi-actuator instrument (`right_hand` / `left_hand` of the
  harpsichord) this part sits on: **required** on every row whose instrument declares two or more
  actuators, refused on a single-actuator one. Refused at load, naming the fix: an actuator the
  instrument does not declare; a keyboard row naming no actuator; an `actuator` on a single-actuator
  instrument; `actuator: null`; and one hand HELD by two `band: own` parts (a held hand plays one
  line). `band: body` parts share their seating hand (harpsichord3's two upper parts both sit on
  `right_hand`) and plan in the keyboard's union band. A HAND-FREE part (KB3.1, `band: body` only) names two or
  more as `actuators: [right_hand, left_hand]` (KB3's deleted `harpsichord3_free` middle): it rides their union, its hand chosen
  per chord window (`hand_of`, KB3.7); a list of one, both keys, a repeated or undeclared name, a list on a
  single-actuator instrument or on a `band: own` part are refused; a `band: own` part holds its hand for the whole
  piece and PLANS in that hand's own band (right hand [53, 84], left [41, 65] on the harpsichord) while
  its COMPASS stays the whole keyboard's, so the hands keep their registers but may still reach into
  each other's keys (#0400).
- `profile` -- **required.** A `data/humanisation/instruments/` stem: the timing/velocity
  humanisation physical profile for THIS voice -- each voice is humanised by its own (2026-09-15).
  The profiles of one consort must agree on the tempo terms (every `rubato_*` field and whether
  timing is enabled -- one ensemble plays one tempo), or the compose throws naming them. Several
  consorts written when humanisation was single-profile still name the treble's profile for every
  voice; re-profiling them changes their render and is an ear decision.
- `mix` -- **required.** A `data/humanisation/mix/` stem: the render-mix articulation character
  for this voice at the FLAC render.
- `pan` -- **refused.** Derived by the stereo rule above.
- `send` -- optional float in `[0.0, 1.0]`, default `0.0`: depth into the shared convolution
  reverb room (higher = further back / wetter). Ear-tuned per instrument.
- `level_db` -- optional float, default `0.0` (unity), clamped to `[DUCK_DB_MIN, LEAD_DB_MAX]`: the
  AUTHORED seat, to which the balance rule adds -6 dB for a keyboard accompanying solo instruments;
  **refused** on a hand of a keyboard body of two or more voices, whose seats the left-hand rule derives;
  the voice's STATIC loudness seat, applied at the render edge as the track VOLPAN volume
  (render_mix S5.3). It is a seat like send, NOT the dynamic balance ride below -- the two
  compose multiplicatively: a voice SOUNDS at seat + ride dB, which is why the duck is measured
  against the leading voice rather than subtracted from this seat (below). It exists
  because some instruments have no touch dynamic (the Sforzando harpsichord ignores note
  velocity), so a track gain is the only way to seat one hand gentler.
- `placeholder` -- optional bool, default `false`: the voice is a compose-time partner the consort is not
  auditioned with, so the stereo and balance rules leave it out of every body (it sits centre). It is
  render-side only and silences nothing.
- `duck_depth_db` -- optional float in `[0, 24]`: how far under the LEADING voice this one sits when it
  follows. The most specific of the four levels the depth resolves through (voice, then the consort's
  `balance.duck.depth_db`, then the instrument mix's `duck_depth_db`, then the house
  `data/humanisation/balance.yaml`); omit it unless this line must recede more or less than the rest of
  its body. Operator ruling 2026-09-18: ducking is data, per instrument and per voice.
- `duck` -- **refused.** Derived by the balance rule above: a solo instrument a keyboard accompanies
  never ducks -- it plays as the lead throughout (its instrument's own fills and velocity, its level
  ride flat at `balance.lead.level_db`) however the lead moves among the other voices (render_mix
  §4.1; operator ruling 2026-09-15 for `flute_harpsichord`, "flute can't duck here"). Every other
  voice takes the lead/duck ride.

## balance -- the dynamic lead/duck (`Balance`)

The whole block is optional; each field defaults. In any span the foreground voice is the LEAD
and every other voice is DUCKED (attenuated to make room), with a `ramp_ms` handoff between them.

- `ramp_ms` -- float in `[0.0, MAX_RAMP_MS]`, default `0.0`: the lead<->duck level-handoff ramp
  (render_mix S4.3). Consorts use `120.0`.

### balance.lead (`LeadTreatment`)

- `level_db` -- float in `[0.0, LEAD_DB_MAX]`, default `0.0`: where the leading voice sits (a
  small lift is allowed; it plays its instrument's articulation at face value).

### balance.duck (`DuckTreatment`)

The three attenuators are disentangled (the ownership rule, S4.4): `depth_db` owns the whole
loudness relief, `velocity_trim` is attack-bite only, and the dynamic CC shape is never touched.

- `depth_db` -- optional float in `[0, 24]`: how far under the LEADING voice a following voice sits,
  positive. It is a CONTRAST, not a subtraction from the voice's own seat, so one number means one
  audible depth however each voice is seated -- and a voice whose seat already puts it further back
  than the depth is left alone, its ride flat. Omit it for the house depth
  (`data/humanisation/balance.yaml`); every consort but the solo rigs does. `0.0` never ducks at all
  (`cello_solo`, `violin_unaccompanied`, `violin_solo`, `violin_duo`: one sounding body, nothing to recede
  behind).
  The retired `level_db` -- an absolute level the seat was added to, until 2026-09-18 -- is refused
  by name.
- `velocity_trim` -- int in `[0, MAX_TRIM]`, default `0`: velocity subtracted from a ducked
  note's attack (softens the onset bite only), floored at `MIN_PLAYED_VELOCITY` (2); velocity 1
  is the keyswitch arm's.
- `default_fill` -- optional fill as a number or `"p/q"` string (parsed to an EXACT Fraction,
  `> 0`, `<= MAX_FILL` = 2): the played-length fill a ducked note takes when its label is not in
  the `articulation` override. REPLACES the instrument mix's own default for ducked notes (the
  duck cushions). `1.0` = release exactly as the next note sounds; above 1 CONNECTS into the next
  note across a pitch change (a note still releases by the voice's next re-attack of its own
  pitch, however many notes later that comes -- `exordium_played_length._connection_fill`). From 2026-09-15
  to 2026-09-17 a fill above 1 was refused (finding #0382: one temperament bend per voice channel
  could not tune two sounding notes); the temperament is tuned into the patch since #0469 and the
  operator lifted the cap. The sustained consorts sat at 1.02 (florence 1.15) until 2026-09-15
  and are at 1.0 now. Absent -> the instrument's own `default_fill`.
- `articulation` -- optional map `{label: {fill, velocity_boost}}` (same shape as an instrument
  mix's `articulation`, same `(0, 2]` fill bound): per-label fill overrides for ducked notes. Each label is validated
  against the legal `ARTICULATION_LABELS` set (A003 drift guard). Typically just
  `staccato: {fill: ...}` to soften the ducked detach.
