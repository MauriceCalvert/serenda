---
id: 473
slug: canonical-build-cannot-see-a-change-to-its-inputs
severity: medium
disposition: implemented
scope: src/corpus/tools/canonical/canonical_inputs.py, src/corpus/tools/canonical/canonical_currency.py, src/corpus/tools/canonical/canonical_certify.py, tools/corpus/canonical_build.py
rules: [L021]
blocked_by: []
---

# The smart corpus build reads CURRENT after its sources, catalogue or rule files change

## Problem

`build_canonical.cmd` decides what to rebuild from `canonical_currency.build_plan`. That function
compares each pass's latest `tDerivation` stamp with the pass's CODE version and nothing else
(`canonical_currency.py`, `build_plan`). None of the build's inputs is stamped:

- the source roster: a `.mid` added to, removed from or renamed in `E:\Music\midi\Bach`;
- a source file's content changed in place;
- `docs/Tier6_Reference/bach_catalogue.yaml` (movement titles, genres, keys, ordinals);
- the rule YAMLs the load and select passes read (`movement_rules.yaml`, `selection_rules.yaml`,
  `operator_pins.yaml`, `source_identity.yaml`, `gm_instruments.yaml`, `source_exclusions.yaml`).

With any of these changed and the code unchanged, the driver logs "CURRENT -- nothing to run", and
certify then fails: a roster change fails invariant 1, and a catalogue edit shows up only as the
invariants its new values happen to break. The failure is loud, so the corpus is never silently wrong.
But the documented operator procedure was wrong. The runbook, `build_canonical.cmd` and
`canonical_build.py` all said an in-place source edit was the ONLY change the stamps miss, so a plain
re-run after adding files looked like the right move. Those three texts were corrected on
`s/solo-cello` (2026-09-17) to name every input and to say: delete the DB, then rebuild.

## Repro

Measured 2026-09-17 against the live `corpus\canonical.db` (built 2026-08-03). Its stamps match the
code (load, quantise, select and decorate 2.0.0; interpret 3.0.0), so `build_plan` returns CURRENT.
The source folder now holds 17 `.mid` files the DB neither loaded nor refused: `bwv1007.mid` to
`bwv1012.mid` and 11 solo-violin sources. Eight paths the DB loaded are no longer on disk (the
arrangements moved to `E:\Music\midi\Bach_removed_arrangements`).

```
tools\corpus\build_canonical.cmd E:\Music\midi\Bach
```

This prints `corpus state: CURRENT`, then certify fails invariant 1.

## Fix sketch

Stamp the inputs next to the code versions. At load time, record a fingerprint of the roster
(basename, size and content hash per file, after exclusions) and a content hash of the catalogue and
of each rule YAML, in `tDerivation` or a sibling table. Have `build_plan` compare the fingerprint read
from disk with the stamped one. A different roster, source content or load-side rule means REBUILD;
a changed `selection_rules.yaml` or `operator_pins.yaml` could mean re-select only, if the chain is
ever split that way. Certify gains the matching invariant: the stamped fingerprint equals the one on
disk. Measure the hashing cost of about 1,900 sources first; the smart build is meant to be cheap to
run at any time.

## Evidence the class is real, and recurs

**1. A live near-miss on this very gate (2026-09-21).** A corpus rebuild was launched with a
forward-slashed `--sources`, so every one of the 1,823 `tFile.path` values was stored as
`E:/Music/midi/Bach` plus a backslash plus the file name instead of the canonical all-backslash
form. **`canonical_certify` passed it GREEN.** Invariant 1 compares `os.path.basename`, which
splits on both separators, so the roster looked complete; invariant 3 calls `os.path.isfile`,
which accepts the mixed form on Windows; and nothing re-hashed a single source. The fault would
have surfaced only when somebody next ran `build_canonical.cmd` with its default argument and
saw all 1,823 inputs apparently change. It was caught by hand, not by a gate. That is exactly
this finding's blind spot, one layer over: the corpus could not tell what it had read.

**2. The same shape, independently, in the lawcheck/hook chain (2026-09-21).** `git rebase`
does not run the `pre-commit` hook, and `git update-ref` — how a branch is fast-forwarded into
`master` here — runs no hooks at all. So a commit that is rebased before integration is never
hook-checked, and one carrying a live M008 breach reached `master` by that route on the same
day. A gate whose stamps cannot see a change to its own inputs reports CURRENT when it is
stale, whether the inputs are MIDI files or commits. Recorded here as corroboration only; no
finding is filed for it.

Two independent instances in one day is the argument for paying the fingerprint's cost. The
cost turned out to be 121 ms.

## Resolution

Implemented on `s/f0473-corpus2`. The stamps now have a second half: **`canonical_inputs.py`**
records what the build READ, beside `tDerivation`'s record of what CODE read it. One module,
three readers — the build stamps, `canonical_currency.build_plan` plans on it, `canonical_certify`
gates it as **invariant 17**.

**Measured first, as the sketch required.** Hashing the whole Bach roster — 1,935 `.mid`, 33.4 MB
— costs **121 ms** with sha256 (blake2b was slower at 141 ms; a bare `stat` of the same files is
42 ms). The smart build stays cheap to run at any time, so the fingerprint hashes everything and
takes no size/mtime shortcut.

**The roster is NOT stamped into a table**, and that departs from the fix sketch deliberately:
`tFile.sha256` and `tFileReject.sha256` already record it file by file, so a fingerprint table
would be a second source of truth (#0261). `canonical_inputs.roster_in_db` reads those columns
back and compares them, by full PATH and by content, against the roster on disk after
exclusions. Verified against the live rebuilt corpus, read-only: 1,927 offered sources against
1,823 `tFile` + 104 `tFileReject`, zero differences, zero sha256 mismatches.

**`tBuildInput` holds what leaves no other trace** — one row per catalogue or rule YAML, keyed by
basename, under a derivation stamp of its own (`inputs`/`1.0.0`). `RULE_FILES` names all seven:
`movement_rules`, `selection_rules`, `operator_pins`, `source_identity`, `gm_instruments`,
`source_exclusions`, `genre_vocabulary`, plus `bach_catalogue.yaml`. A stamped name with no file,
or a file with no stamp, is a violation rather than a silence, so adding a rule YAML without
listing it fails the gate.

**The near-miss is fixed at source too.** `canonical_inputs.source_path` is now the one spelling
of a source path — `os.path.abspath(os.path.join(...))` — and `source_roster` uses it, so
`tFile.path` no longer depends on how the operator spelled `--sources`.

**Absent evidence is REBUILD, not a pass.** A corpus that predates the input stamp cannot say
what it read, so `build_plan` answers REBUILD and says why, and certify raises invariant 17 —
the treatment invariant 16 gives a missing `tGenre`. **Consequence to sequence: the first
`build_canonical.cmd` run after this lands plans REBUILD once**, because the corpus rebuilt on
2026-09-21 carries no `tBuildInput`. That is by design; there is no honest way to stamp a corpus
after the fact with inputs nobody can prove it read.

**Must-reject fixtures** (`canonical_currency_test.py`, `canonical_certify_test.py`), one per
way an input can move, every one of which used to read CURRENT and certify green: a source
added, a source removed, a source edited in place, a rule file's digest changed, a rule file
never stamped, an input fingerprint absent altogether, and a `tFile.path` stored in a
non-canonical spelling — the last two asserting that invariant 1 stays silent on it, so the new
gate cannot be mistaken for the old one.

Docs updated in the same commit: `canonical_corpus_spec.md` §10 (invariant 17, and invariant 1's
and 3's stale "nothing re-hashes it" notes), `canonical_entity_model.md` (the `tBuildInput` row
and the finding-0222 paragraph that said `sha256` is never re-verified), `build_canonical.cmd`,
`workflow/runbook.md`, `canonical_build.py`, `canonical_currency.py` and the package `_readme.md`.

Not done, and not needed for this finding: splitting the chain so a `selection_rules.yaml` edit
re-selects without a full rebuild. Tier 1 is built entire or not at all, so every input change is
a REBUILD today; the finding's own sketch calls that split conditional on the chain ever being
split that way.
