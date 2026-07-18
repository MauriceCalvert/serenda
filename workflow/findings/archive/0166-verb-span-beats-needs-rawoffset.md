---
id: 166
slug: verb-span-beats-needs-rawoffset
severity: low
scope: analysis/device/verb_measure.py, analysis/device/verb_mine.py, analysis/docs/verb_recipe_mining.md
rules: [D014]
blocked_by: []
disposition: implemented
---

# Verb `span_beats` (in beats) needs `rawOffset`; the `.txt` mine emits `notes_per_run`

The generative `grammar.yaml` verb-recipe (`docs/Tier3_Design/grammar_yaml_schema.md`
§verb-recipe) carries `span_beats` -- a verb gesture's beat-extent. Item-1 verb mining
(`mine_verb_recipes`) reads the committed decorated `.txt`, whose token is
`PITCH:DEG:RHY:FLAGS` -- it carries note **values** but **no offset**. Without offsets a
run's true onset span is not recoverable: rests are invisible, and on a collapsed
single-voice piece (BWV846: `voices 1`) a sustained frame and its running figuration are
interleaved into one token stream, so summing durations both double-counts elapsed time and
ignores rests. So a beat-valued `span_beats` cannot be mined soundly from the `.txt`.

Item 1 therefore emits `notes_per_run` (the exactly-observable run length in notes, `[p25,
p75]`), which the executor combines with the mined `currency` to get a beat span at
generation time. This is the D014 escalation reference for that deferral.

## Repro
`analysis/runs/wtc_prelude/verb_recipes.yaml` carries `notes_per_run` (e.g. `V.trill:
notes_per_run: [5, 15]`), never `span_beats`. `analysis/device/decorated_read.Tok` has no
`offset` field because the token grammar has none.

## Resolution path (item 3, detect-over-DB)
The corpus DB carries `tNote.rawOffset` (the un-quantised onset; CLAUDE.md "Musical
Analysis"). When the DETECT pass reads pieces from the DB (item 3, the Scarlatti-scale
enabler), measure `span_beats` from onsets -- `last_onset + last_dur - first_onset` over one
monophonic claimed run, in beats-of-the-bar via `music_math` -- and add it to the verb
recipe there. The remaining uncertainty is then run **segmentation** (which notes the
partition groups), validated against a hand-marked gesture set, not the bar-granularity of
the labels. Until then `span_beats` is intentionally absent, not silently wrong.

## Resolution

Implemented via a DB-offset path that does **not** disturb the offset-free `.txt`:
- `deco_context.py` extracts `decorate()`'s structure-building into a shared `DecoContext` (pure
  refactor); `device_probe.decorate` now serialises it. Verified **48/48 byte-identical**
  re-decorations of the committed wtc_prelude set -- the `.txt` bytes are unchanged.
- `Tok` gained `offset`/`duration` (whole-note units, default 0.0 -- the `.txt` path leaves them 0).
- `db_structured.py` rebuilds the decorated piece from the DB *with* per-note offsets, by reusing
  the exact `voice_tokens` string + `decorated_read.parse_token` and zipping with the offset-bearing
  Rows (identical order -> zero byte-identity risk).
- `verb_measure.span_beats` measures each run's beat-extent from onsets (quarter-note beats);
  `mine_span_beats.py` drives it over a workset -> `runs/<workset>/span_beats.json`.

Result (wtc_prelude, DB): span_beats are musically sound and match the schema's `[1,2]` example --
suspension/neighbour [1,1], arpeggio/scale/trill/osc_axis/turn [1,2], hold [1,3]. The `.txt` item-1
recipe still ships `notes_per_run` (offset-free); `span_beats` is the DB-path complement. NB the
collapsed-chord cadential tail (register-band voicing; see the voice-ontology note / fugue chapter)
adds minor noise that the p25/p75 bands absorb.
