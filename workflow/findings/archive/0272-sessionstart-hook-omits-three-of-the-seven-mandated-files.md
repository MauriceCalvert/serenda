---
id: 0272
slug: sessionstart-hook-omits-three-of-the-seven-mandated-files
severity: medium
disposition: implemented
scope: .claude/settings.json, CLAUDE.md, workflow/git_sop.md
rules: [E002, L017]
blocked_by: []
---

# The SessionStart hook cats four of the seven files CLAUDE.md mandates, and the four it does cat are truncated before reaching context — startup asserts a foreground it never delivers

## Problem

`CLAUDE.md:3` opened with **"You MUST read these files now and keep them in the foreground"**
and named seven files. The committed SessionStart hook that existed to guarantee exactly that
(`.claude/settings.json:10`) cat **four**:

```
docs/Tier1_Normative/laws.md docs/Tier1_Normative/vocabulary.md workflow/chaz.md workflow/bob.md
```

Missing: `workflow/way_of_working.md`, `docs/Tier1_Normative/ontology.md`,
`docs/Tier1_Normative/axes.md`.

The three absentees were not incidental. CLAUDE.md ranked `way_of_working.md` **first** —
*"Read this FIRST; it governs everything below"* — and said of the Tier-1 spine *"read all four
now, keep them foreground"* while the hook carried two of the four.

## The larger half — the hook never delivered any of it

Filing this required reading the session's own hook output, which did not say what the finding
assumed. The harness reported:

```
SessionStart:startup hook success: <persisted-output>
Output too large (40.2KB). Full output saved to: ...\tool-results\hook-<id>-stdout.txt
Preview (first 2KB):
```

The hook emitted **41,481 bytes**; the harness persisted all of it to a file and injected a
**~2 KB preview** ending inside `laws.md` at **A009**. So `vocabulary.md`, `chaz.md`, `bob.md`
and ~95% of `laws.md` were not reaching context either — absent by a different mechanism than
the three above, and absent in **every** session since the payload outgrew the ~21 KB that the
hook's introducing commit (`a1bbec03`) explicitly assumed would be injected.

Nothing announced it. The hook exits 0, so it was reported as **success** while delivering a
fragment, under a banner asserting *"Their current contents follow"* — which past the truncation
point was false.

## Repro

Start any session in this repo:

1. The SessionStart hook result reads `<persisted-output>` with `Output too large` and
   `Preview (first 2KB):` rather than the hook's text.
2. `grep -c '^=========='` on the hook's stdout prints `4`, never `7`; `way_of_working.md`,
   `ontology.md` and `axes.md` are never named.
3. Ask the session, without letting it open the file, what `workflow/bob.md` says. It cannot
   answer — the file is in the hook's stdout and not in its context.

## Root cause — L017, twice over

**The mandated-file list was written twice** — once as CLAUDE.md's numbered prose, once as a
`for f in ...` word list in `.claude/settings.json` — and only the first was authoritative. Two
copies of one list drift, and this one drifted **twice**, in the same direction, by the same
mechanism: a commit edits the prose and not the hook.

| commit | date | CLAUDE.md | hook | verdict |
|---|---|---|---|---|
| `a1bbec03` | 2026-06-17 | 4 items | 4 files | correct at birth |
| `186a082e` | 2026-07-17 | **+ `way_of_working.md`** | untouched | **drift** |
| `a46ab308` | 2026-07-22 | + `vocabulary.md` | **+ `vocabulary.md`** | correct — both edited |
| `0f4dd179` | 2026-07-23 | **+ `ontology.md`, `axes.md`** | untouched | **drift** |

`a46ab308` proves the correct pattern was known and cheap — its message says it *"wire[s] it
into the CLAUDE.md read-list and the SessionStart hook"*, one line in each file. `186a082e` and
`0f4dd179` never opened `.claude/settings.json`; neither diffstat names it.

That is **E002** (contract and implementation change in the same commit) failing because
**L017** was never applied to the list itself. The truncation is the same disease at a second
scale: a payload that grows whenever the spine is edited, against an injection budget nobody
stated, measured, or could detect breaching.

## Resolution

**Operator ruling 2026-08-02: "we're reading far too much at startup, trim aggressively."** The
finding's original fix sketch — add the three missing paths to the hook — is superseded. Adding
them would have taken the payload to 70,793 bytes: more correct against CLAUDE.md, further past
the threshold, still truncated. Correcting a list that is never delivered is not a fix.

**The SessionStart hook is deleted.** `.claude/settings.json` now carries only the `PreToolUse`
worktree guard, which is untouched and still fires.

This closes the root cause rather than the symptom. CLAUDE.md is injected in full by the
harness, so a hook that cats files CLAUDE.md already names is pure duplication — **it was the
second copy of the list, and deleting it leaves exactly one.** L017 is now satisfied in the
*mechanism*, not merely in the values: there is no longer a second list to drift out of step,
so the failure recorded twice in the table above cannot recur. The E007 checker this finding
originally specified (assert the hook's list equals CLAUDE.md's) is moot — it would police a
duplication that no longer exists.

**CLAUDE.md is rewritten curt** — 352 lines / 21,272 bytes → **167 lines / 9,196 bytes**. Every
rule is preserved; what went is rationale, and prose duplicating documents that already own it
(the corpus schema is `canonical_entity_model.md`'s; the finding format is
`workflow/README.md`'s). The "read these now" preamble is replaced by a **read-when table**:
pointers with a trigger condition, so a session reads `axes.md` when the work is genre-shaped
rather than never-or-always.

**Startup cost, measured:**

| | emitted | actually injected |
|---|---|---|
| before | 62,753 B (CLAUDE.md 21,272 + hook 41,481) | ~23 KB, truncated mid-`laws.md` |
| after | **9,196 B** | **9,196 B, complete** |

The second column is the one that matters: a session now receives all of what it is given,
instead of a fragment of a claim to have been given everything.

**Rationale was moved, not lost.** `workflow/git_sop.md` (new) holds the git reasons and
recipes — why the worktree is external, why each checkout needs its own `.venv`, the five-step
prune with why `-D` and not `-d`. That knowledge is safety-critical and was costing every
session ~4 KB to carry; it is now read at prune time.

**Two drifts fixed in passing**, both in text that was being rewritten anyway:

1. CLAUDE.md § Testing said *"Write and run tests as you go along whilst developing"* two lines
   above *"Run validators… ONLY when everything is complete"*. It contradicted itself and
   contradicted **E009** ("Test at the gate, not as you go"). Now: write as you build, run at
   the gate.
2. `tools\corpusuild_canonical.cmd` — a corrupted path (missing `\b`), stated once corrupted
   and once correctly in the same section. Now stated once, correctly.

**Not done:** nothing in this finding's scope. The truncation defect was briefly filed as #0273
and is **deleted** — the ruling above resolves it, and a finding for a hook that no longer
exists is queue noise.
