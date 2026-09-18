# What Sérenda cost to build

Measured 2026-09-18, from the git history of `master` at `9386e8e5` — 1,934 commits
spanning 2026-03-15 to 2026-09-18 (187 calendar days).

This guide answers three questions with numbers rather than impressions: **how much
operator time went in**, **what the same capability would have cost built by hand**,
and **what share of the bill the tooling actually was**. Every figure below is
reproducible from the repository; §7 gives the commands.

Two inputs are assumptions, not measurements, and are the operator's to correct:
the Claude Code plan tier (§5.1) and the USD→CHF rate. Neither changes the verdict —
§5.3 shows why.

---

## 1. Verdict

| | |
|---|---|
| Operator hours | **≈ 550 h** (band 430–640) |
| Operator cost @ 100 CHF/h | **55,000 CHF** (43,000–64,000) |
| Claude Code subscription, 7 billing months | **≈ 1,120 CHF** (worst case, Max 20×) |
| **Total** | **≈ 56,100 CHF** |
| Tooling share of total | **2.0 %** |
| Same capability built by hand | **680,000 – 1,190,000 CHF** |
| **Cost ratio** | **12× to 21× cheaper** |
| **Net saving** | **625,000 – 1,135,000 CHF** |

Each operator hour carried **1,240 – 2,160 CHF** of by-hand-equivalent output.

---

## 2. How the operator hours were measured

Commit timestamps were clustered into working sessions: a gap of more than 90
minutes starts a new session. Each session contributes the span from its first
commit to its last, plus a lead-in for the work done before the first commit landed.

| Measure | Value |
|---|---|
| Calendar span | 187 days |
| Days with at least one commit | **95** — roughly every other day |
| Sessions | **246** |
| Session length | median **1.0 h**, mean 1.8 h, longest 13.3 h |
| Sessions over 6 h | 16 |
| Hours spanned by commits | **450 h** |
| Plus lead-in at 15–30 min/session | **510 – 575 h** |

**Sensitivity to the session-gap threshold:**

| Gap | Sessions | Spanned | Total with lead-in |
|---|---|---|---|
| 60 min | 328 | 350 h | 432 – 514 h |
| **90 min** | **246** | **450 h** | **512 – 573 h** |
| 120 min | 192 | 544 h | 592 – 640 h |

The band is 430–640 h across every reasonable threshold; **550 h** is the centre.

### 2.1 What the number is not inflated by

- **Unattended overnight runs.** Only **21 of the 450 spanned hours** fall between
  01:00 and 08:00 — 5 %. The "continue draining, unattended" sessions appear in the
  commit log but barely move the clock.
- **Idle repository time.** Nothing counts a day without a commit. **93 of the 187
  calendar days contribute zero.**

The working day is unmistakable in the hour-of-day histogram: a 14:00–19:00 block, a
second at 21:00–00:00, and essentially nothing between 02:00 and 09:00.

### 2.2 What the number misses

**Listening.** Auditions happen in `d:\downloads\serenda`, not in git. Every ear
round — the four cello-bow rounds, the five prelude seeds, every A/B ranking — is
wall-clock that leaves no commit. At an hour a week that adds ~27 h, putting the
figure at 570–620. The verdict in §1 uses the conservative 550.

---

## 3. What exists

| Artefact | Size | Hand-authored? |
|---|---|---|
| Python, `src/` less `src/vendor/` | **111,373 SLOC**, ~1,150 modules | yes |
| Python, `tools/` | **36,911 SLOC** | yes |
| Design, architecture and spec prose | **~113,000 lines** | yes |
| Findings (450 of them) | **47,154 lines** | yes |
| YAML configuration (`genres/`, `models/`, `instruments/`, `consorts/`, `rules/`, `tuning/`, …) | **~13,000 lines** | yes |
| `data/mined/` + `data/counterpoint/` | **~196,000 lines** | **no — generated**; the miners that produce it are hand-authored |
| Tracked files | 6,134 | |

Total hand-written Python: **148,284 SLOC**.

**History:** 3,684,681 insertions against 2,625,187 deletions — roughly **1.06 M net
lines from 6.3 M lines of edit traffic**. The code was written about **three and a
half times over**. §6 argues that this ratio is the mechanism, not the waste.

---

## 4. The by-hand counterfactual

Two different questions, two different answers.

### 4.1 Reproducing this artefact — 10 to 15 person-years

148k SLOC plus 113k lines of lock-stepped normative prose plus 450 findings with
repros. At 50–80 SLOC/day sustained for novel, research-shaped work — not CRUD —
the code alone is 6–10 person-years, and the documentation estate another 2–4.

### 4.2 Reproducing this *capability* — 4 to 7 person-years

A person would not have built this artefact. Three of its properties are machine
shapes, not human taste:

- **~1,150 modules for 111k SLOC — 97 lines each.** That is the M008 statement cap,
  mechanically enforced. A person writes 300 files, not 1,150.
- **113k lines of design prose maintained in lock-step with the code**, under a
  doc-drift-is-a-defect rule. No solo human sustains that. They keep it in their
  head, and the head becomes the bus factor.
- **450 findings with reproductions.** A person fixes most of these in place and
  never writes them down.

A human building the same *musical* capability — mine Bach, compose preludes,
inventions, sinfonias, canons and dances under a counterpoint solver, realise them
through a tuned consort, gate on a checker — plausibly lands at 50–70k SLOC and 20k
lines of documentation. That is **4–7 person-years**.

**§1 uses the capability figure**, which is the honest comparison. Costing the
artefact figure would credit the tool for volume it created the demand for.

### 4.3 Converting to money

At **1,700 productive hours per year** for focused solo work:

| | Hours | @ 100 CHF/h |
|---|---|---|
| Capability rebuild (4–7 py) | 6,800 – 11,900 h | **680,000 – 1,190,000 CHF** |
| Artefact rebuild (10–15 py) | 17,000 – 25,500 h | 1,700,000 – 2,550,000 CHF |
| **Actual** | **550 h** | **55,000 CHF** |

---

## 5. The money

### 5.1 Assumptions

| Input | Value | Status |
|---|---|---|
| Operator rate | 100 CHF/h | given |
| USD → CHF | 0.80 | assumption; ±10 % moves the total by under 0.2 % |
| Billing months | 7 (2026-03 through 2026-09) | measured |
| Plan tier | see below | **assumption — correct this row** |

### 5.2 Subscription across plan tiers

| Plan | Monthly | 7 months | In CHF | Share of total |
|---|---|---|---|---|
| Pro | $20 | $140 | 112 CHF | 0.2 % |
| Max 5× | $100 | $700 | 560 CHF | 1.0 % |
| **Max 20×** | **$200** | **$1,400** | **1,120 CHF** | **2.0 %** |

§1 quotes **Max 20×** — the most expensive case. Any cheaper plan only strengthens
the conclusion, which is why the unknown does not need resolving.

### 5.3 Break-even

A Max 20× month costs **160 CHF — 1.6 hours** of operator time. It has to save 1.6
hours a month to pay for itself.

Measured, it saved **6,250 – 11,350 hours** over seven months: **890 – 1,620 hours
per month**. The break-even margin is roughly **550× to 1,000×**.

This is why the plan tier, the exchange rate and even a doubling of the subscription
price are all noise. At 100 CHF/h the tooling line is a rounding error against the
labour line, and would remain one if it cost ten times more.

### 5.4 Cost per line, and why it flatters

56,100 CHF over 148,284 SLOC is **0.38 CHF per line of Python**.

A loaded 100 CHF/h developer delivering 30–50 SLOC/day of tested, documented
production code costs **16–27 CHF per line**. That is a **42× to 70×** reduction —
and it is the wrong number to quote.

The per-line figure and the capability figure (12–21×) disagree precisely because
**the artefact is larger than the capability requires**. Machine-shaped code is more
voluminous: the module cap multiplies files, the doc-drift rule multiplies prose.
Dividing by lines rewards that volume. **Quote 12–21×, not 42–70×.**

---

## 6. What the money did not buy

**The ear.** The 550 hours are overwhelmingly operator judgment — listening, ranking,
refusing. No subscription substitutes for it, and it does not compress. The cello-bow
thread took four rounds of listening to arrive at one measured fact about the VPO
sustain samples. The prelude-break plan took five. Each round's question depends on
the previous round's answer, so they cannot be batched or parallelised.

**Knowing what to measure.** Every musical decision here is downstream of a
measurement against `canonical.db`. Writing a miner is a day's work; knowing *which*
question to mine, and recognising when the answer refutes the design, is the
musician half of the job.

**The mechanism, stated plainly.** What the money bought was the 3.5× churn ratio in
§3. 6.3 M lines of edit traffic for 1.06 M net lines means designs were built,
measured, refuted and rebuilt rather than specified up front. The canon-register
episode is the type case: the obvious selection criterion was measured against Bach,
refuted for half the presets, and the negative result written into the data file as
`target: none`.

That way of working is only available when **rewriting is cheap**. For a solo human
at 100 CHF/h, discarding 2.6 M lines is unaffordable — so they specify up front,
guess wrong, and live with the guess. The saving is not typing speed. It is that
being wrong stopped being expensive.

---

## 7. Reproducing this measurement

From the main checkout:

```
git rev-list --count HEAD
git log --format=%at | sort -n > ts.txt
git log --shortstat --format= | grep -E "insertion|deletion"
find src -name "*.py" -not -path "src/vendor/*" | xargs cat | grep -vc "^\s*$"
find tools -name "*.py" | xargs cat | grep -vc "^\s*$"
git log --format=%ad --date=format:%H | sort | uniq -c
```

The session clustering is six lines of Python over `ts.txt`: walk the sorted
timestamps, start a new session on a gap over 5,400 s, sum each session's span, then
add the per-session lead-in. The insertion/deletion totals are the sum over the
`--shortstat` lines.

---

## 8. Caveats, and one exposure

**The counterfactual is an estimate, not a measurement.** The 4–7 person-year figure
rests on a judgment about what a competent solo builder — programmer *and* musician —
would have written. The 550 hours are hard; the 680k–1,190k CHF is not. Treat the
ratio as an order of magnitude, not a quotation.

**The rate is the operator's own, not a market rate.** At a loaded consultancy rate
the labour line rises and the tooling share falls further. The conclusion is
directionally stable under every rate that makes the project worth doing at all.

**The exposure is maintenance, not construction.** The artefact is plain Python, YAML
and SQLite — portable, no vendor lock in the output. But **1,150 modules, 113,000
lines of lock-stepped prose and 450 findings are a machine-scale estate.** They were
built at machine speed and they are maintained at machine speed. A solo human cannot
hold them in lock-step; the doc-drift-is-a-defect rule in `CLAUDE.md` becomes
unenforceable the day the tooling stops. That, and not the subscription line, is the
real recurring cost of having built it this way.

---

## Note on placement

`docs/tier_structure.md` defines Tier 5 as *"How does baroque music work?"* — musical
technique a human musician would recognise. This document is project economics and
does not meet that definition. It sits here because Tier 5 has in practice become the
project's how-and-why shelf (`seeds.md`, `reverb_setup.md`, `spike_findings.md`,
`failuremodes.md` are all system-specific rather than musical). Either the tier
definition should be widened to match its contents, or this document and its
neighbours belong somewhere else. Operator's call.
