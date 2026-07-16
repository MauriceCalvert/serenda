## 2026-07-16 (13:24) — Item 3: beat-span from DB (#0166) + 2-voice pipeline run to completion

Closed finding #0166 (beat-valued span_beats) and ran the 2-voice analysis pipeline end-to-end.
Branch s/industrialise-analysis, uncommitted. Follows the detectors @e549950.

## #0166 -- span_beats from the DB (no .txt disturbance)
The offset-free .txt could only give notes_per_run. Closed via a DB-offset path that keeps the
.txt byte-identical:
- deco_context.py EXTRACTS decorate()'s structure-building into a shared DecoContext (pure
  refactor); device_probe.decorate serialises it. VERIFIED 48/48 byte-identical re-decorations.
- Tok += offset/duration (whole-note; .txt leaves them 0). db_structured.py rebuilds the piece
  from the DB WITH offsets by reusing the exact voice_tokens + decorated_read.parse_token and
  zipping with the offset-bearing Rows (identical order -> zero byte-risk).
- verb_measure.span_beats measures each run's beat-extent from onsets; mine_span_beats.py drives
  it. Result: suspension/neighbour [1,1], arpeggio/scale/trill/osc_axis/turn [1,2], hold [1,3] --
  matches the schema's [1,2] example.

## Run to completion -- the 2-voice DETECT->relations->grammar round-trip
analyse.py DETECTed all 48 wtc_prelude pieces (single pass DB->decorate->detect->discovery schema);
device_relations over the DETECTed JSON gives a grammar that AGREES with the model-derived one:
START both trade-dominant (0.52 vs 0.71), D.close->END 1.0 vs 0.96, D.trade->D.sequence.down 0.33
in BOTH exactly, containment 90% vs 99%. The deterministic pipeline is a valid drop-in for the
model-discovery fan-out; the deltas are the exhaustive-vs-sparse signature, not errors.

## Bob (musical plausibility)
span_beats are musically right (a suspension resolves within a beat; a scale/arpeggio spans 1-2; a
held frame 1-3). The DETECT grammar reads like the corpus: pieces open on the running texture
(D.trade), develop through descending-fifths (D.trade->D.sequence.down), close hard (D.close->END).
Operator ear-note: BWV851 is really a 2-voice invention thickening to chords, NOT 4 voices -- the
register-band voicing collapses its cadential chord into a fake tenor melody; deferred to fugues.

## Chaz (architecture)
The decorate refactor is a pure extraction, byte-identical 48/48 -- the alignment-critical .txt is
untouched. db_structured reuses the committed string builder + parser verbatim, so the DB path
cannot drift from the .txt. span from offsets is the ONE thing the .txt could not give. The
single-pass analyser emits the discovery schema, so relations/extract_type_grammars consume DETECT
output unchanged (A002/A003). Voice-ontology limit (n_voices = register bands; classify melodises
collapsed chords) recorded for the fugue chapter, not papered over. lawcheck clean; 67 analysis
tests pass (no regression).
