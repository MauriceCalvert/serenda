---
id: 109
slug: yaml-editor-commit-correctness
severity: high
scope: tools/lab/yaml_editor.py (commit / reconcile / proof gate / scope), tools/lab/serve.py (/api/yaml/* routes)
rules: [D010]
blocked_by: []
disposition: open
---

# YAML editor commit path: silent source corruption + spurious aborts on dialect-divergent scalars, case-insensitive scope bypass, and .inf/.nan load failure

The structure-inferred YAML editor (tools/lab, shipped @e4adb16) is byte-clean
on the whole current corpus (verified: no-op diff over all 233 valid files is
byte-identical, no ruamel/PyYAML divergence today). But an adversarial review
found defects that bite on YAML scalars the **current corpus does not contain**
yet are valid in any config the editor is designed to open, and a Windows scope
bypass. The root of most of them is a single dialect split: **`build_model`
resolves scalars with ruamel round-trip (YAML 1.2) while the proof gate and the
real consumer (`lab_core.load_yaml` = `yaml.safe_load`) use PyYAML (YAML 1.1).**

Grouped below by class; each is reproducible and was confirmed by an independent
verifier executing the real code.

## A. SILENT SOURCE CORRUPTION (critical) — the one class the proof gate exists to prevent

**A1 — representation re-synthesis on structural reconcile.** `_coerce_scalar`
rebuilds a plain `int`/`float` for *every surviving scalar* (not just changed
ones), discarding ruamel's HexCapsInt / OctalInt / BinaryInt / underscored
ScalarInt subtype. The model already collapsed the subtype to a plain int at
`to_widget_model` time, so the proof gate agrees on the wrong bytes and does
**not** abort.

```
data/x.yaml:
  mask: 0xFF
  items:
    - a
    - b
```
Append list item `c` (a structural edit elsewhere) and commit → on disk
`mask: 255`, `items: [a, b, c]`. The untouched `mask: 0xFF` was silently
rewritten to `255`. Same for `0o17`→`15`, `0b101`→`5`, `1_000_000`→`1000000`.
Verified end-to-end through `commit_to_source` (written=True, `0xFF` gone).

**A2 — resolver mismatch rewrites an untouched octal/hex/underscore key.**
`mask: 0o17` reads as `int 15` in ruamel (model) but as the **string** `'0o17'`
in PyYAML (gate + consumer). Editing an *unrelated* key: the surgical candidate
keeps `0o17` verbatim but its proof fails (gate sees str `'0o17'` ≠ model int
15), so it falls back to the ruamel reconcile path, which emits `15`; the gate
now agrees (both 15) and the corrupted bytes are written. The PyYAML pipeline
then reads `15` where it previously read the string `'0o17'`.

## B. SPURIOUS ABORT / un-committable files (high) — safe (file untouched) but the tool refuses a legitimate edit

Same dialect split, opposite direction: a value PyYAML reads as bool/int/float
but ruamel reads as a string (or vice-versa) makes the proof gate reject a
**clean** edit, aborting with a misleading "reconcile produced YAML that does
not re-parse … (this is a reconcile defect, not your edit)" 500.

- **B1 boolean words** — `country: no` (also `yes`/`on`/`off`/`YES`/`NO`/`ON`/`OFF`):
  ruamel→str `'no'`, PyYAML→`False`. Editing any other field aborts. A `yes:`
  **map key** aborts likewise.
- **B2 sexagesimal** — `ratio: 3:2` / `len: 12:30`: ruamel→str, PyYAML→int
  (182 / 750). Editing any other field aborts.
- **B3 exponent floats** — editing a float widget to a value `repr()` renders in
  exponent form (`0.00001`→`1e-05`, `1e20`→`1e+20`): `_fmt_float` emits a
  dotless mantissa, which PyYAML 1.1 reads as a **string**, so the gate rejects
  it on both the surgical and the ruamel path. A legitimate float edit can never
  be saved.

## C. Case-insensitive scope bypass (high) — writable ≠ editable on Windows

`is_editable_rel` lower-cases only for the `.yaml` suffix test; the
`EXCLUDE_SEGMENTS` / `EXCLUDE_PREFIXES` checks are case-sensitive. On the
case-insensitive NTFS host:

```
is_editable_rel('output/secret.yaml')  -> False
is_editable_rel('Output/secret.yaml')  -> True   # bypass
is_editable_rel('.GIT/evil.yaml')      -> True   # resolves into the real .git
```
`resolve_editable('Output/secret.yaml')` resolves to the real `…/output/…`
(NTFS case-folds), the `is_relative_to(ROOT)`/`is_file()` backstops pass, and a
full `commit_to_source` was verified to **write** into the excluded `output/`
tree while `list_editable_files` does not list it — breaking the module's stated
invariant "a file the tree refuses to list can never be written." Reachable over
HTTP (`/api/yaml/file`, `/api/yaml/commit` pass client `path` straight through).
Only `.yaml` files can be written, into generated/VCS-metadata trees
(`output/`, `src/output/`, `gestures/out/`, `fluidsynth/`, `__pycache__`,
`node_modules`, `.git`) — not tracked-source corruption, but a real
hidden-write-surface bypass.

## D. .inf / .nan break file load (low)

A file with `a: .inf` / `b: .nan` builds a model holding `float('inf')`/`nan`;
`serve._send_json`'s `json.dumps` (default `allow_nan=True`) emits bare
`Infinity`/`NaN`, which the browser's `Response.json()` rejects, so the file
silently fails to open (caught into the red error banner). Read path only — no
source mangling.

## Recommended fixes (the canonical set)

1. **Align the editor to the consumer's dialect (PyYAML).** Pinning ruamel to
   `version=(1,1)` is **not** acceptable — it emits a `%YAML 1.1` directive and
   reformats output, and over-aligns (`y`/`n` become bool in ruamel-1.1 but stay
   strings in PyYAML). Instead derive the model's scalar **values** from
   `yaml.safe_load(text)` (the actual consumer) while keeping the ruamel
   round-trip tree for structure/positions/flow/block/quote/comment. Then model,
   gate, and consumer share one interpretation → A2/B1/B2 resolved.
2. **Preserve representation of unchanged survivors in `_coerce_scalar`** (A1):
   when a scalar's value is unchanged, return the original ruamel `old` node
   rather than a freshly synthesized plain int/float — mirroring how
   `_restyle_string` keeps the original quote style (verified: an untouched
   `0xFF` node re-dumps as `0xFF`). This makes a structural edit unable to
   rewrite any untouched scalar.
3. **`_fmt_float`** (B3): inject a dot into an exponent mantissa
   (`1e-05`→`1.0e-05`, `1e+20`→`1.0e+20`) and map `inf`/`-inf`/`nan` to
   `.inf`/`-.inf`/`.nan` so PyYAML parses the emitted float.
4. **Casefold the scope predicate** (C): compare `rel.casefold()` against
   casefolded `EXCLUDE_PREFIXES`/`EXCLUDE_SEGMENTS` in both `is_editable_rel` and
   `_excluded_dir`; most robustly, in `resolve_editable` re-derive the
   ROOT-relative posix path from the **resolved** on-disk Path and re-run
   `is_editable_rel` on that canonical-case path, so listing and writing judge
   the same casing.
5. **Guard non-finite floats** (D): `assert math.isfinite(node)` in
   `to_widget_model`'s float branch with an actionable message; optionally
   `json.dumps(..., allow_nan=False)` in `serve._send_json`.

Each fix ships with a **falsifiable fixture** it must reject (the suite today
uses only plain decimals/strings, so the whole class is uncovered): `0xFF`/`0o17`
structural-survivor byte-preservation, `0o17`/`no`/`3:2` unrelated-edit commits
clean, `1e-5` float-edit commits, `Output/x.yaml`/`.GIT/x.yaml` rejected, a
`.inf` file rejected with a clear message.

## Provenance

Found by the `yaml-editor-review` adversarial workflow (5 dimension reviewers →
per-finding skeptic verify), run against the implementation worktree before it
was pruned; 8 of 11 raw findings confirmed by an independent verifier executing
the real `commit_to_source` path. Refuted (not defects): a map-key-delete
comment "re-homing" (the comment provably lives on the preceding surviving key,
unchanged); `Y`/`N`/ISO-date/`0x1A`-as-edit-target (PyYAML keeps them strings or
ruamel quotes them, so they commit or abort safely, never corrupt).
