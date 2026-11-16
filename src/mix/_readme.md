# mix

The **render mix** — who plays what, how each instrument articulates, and how the voices are
balanced against each other over time. This is the bridge from a composed piece to an audio
render.

**The consort**

- `consort.py` — the single named selection of who plays what and how the voices sit.
- `consort_loader.py` — load `data/consorts/<name>.yaml` and split it into its parts.
- `consort_descriptor.py` — the parsed descriptor dataclasses.
- `consort_actuators.py` — refuse a voice binding a keyboard hand its instrument cannot give (one hand, or a
  hand-free part's list of two or more, `band: body` only: KB3.1).
- `consort_balance.py` — the dynamic part of a consort.
- `consort_stereo.py` — the global stereo rule: every voice's pan, derived from the formation's bodies
  (`PartSpec.body`, never the instrument) in formation order and each body's `order` (the parts core's K9b).
- `consort_keyboard_seat.py` — the global left-hand seat: the last part of a keyboard body's order seated
  `keyboard_bass_seat_db` under its other voices (house data, `0.0` since 2026-09-18).
- `consort_accompaniment.py` — the global balance rule: a keyboard accompanying solo instruments
  (its lighter registration, 6 dB under, the solo never ducks).
- `instrument_mix.py` — how one instrument articulates, and the MIDI dialect its patch speaks
  (a required `target:` and its own `keyswitch:` map; 2026-09-29).
- `mix_string_ring.py` — the string set a bowed instrument's render reads: where the bow
  crosses UP, so the lower string it leaves can ring under the next note -- and, with the
  instrument's open strings switched on, where it leaves a string nothing damps either way.
- `mix_open_strings.py` — an instrument mix's `open_strings` block (2026-09-29): the
  per-instrument switch, which notes ring either way (`open_strings` / `every_note`), how long they
  ring crossing down (`ring_either_way_fill`, 2026-09-30), and the sympathetic resonator bank's decay
  and level.
- `mix_treble_fill.py` — an instrument mix's `treble_fill` block (2026-11-16): a connecting fill that
  rises with pitch between two keys, read by `exordium_played_length._performed_note` between the role's
  fill and the player's shaping (the piano's treble holds its key longer).
- `mix_fill.py` — a played-length fill as the render reads it from YAML: parsed exactly
  (`Fraction(str(x))`) and refused outside `(0, MAX_FILL]` -- every fill the mix layer reads
  (split out of `instrument_mix.py` 2026-09-30, so the open strings parse theirs by the same rule).

**Resolution**

- `resolve.py` — the resolver: consort + composition → the per-voice render instructions. Who
  leads is read from ONE record: subject entries, else the plan's owner schedule, else the
  figuration spans' carriers; a plan with entries AND an owner schedule is refused
  (render_mix.md §4.1, nvoice_parts.md S80).
- `mix_resolve_timeline.py` — the lead timeline from subject entries (a plan with none is refused:
  no voice-0 default, nvoice_parts.md A26) and the subject-statement exemption. Both read an entry's
  SOUNDING parts: `EntrySpec.sounding_parts` when set (a stretto: its lead, then the part that
  answered it, both exempt -- a deployed woven stretto's, nvoice_parts.md S10.6 item 150; a block
  `stretto`'s or `mirror_stretto`'s lead and companion, item 164), else its planned `lead_voice`.
  The exemption spans each entry's SOUNDING window (`common.entry_window`, item 165).
- `mix_resolve_carrier.py` — who leads a figure: `owner_timeline` (each owner turn's part, the spun
  Forms) and `carrier_timeline` (each span's lead part, or the formation's first part (handed in by
  `resolve_mix_plan`) where it names none: the Forms with no owner schedule); both total and gapless.
- `mix_resolve_reference.py` — the lead reference a following voice ducks against (the duck is a
  contrast under the leader, render_mix.md §4.3).
- `balance_house.py` — the house balance numbers (`data/humanisation/balance.yaml`): duck depths and
  the global seats.
- `mix_resolve_ride.py` — the per-voice dB level ride.
- `mix_resolve_intervals.py` — interval algebra over half-open whole-note spans.
- `mix_resolve_types.py` — the writer-facing data types.
- `duo_trades.py` — the TRADES of two keyboard players (a formation's `trades`, two harpsichords step 2, 2026-10-03):
  at subject entries, the players' like hands exchange the lines of a trade pair at a clean, spaced, playable bar line,
  each entry answered from the other instrument; the MIDI build routes each line's notes (in note order, so a
  humanised performance routes as its score) and level ride onto the (player, hand) seats.
  *Line reading (G3d, `docs/Tier3_Design/scarlatti_grips/design.md` S13.2 risk 1):* `duo_trades_plan._seat_move`
  reads each line's notes raw, so a same-voice chord's members would read as melodic neighbours. It is off the
  grip path: trades exist only on two-harpsichord formations, which no gripping genre (scarlatti, `keyboard_2`, one
  player) rides. A formation that both trades and grips must read its lines through `theory.voice_line` first.

**The machine edge**

- `reaper_host.py` — the adapter that drives REAPER to audio.

## Outputs

Per-voice render instructions — instrument assignment, articulation, and a level ride over
time — and, through the REAPER host, the rendered audio itself. Timbral contrast matters here:
same-family voices blend, which costs voice clarity.
