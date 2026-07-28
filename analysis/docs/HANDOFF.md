# Handoff prompt — Bach grammar analyser + executor (paste into a new chat)

Continue the Bach composer pivot. The old BaroqueGrammarModel (grammar hardcoded in Python
figure bodies) was judged inert / "frightfully boring" and is SHELVED. The live direction:
**mine a genre's grammar from the corpus into a `grammar.yaml`, and run it through ONE
general-purpose executor** (A002 one-engine + A003 rules-are-data). Analyser and executor are
duals over one YAML schema; the **round-trip** (executor→notes→analyser→grammar′, grammar≈grammar′)
is the objective acceptance gate — it sidesteps the ear-oracle problem.

READ FIRST: CLAUDE.md + its mandated files (laws.md, workflow/chaz.md, workflow/bob.md,
samples/README.md); then `docs/Tier3_Design/grammar_yaml_schema.md` (the analyser⇄executor
contract), `docs/Tier3_Design/device_analyser.md` (the 3-category method + naming scheme), and
`analysis/docs/README.md` (the data + architecture index).

WORK ONLY in the external worktree `D:/projects/Barok/barok/source/serenda-wt/grammar-engine`
(branch `s/grammar-engine`). Never touch the main checkout. No commit / merge / prune without
operator approval.

GIT: committed `s/grammar-engine @5faad76` (device analyser + grammar architecture + round-trip
proof). `master` stays `828de47` (not merged). The commit also carries the SHELVED grammar-engine
texture rework (spun_dialogue/rosalia/figure-bodies/tools/texture_gate.py) as a checkpoint — do NOT
build on it.

DONE (committed):
- Analyser, 3 moves: `analysis/device_probe.py` (Part 1 DECORATE — N-voice, metre-safe, auto
  key+mode; run `python -m analysis.device.device_probe <id> auto`), a discovery WORKFLOW (Part 2 —
  concrete figures/devices/rules), `analysis/device_relations.py` (Part 3 RELATIONS → grammar.json).
- Data/results: `analysis/` — 54 mode-balanced keyboard preludes → `catalogue.md`
  /`catalogue.json`, `grammar.json` (relations), decorated samples, reference analyses, README.
- Schema: `docs/Tier3_Design/grammar_yaml_schema.md` — the generative grammar.yaml (figure
  realization recipes, device harmony ops, scoped rules global/{phase}/{device}, the device
  Markov schedule). Weights are integers **0..100**.
- PROOF: `analysis/proof/` — round-trip proven end-to-end (`grammar_min.yaml` →
  `grammar_executor.py` → `out.note` → `roundtrip.py` recovers every element).
  `python analysis/proof/roundtrip.py` prints a PASS ledger.

THE MODEL: three categories — FIGURE (short gesture, intra-bar), DEVICE (sequencer, multi-bar),
RULE (generative constraint, scoped). The executor is a VM with a fixed instruction set (figure
primitives, device harmony ops, rule checkers); the YAML binds discovered vocabulary with mined
weights. Key results: vocabulary is small + mostly mode-independent (mode is a weighting); the
grammar relations are a phase arc (state→develop→close), a hierarchy (rules govern ▸ devices
contain figures 71% ▸ figures), a device Markov schedule (D.close→END 96%), and a fixed figure-order
inside each device.

ROADMAP (in order):
1. **Mine the figure realization recipes** — each figure's real pitch/rhythm params from its decorated
   instances (the grammar.yaml `figures:` recipes; currently hand-authored in the proof). Grounded,
   not hand-values.
2. **Grow the executor** — add the `oscillate`/`suspend` primitives + real harmonic ops, and
   critically the TWO-LIVE-VOICE COUNTERPOINT CORE (rules as real constraints — metric_consonance,
   role_braid, no_parallels — not the crude 16-vs-1 soloist+drone the proof uses).
3. **Single-pass analyser + banalyser integration** — restructure into ONE deterministic pass
   (read→decorate→DETECT the catalogued V/D/R→relations→grammar.yaml), folded into banalyser beside
   `form_digest`/`opening`; `corpus_ids` → a workset yaml; consume `form_digest` for structural
   devices. (Discovery of NEW vocab stays a separate model-in-the-loop workflow ABOVE the pass.)
4. **Re-run discovery with a rule-SCOPE question** — current catalogue rules are provisionally all
   `global`; some are phase/device-local (Picardy at close, suspension-chain in D.close).
5. **Widen genres** — run on Scarlatti sonatas, Corelli allegros, etc. (one grammar.yaml per genre,
   same executor).

OPERATOR STYLE (critical):
- The EAR is the oracle; metrics (bach_ruler, texture_gate) are regression nets, not quality bars —
  don't optimise proxies (that's what made the shelved engine boring).
- NEVER fabricate numbers/benchmarks — repeatedly caught (e.g. don't force a probability row to sum
  to 100 by inventing a value; use the real mined data + the real remainder).
- Verdict first, no filler; diagnose the music before reaching for code; propose before building on
  big moves; he steers hard and expects to.
- Analysis reads `gestures/corpus/<composer>.db` (main-checkout-only, gitignored);
  `.note`/`samples/` are gesture-only. **bach.db is retired read-only and its mined
  artefacts are FROZEN (canonical_corpus_spec.md §12)** — do not re-mine from it; Bach
  analysis resumes on canonical.db when it lands.

FIRST ACTION: read the mandated files + the three docs above, then PROPOSE (don't build yet) how to
mine the figure realization recipes (roadmap item 1) from the decorated instances.
