---
id: 7
slug: brief-exordium-key-typo
severity: medium
disposition: implemented
scope: brief
rules: [L021]
blocked_by: []
---

# brief_resolver reads "../exordium" — exordium overrides silently ignored

## Repro

`src/brief/brief_resolver.py:234`:

```python
exordium_name: str = str(merged.get("../exordium", "standard_exposition"))
```

The key `"../exordium"` can never exist in the merged genre+brief dict
(the genre YAML field and the brief field are both named `exordium`),
so the default `"standard_exposition"` is always taken.

```python
resolved = resolve(genres_dir, affects_dir,
                   {"genre": "invention", "exordium": "stretto_exposition"})
assert resolved.exordium == "stretto_exposition"  # FAILS: "standard_exposition"
```

Today the bug is masked because every genre YAML sets
`exordium: standard_exposition`, which equals the fallback. Any brief
or genre selecting `inverted_answer` or `stretto_exposition` is
silently overridden — the opposite of L021 (impossible/ignored config
must warn loudly).

## Fix

Read `merged["exordium"]` (assert present after overlay, like the
other genre-level fields) and add a resolver test that an exordium
override survives into `ResolvedBrief.exordium`.

## Resolution

Fixed 2026-06-10: `brief_resolver.py` now reads `merged.get("exordium",
"standard_exposition")`. Regression tests
`check_resolve_exordium_override_survives` and
`check_resolve_exordium_genre_default` added in
tests/brief_resolver_test.py; both pass, full suite green.
