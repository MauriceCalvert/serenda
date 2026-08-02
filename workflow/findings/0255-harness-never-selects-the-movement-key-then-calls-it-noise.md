---
id: 0255
slug: harness-never-selects-the-movement-key-then-calls-it-noise
severity: high
disposition: implemented
scope: src/analysis/io/canonical_reader.py, src/analysis/features/features.py, src/analysis/features/feature_types.py, src/analysis/form/form_digest.py, src/analysis/run.py, src/analysis/workflows/form.js, src/analysis/workflows/opening.js
rules: [L021, L017, A007]
blocked_by: []
---

# The harness never selects the movement key, so 1,178 of 1,230 prepared movements read `?` — and the workflow preamble then instructs the agent that the key is noise, while the anchor built to carry the catalogue key has never once been fed

## Problem

`tMovement.key` + `key_authority` exist and are populated (#0241). The analysis harness does
not read them. Every movement reaches phase 4, phase 5 and the agent payload with `key = '?'`,
and the prompt the agent then reads says, verbatim:

> the inferred key is NOISE -- read the tonic from the bass path

So the harness withholds an authoritative fact and, in the same breath, tells the model to
distrust the empty field where it should have been.

## Repro

```bash
tools\analyse.cmd --work-genre prelude-and-fugue --ordinals 1 --name keyaudit
```

All 8 phases GREEN, 77 of 77 movements selected, none dropped. Then read that run's own output:

```
phase 4 features.json rows: 77      key values: Counter({'?': 77})    mode: Counter({'?': 77})
phase 5 form digests:      77       digests whose header key reads "? ?": 77
phase 8 args.json feats:   77       feats carrying key_auth: 0
```

`src/analysis/runs/keyaudit/form/1110.txt` — movement 1110 is the BWV 855 Prelude:

```
### Piece 1110  (piece_id 1110)
key(inferred, verify) ? ? | metre 4/4 | tempo ? | 41 bars | 1207 notes | 4 voices
  (inferred key is NOISE -- read the tonic from the bass path; ...)
```

What the corpus states about that same movement:

```sql
SELECT ID, catalog_number, movement_title, key, key_authority FROM vMovement WHERE ID = 1110;
-- (1110, '855', '1.Prelude', 'E minor', 'catalogue')
```

Over the whole slice, `key_authority` is `catalogue` for **77 of 77**. Corpus-wide it is
`catalogue` 835 / `midi` 420 / `none` 67.

## Root cause — four sites on one path

**1. The reader never asks for it.** `src/analysis/io/canonical_reader.py:56-60`:

```python
_HEADER_SQL = """
    SELECT sourceFile, catalog, catalog_number, work_title, movement_title, ordinal,
           notes, actuators, time_num, time_den, duration_doubt
    FROM vMovement WHERE ID = :movement
"""
```

`vMovement` carries `key` and `key_authority`; neither is named.

**2. The consumer defaults instead of failing.** `src/analysis/features/features.py:71`:

```python
        key=header.get("inferpitch", "?"), mode=header.get("infermode", "?"),
```

`inferpitch`/`infermode` are LEGACY `vPiece` columns (`corpus_reader.py:20`). On the canonical
path they can *never* be present, so this is not a fallback that fires sometimes — **the
default is the only branch that ever runs.** That is L021: a silent degrading path where a
throw or a real read belongs.

**3. The same lookup, plus the instruction.** `src/analysis/form/form_digest.py:25`, and the
sentence stamped into every digest at `:31-32`.

**4. The socket exists and is dead.** `src/analysis/workflows/form.js:22-26`:

```javascript
const anchorOf = (n) => {
  const f = (A.feats || []).find((x) => x.n === n) || {}
  if (!f.key_auth) return ''
  return `AUTHORITATIVE home key from a scholarly catalogue (trust over the digest's inferred key): ...`
}
```

`src/analysis/run.py:38-43` `_PROJECT` has no `key_auth`, and `feature_types.Feat` has no such
field, so `anchorOf` returns `''` for every movement ever prepared. `git log -S "key_auth" --all`
returns two commits: `72b02898` (#0241, corpus side) and `386a8d47` ("banalyse WTC preludes",
2026-07-11) which added the two `.js` templates and no producer. The anchor was fed once by a
hand-enriched `args.json` and has been dead in every committed run since.

`opening.js` carries the identical pair — a dead `anchorOf` at `:25-29` and, at `:31`, *"Trust
the notes over the inferred header key"* — while its `PROFILE_SCHEMA` **requires** `home_key`
and `mode`. The agent is obliged to produce a key by judgement with the catalogue's answer
withheld.

## Blast radius

Whole corpus, via the same `prepare()` phase 8 calls:

```
prepared 1230 pieces      key values: Counter({'?': 1230})      feats carrying key_auth: 0
```

Joining those 1,230 back: `catalogue` 783, `midi` 395, `none` 52. So **1,178 of 1,230
movements carry a key the corpus states and the reader never selects**; 52 genuinely state
none and would correctly stay withheld.

**Not affected, measured:** phase 6 (DETECT) and phase 7 (gesture) both call
`corpus_key.stated_key` and are correct — that is #0232's fix. No composed note moves; nothing
under `src/composition_model/` reads this path.

## Why this is the un-carried remainder of #0232

[#0232](0232-detect-guesses-the-home-key-instead-of-reading-the-anchored-one.md) established
the precedence (catalogue → Tier-2 `tKeyArea` → None, never a default) and built
`src/analysis/io/corpus_key.py:43` `stated_key(conn, movement)` to serve it.
`grep -rn "stated_key" src/ tools/ tests/` finds exactly two consumers: `device_probe.py:59`
and `gesture_regions.py:127`. **Phases 3, 4, 5 and 8 never call it.** This finding does not
re-argue that ruling; it asks for it to be carried the rest of the way.

## Fix sketch

The read half is small — `stated_key` already implements the ruled precedence and returns
`None` on a legacy schema, and both `features(...)` and `form_digest.digest(...)` already hold
`conn` and the movement id, so no signature changes. Three things are genuinely in the way and
this must not be presented as a one-liner:

1. **The anchor template must be rewritten, not filled.** `meter_class` and `catalogue_note`
   exist nowhere in the tree; `key_sig` is the MIDI byte #0241 measured wrong in 40% of works
   and must **not** be resurrected. Feeding only `key_auth` injects the literal string
   `undefined` into the agent prompt (verified). The template should carry `(key,
   key_authority)` and nothing else; the July-2026 enrichment shape is a dead artefact and
   should be deleted.
2. **The "noise" sentences must go in the same commit.** Handing the agent the catalogue key
   while still telling it the key is noise is the state the anchor has been in, unfired, since
   2026-07-11. Three sites: `form.js:28`, `opening.js:31`, `form_digest.py:31-32`.
3. **`tests/analysis/run_test.py:15-16`** compares the projected feat's field set with `==`
   against a hardcoded 14-name `_FEAT_KEYS`, so the change is not additive-silent.

### OPEN OPERATOR DECISION — which catalogue key

Two readers exist with different semantics and they disagree on **123 movements**:
`vMovement.key` (per-movement, authority-tagged, #0241) versus `corpus_key.stated_key` →
`decorate_key.home_key`, which reads `tWork.work_key` then falls to `tKeyArea`. Of the 123
disagreements, **115 are `key_authority='midi'`** — the untrustworthy byte, e.g. BWV 11
movements 1–7 all labelled `C major` from the byte against the catalogue's `D major` — and only
8 are `catalogue`. A further 107 movements have a key where their work has none.

So `stated_key` is the SAFE route (it never touches the byte) and costs exactly 8 movements
their genuine per-movement catalogue key. `decorate_key.py:13-20` records that repointing
`home_key` onto `tMovement.key` is deliberately deferred until the degree layer goes past
single-movement works. This finding is a second caller wanting that repoint; the operator
should rule once rather than twice.

## Reject fixtures (E007)

Three, each proven in one direction and constrained in the other.

**A — must reject today's code.** Hermetic canonical-schema fixture, one movement with
`key = 'E minor'`, `key_authority = 'catalogue'`. Assert `features(...).key == 'E'`,
`.mode == 'minor'`; the digest header contains `E minor` and the word `catalogue`; the
projected feat carries `key_auth`. Red today — all 1,230 read `?` and 0 carry `key_auth`.

**B — must reject the plausible WRONG fix.** Same fixture plus a movement with
`key_authority = 'none'` (52 exist, so not synthetic). Its key must stay **withheld** — not
`C major`, not a statistical guess — and `key_auth` must be ABSENT from its feat so `anchorOf`
still returns `''`. A fix that defaults absent→`C major`, or populates `key_auth`
unconditionally, passes A and fails B. Plus a `vPiece`-schema fixture that must still read
`inferpitch` and must not throw, so a fix demanding a stated key fails here.

**C — the prompt-text direction**, which a Python fixture cannot reach. `anchorOf` given a feat
with only `key_auth` set must produce a string containing no `undefined`; and a grep-level
check that rejects the unconditional "the inferred key is noise" sentence while an
authoritative key is threaded.

## Adjacent, not part of this finding

**Tempo has the same shape.** 0 of 77 carry one; `features.json` reports `tempo: 0` and the
digest `tempo ?`. `canonical_reader.py:39-43` claims tempo is "ABSENT from the header ... rather
than served empty, so a digest that needs a tempo fails on a missing key instead of quietly
reading 0 as a fact" — but `features.py:73` does `_num(header.get("tempo"))` and `_num(None)`
returns 0, which is exactly the quiet 0 the docstring says is avoided. Meanwhile `opening.js`
`PICK` requires `tempo` as an integer, so the agent must invent one. Tempo is dropped entire
from the corpus by E13, so the fix is to make its absence explicit, not to source it.

## Severity — the honest limit

Set high: an authoritative Tier-1 fact reaches 1,178 of 1,230 movements as `?` while the
harness actively instructs the agent to disbelieve it, and the project filed the same class
HIGH on the adjacent leg one day earlier (#0232). What is **not** measured is how often the
agent's by-ear tonic is actually wrong — that needs the model-interpretation leg run, which is
an agent step, not a command. The nearest proxy is #0232's own number on this exact slice: the
statistical key-finder disagreed with the catalogue on 17 of 77 (22%). To ground the severity
rather than infer it, run `opening.js` over this slice and compare the emitted `home_key`/`mode`
against `vMovement.key`. Until then a reader could fairly argue medium.

## Resolution

Implemented @b9658f70. `corpus_key.stated_key` now serves phases 4, 5 and 8, and returns a
`StatedKey` carrying the AUTHORITY with the key -- both tiers answer the same question and are
not the same kind of answer, so a consumer that prints one must be able to say which it got.

**Which reader: `corpus_key.stated_key`** (the operator default). It never touches the MIDI
byte, and costs 8 movements their per-movement catalogue key against 115 saved from a wrong
one.

Measured on `--work-genre prelude-and-fugue --ordinals 1` after the rebuild: **76 of 76 feature
rows carry a key and an authority** (75 `catalogue`, 1 `tier2-keyarea`) where HEAD carried
none. BWV 855's prelude, the finding's own example, reads `E minor` in `features.json`, in its
form digest and in `args.json`.

All three of the finding's obstacles are addressed. The anchor template is REWRITTEN, not
filled: it named `key_sig`/`meter_class`/`catalogue_note`, three fields that exist nowhere in
the tree, and fed only `key_auth` it injected the literal string `undefined` into the prompt --
it now carries `(key, mode, authority)` and nothing else. `mode` travels with the key because
#0232 measured the disagreements as "almost all of them the MODE". The three "noise" sentences
are deleted in the same commit. `run_test._FEAT_KEYS` is updated, so the projection change is
not additive-silent.

Reject fixtures, all three directions: **A** the key is read (`check_the_key_is_read_from_the_corpus_not_withheld`);
**B** the LEGACY path still reads `inferpitch` and does NOT throw, and now says what that value
is worth (`check_digest_over_telemann` asserts the `LEGACY corpus`/`InferPitch` sentence) --
a fix demanding a stated key would break every legacy composer DB; **C** the prompt-text
direction, as a grep-level guard that the "inferred key is NOISE" sentence is gone.

**The adjacent tempo note is also addressed.** `Feat.tempo` is no longer projected into
`args.json` -- the canonical corpus drops tempo entire (E13) so it is 0 for every movement, and
0 is not "no tempo" but a number an agent would compare against. The digest says so once; the
PICK phase still asks for a tempo and now says plainly that it is an authoring proposal.
