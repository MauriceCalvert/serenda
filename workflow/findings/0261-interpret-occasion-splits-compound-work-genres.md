---
id: 0261
slug: interpret-occasion-splits-compound-work-genres
severity: medium
disposition: implemented
scope: src/corpus/tools/canonical/interpret_occasion.py
rules: [L021, E007]
blocked_by: []
---

# `interpret_occasion._CONTAINERS` omits the compound containers, so 88 movements take the first half of their work's genre — 16 of them titled *Fuge* are labelled `prelude`/`fantasia`, against the module's own docstring

## Problem

`tMovementClass.occasion` is the corpus's own reading of what a movement IS. For every movement
of a `prelude-and-fugue`, `fantasia-and-fugue` or `toccata-and-fugue` work whose title yields
nothing, it returns the **first half of the pair** — so a fugue is recorded as a prelude.

## Root cause

`src/corpus/tools/canonical/interpret_occasion.py`

**The table, lines 66-67** — every entry is a single word, so no compound genre can match:

```python
_CONTAINERS = frozenset({"suite", "partita", "sonata", "cantata", "mass", "passion",
                         "oratorio", "magnificat", "motet", "trio", "song"})
```

**The fallthrough, lines 97-99** — a genre not in that set is read as if it stated the
movement's own form:

```python
    if not work_genre or work_genre.lower() in _CONTAINERS:
        return None
    return form_term(work_genre)
```

**`form_term`, lines 78-82** — takes the FIRST known form word, so `'prelude-and-fugue'`
tokenises to `['prelude','and','fugue']` and yields `'prelude'` for *both* halves:

```python
    for word in _WORD.findall(text):
        form = _FORMS.get(word.lower())
        if form is not None:
            return form
```

**The docstring the code contradicts, lines 90-92:**

> A hyphenated container genre is left to the title rather than split on the movement's
> ordinal -- 964 of 1,226 movements take their boundary from a FILENAME, so an ordinal is
> not a reliable index into the genre's parts.

It is **not** left to the title. When the title yields nothing the code falls through to
`form_term(work_genre)` and returns the first half. The module's own header (lines 20-24) states
the rule this breaks: *"Neither is inference: this module MATCHES a known form word …"*.

## Blast radius

`corpus/canonical.db` @58beda9a, 1,322 preferred movements, `occasion` non-null on 1,000.

**88 movements** carry an `occasion` derived from a compound (`x-and-y`) work genre:

```
prelude-and-fugue         58  -> all labelled 'prelude'
fantasia-and-fugue        14  -> all labelled 'fantasia'
toccata-and-fugue          7  -> all labelled 'toccata'
prelude-and-fughetta       5  -> all labelled 'prelude'
fantasia-and-fughetta      4  -> all labelled 'fantasia'
TOTAL                     88
```

Of those, **37 at ordinal 1** (mostly right by luck — the prelude really is first) and **51 at
ordinal ≥ 2**, the demonstrably-wrong core. **16 of the 51 are titled `Fuge`**, including four
WTC Book II fugues (BWV 870, 872, 874, 875) and BWV 904's *Fantasia and Fugue*, each recorded as
its work's first half.

The 88 count is ordinal-independent — it is exactly the set where `form_term(title) is None and
occasion is not None and '-and-' in work_genre`. Ordinal is used only to characterise them,
never to fix them:
[#0253](0253-corpus-ordinals-do-not-index-the-work.md) establishes that corpus ordinals do not
index the work.

**Consumer reach today: zero.** `occasion` appears nowhere in `src/analysis/` or
`tools/analysis/`, and `vMovement` does not expose the column. That is what caps severity at
medium — and it is exactly what [#0252](0252-single-ordinal-movements-can-never-carry-a-catalogue-genre.md)
would change.

## Why this must be fixed BEFORE #0252's rule 2

#0252's proposed rule 2 — *"where a file plans exactly ONE movement and the catalogue divides
the work into no movements, the movement takes the work's genre unless that genre is a container
(`interpret_occasion._CONTAINERS`)"* — moves this exact table onto `tMovement.genre`, the
**addressable** column. #0252 already notes that `_CONTAINERS` needs the compound entries added.
This finding is the measurement behind that note, and the ordering consequence is concrete: if
rule 2 lands against today's `_CONTAINERS`, the 88 mislabels stop being an unread interpretation
and become a `--genre prelude` slice that silently contains fugues.

## Fix sketch

Add the compound containers — `prelude-and-fugue`, `fantasia-and-fugue`, `toccata-and-fugue`,
`prelude-and-fughetta`, `fantasia-and-fughetta`, `prelude-and-partita`,
`allemande-and-courante` — to `_CONTAINERS`, so the fallthrough returns `None` and the occasion
is withheld rather than guessed. Withholding is the correct answer: the corpus cannot tell which
half a movement is without a reliable ordinal, and #0253 says the ordinal is not reliable.

The docstring then becomes true. This is a corpus-build change and takes effect on the next
rebuild.

## Reject fixtures (E007)

**Must reject:** a movement of a `prelude-and-fugue` work whose title yields no form word must
get `occasion = None`, not `'prelude'`. Corpus fixture: any of the 16 `Fuge`-titled rows, e.g.
BWV 870 ordinal 2.

**Must NOT reject:** a movement whose TITLE states a form word must still take it — a movement
of a `prelude-and-fugue` work titled `Fuge` must be `'fugue'` from the title, not `None`. A fix
that blanks the whole family fails here.

**Must NOT reject:** a single-word non-container work genre must still propagate — a movement of
a `toccata` work with no usable title must remain `'toccata'`. A fix that adds every hyphenated
string to the set, or that stops propagating work genre entirely, fails here.

## Deliberately NOT filed: "add an `occasion` filter to `Slice`"

`occasion` covers 162 movements as `prelude` against the catalogue's 16, so it looks like the
richer address. It is not one, and the harness's refusal to read it is a **documented, reasoned
decision**, not an omission — `src/analysis/io/selection.py:26-35` states it.

Measured provenance of the 1,000 occasion values: **546 from the TITLE, 454 from the work
genre.** Of the 546 title-derived: `filename` 265, `track_name` 104, `catalogue` 177 — so **369
of 546 (67.6%) come from exactly the unauthored sources `selection.py` names.** One of the 88
compound-fallback movements is literally titled `email - hotjuggle@hotmail.com`, corroborating
the docstring's own example. Combining the 369 unauthored-title values with these 88, **457 of
1,000 (45.7%) rest on what the analysis layer has explicitly refused to read.**

Two mechanical reasons besides: `tMovementClass` has `form_conf`, `idiom_conf` and
`texture_conf` but **no `occasion_conf`**, so a `Slice` filter could not threshold the
occasion's own reliability; and `_GENRE_FIELDS` feeds `coverage_note`, whose message is
*"{field}: N of M movements carry no {field} in the catalogue"* — adding `occasion` would emit
the literally false sentence *"322 of 1322 movements carry no occasion in the catalogue"*.

If the operator wants `occasion` addressable, that is a ruling to reverse a design decision, not
a defect to fix.

## Correction to a figure in circulation

`tMovementClass.method` is `'authored-heuristic'` for all 1,322 rows. But **`confidence` on
occasion-carrying rows runs 0.40–0.905, median 0.635, mean 0.637**, with 743 of 1,000 below 0.70.
The "0.50–0.55" figures quoted elsewhere belong to **`form_conf`**, where 591 of 1,000 rows sit
at exactly 0.5 or 0.55. Do not repeat 0.50–0.55 as the occasion confidence.

## Resolution

Implemented @abe3df7a, before #0252's rule 2 as the ordering constraint requires.

The compound connective is matched **STRUCTURALLY** (`-and-`) rather than enumerated, and that
is the substantive difference from the fix sketch: `tWork.genre` holds NINE such pairs and this
finding listed seven -- `trio-and-fugue` and `ciacona-and-fugue` were missed because they carry
no PREFERRED movement, so a `vMovement` query does not see them. An enumeration would have gone
stale on the tenth. A hyphen alone is not the signal: `chorale-prelude` names ONE form and must
still propagate, so the connective is matched and not the punctuation.

`concerto` and `variation` joined the single-word set: a movement of a concerto is an Allegro
and a movement of a variation set is one variation, so neither IS the work's genre. They were
reachable only through `occasion`, which has no consumer, until rule 2 made this set decide an
addressable column.

**The German `Fuge` joins `_FORMS`,** and that is the half the container rule alone would not
have delivered: 16 movements STATED their form and were heard to state nothing, so withholding
would have left them `None`. The container rule and this row are one fix -- the module's
contract is to MATCH a stated form, not to withhold from one.

The predicate lives in `canonical_constants.is_work_container`, beside `UNATTESTED_ORDINAL` and
for the identical reason: two phases now ask the question, and the load-side one writes the
ADDRESSABLE column.

Reject fixtures in `tests/corpus/interpret_occasion_test.py`, proven to reject: pre-fix,
`form_term('prelude-and-fugue')` returned the pair's first half for every one of the nine
genres. The must-not-reject direction is pinned in both forms -- a stated title still wins, and
a single-word non-container genre still propagates.
