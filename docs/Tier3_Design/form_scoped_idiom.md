# Tier3_Design — Idiom as a Form-scoped schedule (a proposal against axes.md)

Status: **REFUSED (operator ruling 2026-08-16).** The §4 gate was decided the way that closes
this proposal: **`idiom` stays one global closed vocabulary (`VALID_IDIOMS`)** — retiring that
ratified list for per-Form rosters is too much effort for the return. Per §6 step 3, the
proposal does not stand and **#0306 Route A is the settled end state**: `device_schedule`
admits no idiom, the header prints `Idiom: -`, and a `--idiom` request is refused. Recorded here
so the same idea is not re-raised without the §4 vocabulary question being answered first (the
discipline `axes.md` §3a applied to `gait`). The analysis below is retained as the rationale for
the ruling, not as live direction.

Historical framing (what the note proposed): No code, no test, no genre change. It targeted
`docs/Tier1_Normative/axes.md` §3 (surface) and §6, and `docs/Tier1_Normative/definitions.md`
§ *Idiom*, and reopened the framing (not the fix) of finding **#0306**. Adopting it would have
been a Tier-1 normative ruling; `axes.md` is the authority on any overlap, and this note did not
pre-empt it.

Thesis: **the `device_schedule` Form does not "admit no idiom" — it carries a *schedule* of
idioms, one per span, and `figure_family` is that schedule's realisation.** "A piece has one
or more idioms, same vehicle" is not a new axis; it is the axis `axes.md` already declares,
read at its native cardinality instead of the degenerate one.

---

## 1 · The model already says this

`axes.md` classifies the four axis type-classes (§2), and idiom is not a scalar. It is a
**distribution** — *"a weighted vector over a value set — per voice for surface — scheduled
across the piece"* ([axes.md:60](../Tier1_Normative/axes.md); idiom is the named example, and
§3's surface table [axes.md:108](../Tier1_Normative/axes.md) lists it as `distribution` over
`VALID_IDIOMS`). §6 restates that the surface dimension is a set of per-voice distributions,
drawn in the planner and rendered as a schedule by the executor.

A distribution scheduled across the piece is, by definition, **one or more values placed on
the timeline** — exactly the operator's "1 or more." One value for the whole piece is the
*collapsed* case of that distribution, not a different kind of thing. So a Form that places a
different surface manner on each span is not an exception to the idiom axis; it is the axis
running at full cardinality, and a Form that fixes one manner for the whole piece is the axis
collapsed to a point.

**Consequence for #0306.** #0306 (Route A, landed `e963013d`) reads the prelude's idiom as a
scalar that no consumer reads, and stops the lie by emptying `device_schedule.legal_idioms`.
That fix is correct *as far as it goes* — no genre should print a surface its notes lack — but
"admits no idiom" describes the **collapsed scalar** the Form never had, not the **schedule**
it does have. The Form is the most idiom-*ful* one in the engine: it changes surface manner
span to span. Calling that "no idiom" is the scalar reading applied to a distribution.

## 2 · Why a literal rename does not work, and what rescues it

`figure_family` is not `idiom` at a finer grain today, and the two reasons matter.

**(a) Different dimensions.** `idiom`'s vocabulary is figure *manner / shape*
(`broken_chord`, `scalar`, `chromatic`). `figure_family`'s vocabulary is *accompaniment
texture* — what the non-lead voice does: `spun_gesture` (held support), `spun_dialogue`
(moving counter-line), `spun_parallel`, `spun_suspension`, `spun_leapbass` (the toccata's
leaping bass, pinned by a genre's `contract:`; deleted 2026-11-25, d762c8905), `pedal`
([recipe_device_parse.py:17](../../src/device_schedule/device_schedule_recipe_device_parse.py); the family is
data-authored on the device recipe, [recipe_types.py:67](../../src/device_schedule/device_schedule_recipe_types.py),
and stamped per device by the ISA, [device_isa.py:136](../../src/device_schedule/device_schedule_device_isa.py)
`device_family`, which takes the recipe's `figure_family` through `spin_family(..., default=_SPUN)`). The figure *shape* lives in the **cell**
(`GestureCell.intervals`, drawn from the mined vocabulary or the subject generator), not in the
family. Renaming `figure_family → idiom` would file textures under a word that has meant shapes.

**(b) But shape is not a scheduled lever on this Form anyway.** On `device_schedule` there is no
per-span `broken_chord vs scalar` *decision*: the cell is drawn once and the surface is whatever
that cell's intervals are. The **only** scheduled surface choice on this Form is the family. So
"idiom = the scheduled surface manner" resolves, on `device_schedule`, to `figure_family` — the
shape/texture distinction is philosophical here, not operative, because shape is not a lever.

Point (b) is what turns the operator's proposal from a category error into a real option: the
thing you would relabel `idiom` is precisely the thing that is actually scheduled.

## 3 · The proposal

> **Idiom is a per-voice surface distribution whose *value set is Form-scoped*. A Form that
> dispatches on idiom whole-piece (ritornello, periodic) draws one value from its roster; a Form
> that dispatches per span (`device_schedule`) draws a *schedule* from its roster, and that
> roster is the spin-family set. `figure_family` is the executor-level spelling of a
> `device_schedule` idiom value; the schedule of families on the spans **is** the piece's idiom
> distribution.**

This keeps `idiom` a single **axis** (surface manner, a distribution, per §2/§6) while making
its **vocabulary Form-relative** — which the model half-does already: `legality.yaml` keys
`legal_idioms` by Form, and idiom is *already* Form-scoped in reachability (definitions.md
§ *Idiom*: *"What makes an idiom live is a Form that dispatches on it"*). The change is to let a
Form scope the idiom *values* too, not only which of a global set it admits.

Under it, #0306's resolution is re-worded, not re-opened as a bug:

| #0306 Route A (today) | this proposal |
|---|---|
| `device_schedule.legal_idioms: []` — admits no idiom | `legal_idioms:` = the spin-family set — admits a *schedule* of them |
| header `Idiom: -` | header `Idiom: <the span schedule>` (e.g. `dialogue · parallel · gesture`) |
| a `--idiom` request is refused | a whole-piece `--idiom` request is refused *because the schedule is per span*, not because there is none |
| `figure_family` is an internal mechanism with no axis name | `figure_family` **is** the idiom axis on this Form |

The two honest halves of #0306 both survive: the **lie** stays closed (the header now names what
the spans actually do, span by span, instead of one manner the piece lacks), and the **want** (a
prelude that arpeggiates) is still unmet — that is the *cell/grammar* slice, orthogonal to this.

## 4 · The one decision this gates on

Everything above follows from a single ruling, and it is the only thing that needs deciding
first:

> **Is `idiom` one global closed vocabulary (`VALID_IDIOMS`), or a per-Form vocabulary?**

The proposal *requires* the second. `VALID_IDIOMS` is today a single ratified list, called out
by `definitions.md` § *Idiom* as a **stable API surface** (ratified `genre_taxonomy.md` §9.2).
Making idiom's value-set Form-scoped
retires that global list in favour of per-Form rosters (the shapes for ritornello/periodic, the
spin-families for `device_schedule`). That is the real cost, and it is a Tier-1 API change, not
a refactor.

If the ruling is "keep one global vocabulary," the proposal cannot stand and #0306 Route A is
the right end state: a Form whose surface vocabulary is not in the global list admits none of
it. If the ruling is "idiom is Form-scoped vocabulary," the proposal is the natural shape and
#0306 becomes a wording fix.

## 5 · What the proposal does NOT address

Stated plainly, because the goal is a design others can falsify (way_of_working §*understanding*):

- **`idiom` would mean a different *kind* of value per Form** — a shape on ritornello, a texture
  on `device_schedule`. That is coherent only under the reading "idiom = this Form's surface
  vocabulary." If the reader expects `idiom` to name the same *sort* of thing everywhere, this
  breaks that expectation, and the note does not resolve whether idiom is then one axis or a
  shared name over two.
- **It does not give the prelude arpeggios.** Shape lives in the cell; scheduling *textures* as
  idioms leaves the *shape* question exactly where #0306 left it (Route C: idiom-selects-grammar,
  or the `prelude_arch` restoration). This proposal is about the axis's cardinality and
  vocabulary, not about what the prelude sounds like.
- **It does not specify the header/annotation surface.** "Print the span schedule" is easy to
  say and needs a real format decision (a list? the dominant family? per-section?), which is an
  annotation-design question this note leaves open.
- **Migration cost is unestimated.** `VALID_IDIOMS` is imported widely; retiring it as a single
  list touches the resolver, the legality matrix, the annotation layer and every genre preset.
  No count is given here.
- **No corpus measurement backs the *weighting*.** `axes.md` says idiom is a *weighted* vector.
  The device walk that currently produces the family schedule is a mined Markov process, so a
  weighting exists — but whether it is the idiom distribution the corpus would draw has not been
  measured, and this note asserts the structure, not the numbers.

## 6 · Recommendation and entry condition

The proposal is truer to `axes.md` than #0306's "no idiom" wording, and it dissolves the
operator's recurring objection (a Form that is all-surface-change described as having no
surface axis). But it rests entirely on the §4 ruling, and that ruling has a real price
(retiring a ratified global vocabulary). So:

1. **Rule on §4 first** — global vs Form-scoped idiom vocabulary. Nothing else is worth
   detailing until that is decided; it is a normative call for the operator against `axes.md`.
   **RULED 2026-08-16: global.** The value set stays one closed `VALID_IDIOMS`; the effort of
   retiring a ratified list across the resolver, legality matrix, annotation layer and every
   genre preset is not warranted by the return.
2. If Form-scoped (not chosen): this note would have become the basis for an `axes.md` §3/§6
   amendment (idiom's value set is Form-relative; a per-span Form carries a schedule) and a
   `definitions.md` § *Idiom* rewrite, with #0306's resolution amended from "admits none" to
   "admits a schedule." **Not adopted.**
3. Global was chosen, so **the proposal is refused and #0306 Route A stands** — the same idea is
   not to be re-raised without the vocabulary question being answered first, the same discipline
   `axes.md` §3a applied to `gait`.

The operative guidance is unchanged and correct for building on this Form: the per-span surface
lever is `figure_family`, stamped by the device ISA. It is **not** also called `idiom` — §4
ruled the vocabulary global, so `device_schedule` simply admits no idiom.
