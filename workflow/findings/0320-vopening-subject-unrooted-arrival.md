---
id: 0320
slug: vopening-subject-unrooted-arrival
severity: medium
disposition: implemented
scope: src/checker/piece_checker_harmony.py (check_rooted_arrivals)
rules: [E010]
blocked_by: []
---

# The piece-start rooted-arrival rule rejects a solo dominant-opening subject

## The plain fact (not a mystery)

A subject that opens on scale-degree 5 enters, alone, on the dominant. Its first sonority
is therefore the dominant, never a root-position tonic — obviously. `check_rooted_arrivals`
([piece_checker_harmony.py](../../src/checker/piece_checker_harmony.py)) treats the piece's
FIRST sonority as a structural arrival and requires its lowest sounding note to be the
slot's root. So every dominant-opening subject fails it with:

```
bar 1: [error] unrooted_arrival (soprano) -- structural arrival on the I of C major:
       the lowest sounding note is G, not the root C
```

A tonic-opening subject satisfies the rule trivially (it opens on C), which is why this
never surfaced while the library was tonic-only. Bar 1 is verified MONOPHONIC — the subject
alone (second voice enters bar 2) — so there is no bass that could plant the root; the rule
simply was not scoped for a V-opening.

Because it is a D012-tier ERROR, E010 forbids auditioning EVERY V-opening piece. So enabling
dominant-opening subjects (landed on `s/v-opening-answer`) is generation-correct but not
auditionable until this rule is ruled on.

## The decision (operator's — it is a normative rule)

Should the piece-start arrival be exempt when the opening is a solo statement on the
dominant (a legitimate V-opening subject)? Corpus evidence to settle it: how do Bach's
V-opening subjects (fugue/invention) meet bar 1 — the opening statement is on the dominant
by construction, so the "rooted arrival" clause plausibly should apply to CADENCES and a
tonic-opening start only, not a dominant-opening start. The fix is contained
(`_arrival_onsets` / `check_rooted_arrivals` scope), but it is laws.md territory, so it is
flagged, not changed in the enablement commit.

## Repro

With a promoted `4-4_1bar_bar` library containing dominant-opening subjects:

```
.venv/Scripts/python.exe tools/compose.py --genre invention --home-key C --seed 1000 --subject <a-degree-5 stem> --out <dir>
```

Every V-opening subject fires the bar-1 `unrooted_arrival`; confirmed identical across
`dcp_C_0_01`, `dcp_C_0_08`, `dcp_C_0_12`. A tonic-opening subject on the same library never
fires it.

## Not in scope

The other compose errors (parallel_perfect, masked_resolution, chord_not_stated, and a
bar-1 `voice_crossing`) are the pre-existing #0314-family generation gap — every one of them
fires on the tonic-opening baseline on the same uncurated small sweep too, so they are
unrelated to opening degree and untouched here. The production re-sweep + curation is the
path to an otherwise error-clean surface.

## Resolution

Operator ruling (this session): fix the rule scope in the enablement change. `check_rooted_
arrivals` now **skips an arrival instant where fewer than two voices sound** — a single note
is not a chord and cannot be inverted, so a monophonic opening statement (the universal solo
subject entry, which may idiomatically open on the dominant) is not an unrooted arrival. The
exemption is voice-count-gated, not "a dominant bass is fine": once a second voice sounds the
opening is a real chord and an inverted bass still faults. Verified: composing every
V-opening subject (`dcp_C_0_01/08/12`) no longer fires the bar-1 `unrooted_arrival`; the
existing rooted-arrival fixtures still pass; a new must-reject
(`check_a_two_voice_dominant_bass_opening_still_faults`) pins the gate. The residual bar-1
`voice_crossing` is the pre-existing item above (it fires on the tonic baseline too), not
this rule.
