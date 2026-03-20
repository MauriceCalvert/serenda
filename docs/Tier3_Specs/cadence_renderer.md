# cadence_renderer.md — SUPERSEDED

This spec is superseded by `docs/Tier2_Design/formal_section_generators.md`.

The closing generator owns the entire peroratio including the cadential
formula. Intermediate cadences (HC, IAC) are formulaic stamps rendered
directly from `data/cadences/templates.yaml` by the cadence planner.

Useful material absorbed into the new design:
- Template format (fraction-of-bar durations, §13 in definitions.md)
- IAC/DC pitch adjustments (soprano to mediant / bass to submediant)
- Suspension insertion logic (preparation pitch = resolution + diatonic step)
- Duration conversion: `duration_wn = Fraction(template_string) * bar_length`

Everything else is deleted. The CadenceRenderer class does not exist.
