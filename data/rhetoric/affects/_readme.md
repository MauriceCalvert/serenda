# affects

**One named affect per file.** An *affect* is the baroque passion a genre is composed in
(`Freude` = joy, `Klage` = grief, ...); `<affect>.yaml` sets mode brightness, tempo
character, rhythmic archetype, the key set the home key is drawn from, and the default
dramaturgic arc. A genre's `default_affect` (or a `--affect` brief flag) names the stem; the
loader lower-cases it and opens `<name>.yaml`. Eight files ship:

- `freude.yaml`: **Freude**, joy
- `klage.yaml`: **Klage**, lament (also complaint, or a legal action/lawsuit)
- `majestaet.yaml`: **Majestät**, majesty
- `sehnsucht.yaml`: **Sehnsucht**, longing, yearning (a deep, often wistful longing with no perfect English equivalent)
- `seufzer.yaml`: **Seufzer**, sigh
- `stolz.yaml`: **Stolz**, pride (as an adjective, *stolz* means "proud")
- `zaertlichkeit.yaml`: **Zärtlichkeit**, tenderness, affection
- `zorn.yaml`: **Zorn**, wrath, anger (stronger and more elevated than everyday *Wut*)

Every file is one instance of the same schema, documented once below. The load, parse and
validation live in **`brief/brief_resolver_affect.py`** (`resolve_affect`); the resolved
values thread into the `ResolvedBrief`. Two keys are read by other modules (noted per key);
one more, `name`, is read by no production reader (below).

The affect YAML is treated as untrusted external data: an out-of-set value is a hard error
naming the fix, never a silent fallback.

**The key set is closed (#0397).** `load_affect_data` is the one read every affect reader goes
through (`resolve_affect`, and `driver_scoring.resolve_tension_curve`). It refuses a file that is
not a mapping, and any key no reader reads. The message names the file, the key and the legal set,
so a misspelt `mods:` cannot ride through. The legal set is `AFFECT_KEYS`, one group per reader.
Add a key only together with its reader, and add it to that reader's group or the load refuses it.

The set was closed at TWO levels until 2026-09-21: there was a nested `interval_vocabulary:` block
with its own `INTERVAL_VOCABULARY_KEYS`. The block and three sibling keys were retired entire
(#0440, below), so there is one level now.

## The keys

### Consumed by `brief_resolver_affect.py` (required unless noted)

*Consumed* here means parsed, validated and threaded onto the `ResolvedBrief`, where a live
reader acts on it. Every key in this section passes that second test; the four that did not are
in **Removed** below.

- `mode` — `major` or `minor` (`VALID_MODES`). Sets the scale the piece is built on.
- `rhythmic_archetype` — one of `running`, `dotted`, `suspensive`, `mixed`
  (`VALID_RHYTHMIC_ARCH`). `running` makes the piece draw its final from Bach's real finals
  (`composition_model/base.py`).
- `tempo_term` — an Italian tempo term (`Allegro`, `Grave`, `Maestoso`, ...). **Optional;
  may be null**, which means "leave the score unmarked". When present it must be in
  `data/rhetoric/tempo_terms.yaml`'s words (`planner.tempo_terms`) or the parse throws. The BPM is derived from
  this term in the piece's metre/density context downstream (finding #0065); a genre's own
  `tempo:` overrides. The density in that derivation is the PLANNER's own
  (`planner.tempo._counted_density`, off the genre grain and the metre), never an affect field.
- `key_set` — a non-empty list of key names in this affect's mode (major `[C, G, D, ...]`,
  minor `[Cm, Dm, ...]`). Also read by `brief/brief_resolver_journey.py`, which seed-draws
  the piece's home key from it.

### Consumed elsewhere

- `default_tension_curve` — a curve name in `data/rhetoric/tension_curves.yaml`. **Required**
  (v1_plan ruling 4): `driver_scoring.resolve_tension_curve` asserts it exists and uses it as
  the arc when the brief names no `tension_curve`. It reads the file through
  `load_affect_data`, so it refuses an undeclared key too. Not read by `_parse_affect`.

### Read by no production reader

- `name` — the affect's display name. The loader keys off the filename stem, not this, and
  nothing under `src/` reads it. The lab's toolbar (`tools/lab/lab_core.meta`) keys its affect
  menu off it, so it is not provably unread and stays legal.

### Removed

- `notes_per_bar`, `contour`, `sequenceability_weight` and the whole `interval_vocabulary:`
  block (`step_bias`, `max_leap_semitones`, `ascending_bias`, `chromaticism`,
  `min_characteristic_leap_semitones`) were **removed from all eight files 2026-09-21**
  (operator ruling, #0440). They were parsed, range-validated and carried onto the
  `ResolvedBrief`, and then read by no planner, realizer or checker: they shaped no note. Their
  consumers had gone with the kopfmotiv engine and the joint subject path. A file still carrying
  one is refused, naming it.

  What each MEANT, so the information is not lost: `notes_per_bar` was "the subject/figure
  density band"; `contour` the line's overall shape (`arch` / `ascending` / `descending` /
  `mixed`); `sequenceability_weight` "how readily the subject may be sequenced"; `step_bias`
  "how strongly the line prefers steps over leaps"; `max_leap_semitones` "the largest leap
  admitted" (never the physical ceiling, which was excised 2026-08-31); `ascending_bias` the
  upward/downward tendency; `chromaticism` `none` / `chromatic_passing` / `augmented_sixth`;
  `min_characteristic_leap_semitones` "the smallest leap that counts as characteristic".

  Wiring the density band back was REFUSED in the same ruling: it would mostly repeat what
  `rhythmic_archetype` already does, and it would replace today's per-seed variety with a fixed
  band per mood — fewer pieces, not better ones.

  The ruling's second half, also deliberate: the four left `brief_keys.RECORDED_KEYS` too, so a
  `.brief` written before that date is refused as INPUT. Three such files exist in the repo and
  nothing re-loads them; re-compose from the seed, or delete the four keys from the file.
- `key_character`, a `bright` / `dark` gloss on the key set, was read by nothing at all (not
  `src/`, not the tools, not the lab). It was removed from all eight files 2026-09-16 when the
  key set closed (#0397), and a file still carrying it is refused.
- `archetype_bias_refinement`, a list of subject archetypes the affect leaned toward, had no
  reader either and was removed from every affect file 2026-09-15 (operator ruling, #0375). A
  stale copy is now refused too.
