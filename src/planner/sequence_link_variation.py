# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The capriccio body as SHORT CHAINS OF CHANGING MODELS (docs/Tier3_Design/toccata/toccata_implement.md S4d; S6q
carried 910/2's ONE model through 16 keys, and his ear: "variations are all simple transpositions", "the next bar is a
variation, not a simple transposition").

Measured over the toccatas' sequences and the fugues' gaps (`tools/toccata_links.py`, `sequence_links.yaml`): Bach's
runs of exact links are short (1 link 96, 2 links 35, 3 or more 11: `exact_runs`), and a run is broken (`breaks`), of
the kinds the body can build, by a change of RHYTHM (35), a VARIED unit (28), an EXCURSION that returns (13, `resume`),
or the chain ENDING into new material (56, every `end:` kind). A changed step (8) and a hand exchange (2) are left out:
the path draws the steps and the layouts are 910/2's groups.

So inside each layout group (a group's first link starts the plain model again) the body is cut into CHAINS: a model's
first link and a drawn run of exact links of it; then a break, drawn by its count, makes the next chain's model
(`planner.sequence_figure` makes the figure):
- RHYTHM: the figure's busiest half bar THINNED or restored;
- VARIED: 1-3 strikes of the figure moved (its join's at the mined share), kept as the model;
- ENDING: the figure TURNED back, or forward again;
- EXCURSION: the figure turned for 1-2 links (`excursions`), then the model resumes unchanged.
The other parts, the path, the layouts, the joins and the register are S6q's.

Seeded on the piece (A005, `SEED_LINK_VARIATION_SALT`); each link's model is traced.
"""
from __future__ import annotations

import random
from dataclasses import replace
from fractions import Fraction

from common.constants_form import SEED_LINK_VARIATION_SALT
from common.domain_chordal import Line
from paired_ideas.paired_idea import chance, draw
from planner.entry_variation import SLICES
from planner.link_rules import EXCURSION, VARIED, LinkRules, load_links
from planner.sequence_figure import Model, realised
from tracer import Tracer

_RHYTHM: str = "rhythm"
_END: str = "end"               # every `end:` kind of the mined breaks: the chain ends into new material
_END_PREFIX: str = "end:"


def built_breaks(rules: LinkRules) -> dict[str, int]:
    """The mined breaks the body builds (module docstring), the `end:` kinds pooled as one."""
    out: dict[str, int] = {k: v for k, v in rules.breaks.items() if k in (_RHYTHM, VARIED, EXCURSION)}
    out[_END] = sum(v for k, v in rules.breaks.items() if k.startswith(_END_PREFIX))
    assert set(out) == {_RHYTHM, VARIED, EXCURSION, _END} and all(v > 0 for v in out.values()), (
        f"the mined breaks lack a kind the body builds: {rules.breaks}; regenerate sequence_links.yaml")
    return out


def _changed(model: Model, kind: str, rules: LinkRules, rng: random.Random) -> Model:
    """The next chain's model after a break of *kind* (module docstring)."""
    if kind == _RHYTHM:
        return replace(model, thin=not model.thin)
    if kind == VARIED:
        return replace(model, varied=model.varied + ((draw(rules.strikes_changed, rng), chance(rules.join_only, rng)),))
    return replace(model, turned=not model.turned)


def plan_models(layouts: tuple[str, ...], rules: LinkRules, rng: random.Random) -> tuple[Model, ...]:
    """Each link's model (module docstring): chains inside each layout group."""
    breaks: dict[str, int] = built_breaks(rules)
    out: list[Model] = []
    while len(out) < len(layouts):
        group: str = layouts[len(out)]
        end: int = next((j for j in range(len(out), len(layouts)) if layouts[j] != group), len(layouts))
        model: Model = Model()
        while len(out) < end:
            out += [model] * min(1 + draw(rules.exact_runs, rng), end - len(out))
            kind: str = draw(breaks, rng) if len(out) < end else ""
            if kind == EXCURSION:
                out += [replace(model, turned=not model.turned, away=True)] * min(draw(rules.excursions, rng),
                                                                                   end - len(out))
            elif kind:
                model = _changed(model, kind, rules, rng)
    return tuple(out)


def vary_body(links: list[dict[int, Line]], *, figures: list[int], layouts: tuple[str, ...], slice_name: str,
              seed: int, start_bar: int, bar: Fraction, tracer: Tracer) -> list[dict[int, Line]]:
    """The body's *links* as short chains of changing models (module docstring), traced; *links* themselves where
    *slice_name* is "" (the brief names no restatement slice)."""
    if not slice_name:
        return links
    assert slice_name in SLICES, f"restatement_variation {slice_name!r} names no mined slice; one of {sorted(SLICES)}"
    models: tuple[Model, ...] = plan_models(layouts, load_links(), random.Random(seed + SEED_LINK_VARIATION_SALT))
    tracer.trace_decision(f"L2s chains from bar {start_bar}: {models_line(models)}")
    return [{**link, part: realised(link[part], model, (start_bar - 1 + i) * bar, bar / 2)}
            for i, (link, part, model) in enumerate(zip(links, figures, models))]


def models_line(models: tuple[Model, ...]) -> str:
    """Each link's model: '.' plain, r turned, h thinned, v<n> n varied strikes sets, x an excursion; '|' a new model."""
    codes: list[str] = []
    for i, m in enumerate(models):
        code: str = ("x" if m.away else "") + ("r" if m.turned else "") + ("h" if m.thin else "") + (
            f"v{len(m.varied)}" if m.varied else "")
        codes.append(("| " if i and m != models[i - 1] else "") + (code or "."))
    return " ".join(codes)
