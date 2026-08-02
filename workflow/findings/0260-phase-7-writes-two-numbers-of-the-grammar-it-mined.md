---
id: 0260
slug: phase-7-writes-two-numbers-of-the-grammar-it-mined
severity: medium
disposition: implemented
scope: tools/analysis/analysis_engine.py, src/analysis/gesture/gesture_mine.py, tools/analysis/gesture_mine_cli.py
rules: [A007, L017, D003]
blocked_by: []
---

# Phase 7 writes 2 of the mined grammar's 236 numbers under the grammar's own filename, and 25 of 68 addressable slices write an undisclosed empty that reads as measured

## Problem

The gesture leg is the **vocabulary** tier — the one tier `banalyser`'s honesty gradient calls
genuinely extractable. It mines a six-key grammar and then serialises one of the six, discarding
98.9% of it, into a file named after the whole thing.

## Repro

```bash
tools\analyse.cmd --work-genre prelude-and-fugue --ordinals 1 --name gest
```

```
phase 7 gesture  {'vectors': 13, 'dimensions': 29, 'scaled': 13, 'grammar_pieces': 13,
                  'grammar_summary': '...\runs\gest\gesture_grammar.yaml', 'mined_from': 77}
```

`src/analysis/runs/gest/gesture_grammar.yaml`, entire, 74 bytes:

```json
{
 "degree": 0.6153846153846154,
 "bass_sustain": 0.2692307692307692
}
```

**Every** `gesture_grammar.yaml` in the checkout — 8 of 8, across five different slices — holds
the same 2-key fragment.

The undisclosed-empty case. Iterating all 68 addressable single-genre slices (26 `--genre` +
42 `--work-genre`), **25 of 68 (36.8%)** write a byte-identical 40-character file:

```json
{"degree": 0.0, "bass_sustain": 0.0}
```

and every one of the 25 has `pieces == 0` — nothing was mined. Affected: `--genre` anglaise,
burlesca, capriccio, chorale, echo, fugue, overture, rondeau, sinfonia, toccata; `--work-genre`
courante, double, fantasia-and-fughetta, fantasia-and-fugue, magnificat, motet, oratorio,
passacaglia, passion, prelude-and-fughetta, prelude-and-partita, sarabande, sinfonia, … A reader
opening that file cannot distinguish "mined 13 pieces, imitation degree 0.0" from "mined
nothing".

## Root cause

`tools/analysis/analysis_engine.py:264-266` — mine the full grammar, name the file after it,
serialise one of its six keys with `json.dumps` instead of the module's own writer:

```python
264:    grammar = mine_composer(ctx.db_path, ctx.slice.name, movements=ctx.movements)
265:    path = os.path.join(ctx.out_dir, "gesture_grammar.yaml")
266:    _write(path, json.dumps(grammar["imitation"], indent=1))
```

`src/analysis/gesture/gesture_mine.py:88-96` — the six keys computed. Five are dropped,
including `composer` (the slice label) and `pieces` (the count that would disclose an empty
mine):

```python
88:    return {
89:        "composer": composer, "pieces": pieces,
90:        "marginals": {"melody": ..., "bass": ...},
92:        "succession": {"melody": ..., "bass": ...},
94:        "conversation": _bigrams(conversation),
95:        "imitation": {"degree": ..., "bass_sustain": ...}}
```

`gesture_mine.py:99-104` — the writer the engine bypasses, whose docstring claims the role the
engine took:

```python
99: def save_grammar(doc: dict, path: str) -> None:
100:     """Serialise a mined grammar mapping to YAML (block style, stable key order) -- the
101:     WRITE side; ..."""
```

Two writers for one artefact (A007/L017), and the one that is used is not the one that
documents itself as the writer.

### Content measured

| mine | leaf scalars kept | bytes kept | what `save_grammar` would have written |
|---|---|---|---|
| prelude slice | 2 of 179 (1.1%) | 72 of 4,336 | 4,112 bytes of YAML |
| whole corpus (252 pieces) | 2 of 236 (0.85%) | 71 of 5,675 | 5,459 bytes of YAML |

What is discarded is `marginals` + `succession` + `conversation`: the per-voice figure
vocabulary, the succession bigrams, and P(bass_rhythm | melody_rhythm) — **the whole vocabulary
tier the gesture leg exists to extract.**

### The standalone route cannot take a slice

`tools/analysis/gesture_mine_cli.py:15` is the only caller of `save_grammar`, and it passes no
`movements`. [#0228](0228-gesture-phase-ignores-the-slice-and-mines-the-whole-corpus.md) threaded
`movements` into `mine_composer` and the CLI was left behind — so today the route that writes the
FULL grammar can only mine the whole corpus, and the route that can take a slice writes 1% of it.
There is no way to obtain a slice's gesture vocabulary.

## What the engine does NOT get wrong — state this so the finding is not overstated

The engine's report key is `"grammar_summary"` (`analysis_engine.py:270`), and it also reports
`grammar_pieces` and `mined_from`. **On stdout the engine calls it a summary and discloses the
count.** The written file IS valid YAML — JSON flow mappings are a YAML subset and `yaml.safe_load`
parses it cleanly — so the extension is a format/honesty breach, not a parse failure.

The defect is what survives on disk. The run dir holds **no run record at all**, so
`grammar_pieces: 0` and the corpus stamp exist only in terminal scrollback (D003: the trace must
debug without the source). That is what turns a documented summary into an undisclosed empty,
and `.claude/skills/banalyser/SKILL.md:97` repeats the filename unqualified.

## Fix sketch

Small, three parts:

1. Write the whole mapping through `save_grammar`, which already exists and already serialises
   block-style YAML with stable key order.
2. Give `gesture_mine_cli.py` the slice flags every other analysis CLI takes
   (`add_slice_args`), so the standalone route can mine a family.
3. Persist the phase reports as a `run.json` beside the artefacts, so a run dir is
   self-describing. This is the general fix — it also covers `genre_bound`, `unbarred` and the
   corpus stamp, all of which are currently reported and then lost.

An empty mine must stay a legal, REPORTED state (phase 7's docstring already says so, and #0228
deliberately relaxed the assert for a narrow slice) — the fix is that the *file* says so, not
that the run fails.

## Reject fixtures (E007)

**Must reject today's code:** mine a fixture slice, then assert the written file round-trips to
a mapping containing all six keys — `composer`, `pieces`, `marginals`, `succession`,
`conversation`, `imitation`. HEAD yields two.

**Must reject the undisclosed empty:** a slice with no eligible two-actuator movement must write
a file whose `pieces` is `0` and whose loaded mapping is distinguishable from a mine that found
material. Assert `loaded["pieces"] == 0`. HEAD writes a file in which the field does not exist.

**Must NOT reject:** a legitimate zero-valued measurement — a slice that mined real pieces whose
imitation degree genuinely computes to 0.0 must still be written and must not be confused with
the empty case. Without this the checker degenerates into "0.0 is an error".

**Must reject a slice-blind CLI:** `gesture_mine_cli` given a two-movement slice over a
many-movement corpus must mine exactly two — the same fixture shape #0228 used, applied to the
caller it missed.

## Resolution

All three parts implemented @dcae9232.

**1. The whole mapping goes through `save_grammar`**, the module's own writer. Measured on the
prelude slice: **3,909 bytes and all six keys** (`composer`, `pieces`, `marginals`,
`succession`, `conversation`, `imitation`) where HEAD wrote 74 bytes and two.

**2. `gesture_mine_cli` takes the slice flags** `add_slice_args` gives every other analysis
CLI, plus a `--name` that LABELS the emitted grammar without filtering it -- which is the
distinction #0228 was about. An unnamed slice still passes `movements=None`, not `()`: the two
are different answers, and `mine_composer` asserts on an empty WHOLE-corpus mine while
permitting an empty slice.

**3. `run.json`** in every run directory: the slice as it was NAMED (never as ids, which a
rebuild reassigns), every phase report, and with them the corpus stamp, `genre_bound`,
`unbarred`, `single_stream` and `grammar_pieces`. Those existed only in terminal scrollback,
which is what turned an honestly-reported empty mine into an undisclosed empty file (D003).

Reject fixtures in `tests/analysis/gesture_grammar_write_test.py`, all four the finding names,
including the two that stop the checker degenerating: a legitimate zero-valued measurement must
still be written and stay distinguishable from an empty mine, and an unnamed slice must still
mean the whole corpus.

**The report key is renamed `grammar_summary` → `grammar`**, since it is no longer a summary.

**Not done:** the §6 distinctiveness label (TF-IDF `genre-general` vs
`distinctive-to-one-witness`) is still unbuilt. It is the plan's stage-3 item 3 and is not in
this branch; without it a mined grammar can still quote a single piece. Filed as **#0268**.
