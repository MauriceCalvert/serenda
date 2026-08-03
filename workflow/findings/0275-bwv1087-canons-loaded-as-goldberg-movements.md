---
id: 275
slug: bwv1087-canons-loaded-as-goldberg-movements
severity: high
disposition: implemented
scope: src/corpus/tools/canonical/segment_plan.py, src/corpus/tools/canonical/source_identity.py, src/corpus/tools/canonical/movement_rules.yaml
rules: [E007]
blocked_by: []
---

# BWV 1087's fourteen canons load as BWV 988's movements — nine of them as the PREFERRED reading of a Goldberg variation

Closes the residue #0253 named and declined:

> **BWV 988's foreign file.** `… - 14 Canons on the Goldberg Ground.mid` is BWV 1087 and
> still loads under BWV 988's number; the count oracle cannot see it … and no textual
> signal distinguishes it. … The spurious ordinals remain.

## Repro

```bash
.venv\Scripts\python.exe -c "import sqlite3,re; c=sqlite3.connect('file:corpus/canonical.db?mode=ro',uri=True); print(*[r for r in c.execute(\"select catalog_number,ordinal,movement_title,sourceFile from vMovement where catalog='BWV'\") if re.fullmatch(r'\s*\d+\s*', r[2] or '')],sep='\n')"
```

Nine preferred movements corpus-wide carry a bare integer as their title. All nine are
BWV 988 — ordinals 5, 6, 7, 8, 9, 10, 11, 12 and 14 — and all nine come from one file.

## What is wrong

Two independent defects, both in the load pass, both producing BWV 1087 under BWV 988.

**1. The whole-work file is not read to its own end.**
`Goldberg Variations_BWV988 (Clavier-Übung IV).mid` carries 47 usable markers. Number 33
is the text **`End`**, and the fourteen after it are `Canon 1` … `Canon 14` — BWV 1087,
appended by the same publisher (Grossman, 1996/1997) because the canons are written on the
Goldberg's ground. `plan_marker_windows` numbers windows positionally and ran straight past
the terminator, so the canons became BWV 988 movements 34–47. **The source states the
boundary and the loader ignored the statement** — contrary to #0253's "no textual signal".

**2. The dedicated canons file is identified by a filename that names the wrong work.**
`… (Clavier-Übung IV) - 14 Canons on the Goldberg Ground.mid` carries exactly one BWV
token, `BWV988`, in its collection prefix. `source_names._work_key` reads the last token
and answers 988. Its own markers are the bare integers `1`..`14`, so it planned windows at
ordinals 1–14 — head-on with the Goldberg's real movements 1–14 — and **won nine of them**
on the quality vector (`path_order`, `quantise_quality`, `named_source`).

#0253 fixed the worst symptom (the `substantial` rule stopped 32-note windows beating the
Aria's 2,108) and left the cause. The nine that still win are not fragments; they are whole
canons of 300–1,400 notes, so no quality rule can tell them apart from the music they
displaced. Only identity can.

Meanwhile BWV 1087 — a catalogued work — held **0** preferred movements.

## Root cause, and why it is two fixes and not one

They fail in opposite directions and neither repair reaches the other. Fixing only the
terminator leaves the dedicated file still overwriting nine Goldberg movements; fixing only
the identity leaves the whole-work file still growing fourteen phantom ordinals.

**Terminator.** `End` is now DATA (`movement_rules.yaml: marker_terminator`), read by
`segment_plan._terminated` before every other rule. It is deliberately not a `marker_junk`
entry: junk is *ignored*, which would merge the `End` window into its predecessor and leave
the canons still numbered as movements. A terminator is a boundary of the WORK — the markers
after it are discarded and the last real window closes at its tick.

Measured over all 1,892 sources, matching `end|fine|the end|ende` anchored: three files
carry such a marker and only two mean it.

| file | marker | after it |
|---|---|---|
| `Goldberg Variations_BWV988 … .mid` | `End` at window 33/47 | 14 markers, 2,120 notes — BWV 1087 |
| `Prelude and Fughetta in F_BWV901.mid` | `End` at window 4/4 | nothing; window already dropped for holding no notes |
| `Prelude_Fugue, and Allegro … BWV998 - 2.Fugue.mid` | `fine` at window 2/3 | `D.S. al Coda`, 1,360 notes of the SAME movement |

`fine` is **not** matched, and that is the load-bearing exclusion: BWV 998's Fugue is a da
capo movement whose `fine` is a navigation mark. A pattern matching it would truncate a fugue
at its midpoint. The pattern is anchored to the bare word `end`, and
`check_fine_is_a_da_capo_mark_and_never_ends_the_work` is the fixture that keeps it so.

**Identity.** No rule over the filename can recover BWV 1087, because the filename contains
nothing to parse — the work is named only in prose, in a tail segment. Matching that prose
against catalogue titles is inference, which `analysis/io/selection.py` forbids and which
would silently re-point files nobody checked. So the repair is an AUTHORED roster,
`source_identity.yaml`, exactly as `source_exclusions.yaml` is authored: an operator states
what a file is, and `assert_roster_real` fails the build if either half of the statement
stops being true. It is applied to the `SourceName` before anything reads a work key, so all
four consumers of that key give one answer.

Re-pointed rather than excluded, because BWV 1087 is a real catalogue work the corpus
otherwise held not at all.

**#0253's "no textual signal" was wrong twice**, and both corrections are what made this
fixable. The whole-work file states its boundary with an `End` marker. The dedicated file
states its own identity outright: two of its `track_name` events read `14 Canons on the
First Eight Notes of the Goldberg Ground` and `BWV 1087`. That corroborates the roster entry
— a person can check it against the file — but it is deliberately NOT made into a loader
rule, because the same file's track-name namespace also holds `untitled`, a URL, an email
address and a row of dashes. Mining a catalogue number out of that would be a guess dressed
as a reading. Evidence belongs in an authored roster; only rules belong in the loader.

## Resolution

Landed with #0274 (the two are one rebuild; #0274's records were blocked on this).

* `movement_rules.yaml` — `marker_terminator`, with the three-file measurement recorded.
* `segment_plan._terminated` — truncate at the terminator, close the last window at its
  tick. Read BEFORE the count oracle and the window cap, so both count the markers this
  work actually claims.
* `source_identity.py` / `source_identity.yaml` — the authored roster and its validation;
  `load_pass` applies it and reports every re-pointing on the identity channel.
* Fixtures that must reject: the BWV 988 shape truncates and discards, the BWV 998 `fine`
  shape does not, the terminator is read before the count oracle, and a roster naming an
  absent file / an absent work / an unquoted number / a doubled file is refused.

**Measured after the rebuild:**

| | before | after |
|---|---|---|
| BWV 988 preferred movements | 46, ordinals 1..47 (gap 33) | 32, ordinals 1..32 |
| BWV 988 movements that are really BWV 1087 | 23 (9 preferred + 14 at 34..47) | 0 |
| BWV 1087 preferred movements | 0 | 14 |
| bare-integer preferred titles, under BWV 988 | 9 | 0 |
| bare-integer preferred titles, under BWV 1087 | 0 | 14 |

The bare-integer titles do not go away and should not: they are that file's own marker
texts, and it is a real encoding of a real work. What changes is which work they are filed
under. The falsifier is therefore "any under BWV 988", not "any at all".

Certify GREEN, 0 violations; invariant 15 (ordinal identity) and invariant 16 (genre
vocabulary) both clean.

## Not fixed here

**BWV 1080's two numbering schemes** — the split files count Contrapunctus 11 as movement 11,
the whole-work file counts the mirror fugues separately and lands its Contrapunctus 11 at 12.
#0253 already says this cannot be settled from the corpus, and it is why BWV 1080's catalogue
record carries genres but no titles: a catalogue title ranks above both sources (E15) and
would pick a winner on no evidence.
