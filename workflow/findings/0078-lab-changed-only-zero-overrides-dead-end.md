---
id: 0078
slug: lab-changed-only-zero-overrides-dead-end
severity: medium
disposition: implemented
scope: tools/lab/static
rules: [D010]
blocked_by: []
---

# Lab "changed only" filter with zero overrides looks like a broken page

## Repro

1. Open the lab. In the groups area click the **changed only (N)** chip.
2. Reset every knob you had changed (or start fresh — N = 0).
3. The chip choice is persisted to `localStorage` (`serenda_lab.chip`),
   so it survives reload.

## Symptom

Every knob panel renders its `<h3>` title and **no knob rows**. The
"show all (N more)" escape link is deliberately suppressed in changed
mode (`renderGroups`, `state.chip !== "changed"` guard at
`tools/lab/static/index.html:434`), and the per-knob `visible` filter
(`:427`) hides every row because none are in `state.overrides`. The
operator sees a wall of bare titles with no affordance to recover, and
because `chip` is persisted the page reopens in the same state. It reads
as "the lab is broken — only displays titles."

This is purely client state: the served HTML is byte-identical to a
working instance (only line endings differ). A fresh origin (different
port → separate `localStorage`) renders normally.

## Cause

`renderGroups` renders a panel for every manifest group unconditionally,
then filters knob rows. In changed mode with no overrides this yields
empty titled panels and, by design, no "show all" link — a dead-end UI
state (violates D010: the generator should prevent the dead-end, not
emit it).

## Resolution

In changed mode, skip group panels that have no changed knob, and when
none qualify render a single empty-state panel with a one-click
**show all groups** link back to the unfiltered view.
