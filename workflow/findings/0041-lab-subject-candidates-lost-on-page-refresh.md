---
id: 41
slug: lab-subject-candidates-lost-on-page-refresh
severity: medium
scope: lab/static
rules: []
disposition: implemented
blocked_by: []
---

# Lab subject candidates are lost on page refresh

## Repro

In the subjects tab, generate one or more subject candidates (each card
is one seed's subject+countersubject pair, ~10s of server work). Refresh
the page. Every candidate card is gone; the pane reads "no candidates
yet". Library subjects (saved keepers) survive, because they are stored
server-side in `tools/lab/subjects/` and re-fetched on load; candidates
are not.

Live confirmation on the served build: `state.candidates.length` is
non-zero after generation, but `JSON.parse(localStorage.serenda_lab)`
has no `candidates` key, so a reload restores an empty list.

## Cause

Candidate cards live only in `state.candidates` (in-memory,
tools/lab/static/index.html). The persistence seam writes everything
*except* the candidates:

```js
function persist() {
  localStorage.setItem("serenda_lab", JSON.stringify({
    overrides: state.overrides, brief: brief(), tempo: ..., bars: ...,
    composecount: ..., candseed: ..., candcount: ..., tab: state.tab,
  }));        // <-- no `candidates`
}
```

`restore()` never reads candidates back, and `state.candidates`
initialises to `[]`. Compounding it, the three sites that mutate
`state.candidates` (generate push, per-card delete, "delete all") only
call `renderCandidates()`, never `persist()` -- so even the unrelated
toolbar fields are only saved if the user happens to twiddle a knob
afterward. The candidate objects are plain JSON from
`/api/subjects/audition` plus the `_brief`/`_overrides` snapshots, so
they are already serialisable; nothing prevented persisting them.

## Resolution

- `persist()` now includes `candidates: state.candidates`.
- `restore()` restores them defensively -- anything that is not an array
  of objects falls back to `[]` (guards a stale or hand-edited blob) --
  then calls `renderCandidates()` so the cards reappear on load.
- The three mutation sites (generate push, per-card delete, delete-all)
  now call `persist()` after `renderCandidates()`, so candidates are
  saved the moment they change rather than only on the next knob edit.

The `_brief`/`_overrides` provenance round-trips, so a restored card can
still be saved, verified, and composed exactly as before.

Verified live in the browser against the original repro: generated a
candidate (seed 3330); the fixed `persist()` wrote it to localStorage;
across a real page reload the localStorage blob survived and the fixed
`restore()` repopulated `state.candidates` (1) and rendered the card in
`#cands` (1 DOM card), provenance intact. On the unpatched served file
the same reload dropped the in-memory list to 0 -- the bug.

Visualisation/persistence-layer only; no generation, realisation, or
`.note`/`.mid` output is touched, so pipeline output is unchanged.
