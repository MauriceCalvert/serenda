## 2026-09-18 (22:40) — Project cost analysis -- 550 operator hours, 56k CHF, 12-21x against a by-hand build

Measured what Serenda has cost, and wrote it up as docs/Tier5_Guides/project_cost.md.

Method: clustered the 1,934 commits on master @9386e8e5 into working sessions (gap
over 90 min starts a new session), summed each session's span, added a 15-30 min
lead-in per session. 246 sessions, 450 spanned hours, 510-575 with lead-in. The band
across 60/90/120-minute thresholds is 430-640 h; 550 is the centre.

Two checks that the figure is not inflated: only 21 of the 450 spanned hours fall
between 01:00 and 08:00 (the unattended overnight runs barely move the clock), and 93
of the 187 calendar days carry no commit at all. What it misses is listening --
auditions leave no commit.

Artefact measured alongside: 148,284 hand-written SLOC (111,373 in src less vendor,
36,911 in tools), ~113,000 lines of design prose, 47,154 lines of findings, ~13,000
lines of hand-authored YAML. The ~196,000 lines under data/mined and data/counterpoint
are generated, not hand-written, and are excluded. Churn: 3,684,681 insertions against
2,625,187 deletions -- the code was written about 3.5 times over.

Cost: 550 h at 100 CHF/h = 55,000 CHF, plus at most 1,120 CHF of subscription over 7
billing months (Max 20x at 0.80 CHF/USD) = ~56,100 CHF, of which the tooling is 2.0%.
Against a by-hand rebuild of the same capability at 4-7 person-years, that is 12x to
21x cheaper. The doc deliberately quotes the capability ratio, not the 42-70x per-line
ratio, because the artefact is larger than the capability requires -- the M008 module
cap multiplies files and the doc-drift rule multiplies prose, so dividing by lines
rewards volume the tooling itself created the demand for.

Two assumptions flagged in the doc for the operator to correct: the plan tier (all
three are tabled; the verdict quotes the most expensive) and the USD/CHF rate.

Stated exposure: the artefact is portable (plain Python, YAML, SQLite) but 1,150
modules and 113,000 lines of lock-stepped prose are a machine-scale estate. The
doc-drift-is-a-defect rule becomes unenforceable if the tooling stops. That, not the
subscription, is the recurring cost.

Also noted: tier_structure.md defines Tier 5 as "How does baroque music work?", which
this document is not. It went there as asked; the note at its foot says the tier
definition has already drifted (seeds.md, reverb_setup.md, spike_findings.md,
failuremodes.md are all system-specific) and leaves the call to the operator.

Uncommitted in serenda-wt\project-cost on s/project-cost. validate.py: 450 findings OK.
