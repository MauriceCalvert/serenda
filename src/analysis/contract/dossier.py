"""Render a validated analysis result to a prose dossier (analysis_harness.md move D).

A deterministic view of the structured findings -- the survey run's always-available
readable face. The workflow's Synthesis phase can produce a richer narrative; this is
the testable baseline that turns a result.json into dossier.md.

    python -m analysis.contract.dossier --kind opening --result run/args... --out dossier.md
"""
from __future__ import annotations

import argparse
import json
import sys

from analysis.contract.contract_schema import load


def _lines_opening(r) -> list[str]:
    out = [f"## Archetypes ({len(r.taxonomy.archetypes)})"]
    out += [f"- **{a.name}** -- {a.contrast_axis} (members {a.members})" for a in r.taxonomy.archetypes]
    out.append("\n## Three picks")
    out += [f"- **{p.archetype}** ({p.home_key} {p.mode}, {p.metre}, tempo {p.tempo}) -> {p.model_hint}"
            for p in r.taxonomy.three_picks]
    out.append("\n## Vocabulary")
    for v in r.vocab:
        out.append(f"### {v.lens}\n{v.summary}")
        out += [f"- **{c.name}** -- {c.description} [{c.plagiarism_note}]" for c in v.classes]
    out.append("\n## Reuse")
    out += [f"- **{p.archetype}** -> `{p.composition_model}` + {p.idioms}; new: {p.minimal_new_code} "
            f"(~{p.sloc_estimate} SLOC)" for p in r.reuse.picks]
    out.append("\n## Verdicts")
    out += [f"- {v.archetype}: **{v.verdict}**" for v in r.verds]
    return out


def _lines_form(r) -> list[str]:
    out = [f"## Form types ({len(r.taxonomy.form_types)})"]
    out += [f"- **{t.name}** -- {'; '.join(t.traits[:3])} (members {t.members})"
            for t in r.taxonomy.form_types]
    out.append(f"\n**Dominant pattern:** {r.taxonomy.dominant_pattern}")
    out.append(f"\n**Section stats:** {r.taxonomy.section_count_stats}")
    out.append("\n## Vocabulary")
    for v in r.vocab:
        out.append(f"### {v.lens}\n{v.summary}")
        out += [f"- **{c.name}** -- {c.description} [{c.note}]" for c in v.classes]
    out.append("\n## Verdicts")
    out += [f"- **{v.verdict}**: {v.claim}" for v in r.verds]
    return out


_RENDERERS = {"opening": _lines_opening, "form": _lines_form}


def render(kind: str, result: dict, *, title: str = "") -> str:
    """Render a result dict (validated via schema.load) to dossier markdown."""
    make = _RENDERERS.get(kind)
    assert make, f"no dossier renderer for kind {kind!r}; known: {sorted(_RENDERERS)}"
    head = [f"# {title or kind} -- analysis dossier ({kind})", ""]
    return "\n".join(head + make(load(kind, result))) + "\n"


def main() -> None:
    ap = argparse.ArgumentParser(description="Render an analysis result to a dossier.")
    ap.add_argument("--kind", required=True, choices=sorted(_RENDERERS))
    ap.add_argument("--result", required=True, help="the workflow result.json")
    ap.add_argument("--out", required=True, help="dossier.md path")
    ap.add_argument("--title", default="")
    args = ap.parse_args()
    with open(args.result, encoding="utf-8") as handle:
        result = json.load(handle)
    with open(args.out, "w", encoding="utf-8") as handle:
        handle.write(render(args.kind, result, title=args.title))
    print(f"wrote dossier -> {args.out}", file=sys.stdout)


if __name__ == "__main__":
    main()
