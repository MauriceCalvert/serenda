# common / testing

**Test doubles and fixture builders**, kept in the source tree so any layer's tests can build
a valid domain object without hand-assembling one.

- `dto_builders.py` — builders for the `common.domain` value contracts, among them `a_textured`: a span
  with a planned texture shaped like the planner's, not drawn by it (cause `spin`, or `solo` with the
  principal T; a pedal holds a walk every bar).
- `service_builders.py` — builders for the value contracts owned by higher layers.
- `fakes.py` — fakes for the shell / edge ports (file, render, MIDI IO).
- `service_fakes.py` — fakes for the service ports.
- `spun_plans.py` — compose's plan prefix without the render, for real spun-path plans (the Forms that
  require a texture preset, their genres read by Form, never named). `tools/nvoice_plan_read.py` keeps its
  own staged copy of the same prefix, because the census records a refusal per stage. Its two roster reads,
  `spun_path_forms` and `genres_on`, are also read by one tool, the nvoice reporters' shell
  (`tools/nvoice_reporter_shell.spun_models`, for S1.5a's and S1.5b's dark reporters), which needs the spun-path
  genres by Form without naming one (M010) and restates neither.

The fakes exist because the domain is a pure functional core and all IO lives at the edges:
a test substitutes an edge rather than touching the disk.

## Outputs

None — test support only.
