## 2026-09-23 (01:01) — 0411 the hold onset margin: built, confirmed, refused by Bob

Item 2 of the evening section, re-opened by the orchestrator's decision (Bob named the fault). Verified
against the mechanism first: of C/1002's six named collision bars, the long-hold ceiling reaches bar 6
only -- 13 is the complex's own vertical, 20 two weaving cells, 17/22/24 the lead's cell falling onto a
hold that started a third or more under it (the march's copies step the lead out of its band).

Measured (`tools/probe_hold_sides.py`, new): Bach never strikes a long hold on the voice beside it at
its onset -- an inner hold starts at least a minor third under the treble in 129 of 129, a treble hold
above the inner voice in 116 of 116, a bass hold below it in 56 of 56 -- while ours struck 10 of 69
inner holds and 2 of 48 treble holds in unison. During the hold he meets or crosses 10 of 140; not
imposed. Built in `weave_dwell.dwell_lane`: between-roof `upper - 3`, above-floor `upper + 1`, and a
length assert in `dwell_note`; sec 2.4 records why the margin is now imposed. Also fixed: both sinfonia
miners read a stale literal id tuple (the dwell miner could not run); they now take the `sinfonias`
slice through `slice_movements`.

Predicted and confirmed on C/1002, C/1000, Am/1000, Am/1002: 0 errors, same draws, onset unisons 12 -> 0,
first moved pitch exactly at bars 6, 6, 26, 11; 66 of 2234 notes; C/1002 moves one note (bar 6's dwell
A4 -> D4).

Blind Bob on Am/1002 (the piece it moved most): REFUSED -- bars 26-27 *"collapse the three voices into
octaves"*, bar 11's top *"leaps a major seventh, C5 to B5"* to a hold, bar 14's bass lands on the
middle's B3. All three are in bars the margin moved: the search took the next gate-clean candidate
(another voice's hold, another march) and nothing ranks its faults. This commit records the build; the
next reverts it and keeps the probe, the miner fix and the facts. Both of today's refusals have that
one cause -- the weave's missing cost function -- written into #0411's owed list, not filed.
