# Spec: tracer.py

**Responsibility:** Accumulate structured diagnostic lines during a
pipeline run and write a `.trace` file on completion (D003). The trace
must allow debugging of any pipeline decision without access to source
code or a debugger.

**Files:** `src/tracer.py` (the facade: the `Tracer` protocol, `NullTracer`,
`NULL_TRACER`, `get_tracer`, `reset_tracer`, and re-exports), with the
concrete tracer split into sibling modules under the M008 size cap:
`src/tracer_pipeline.py` (`PipelineTracer`, `TRACE_ENABLED`,
`set_trace_enabled`), `src/tracer_faults.py` (`Fault`, `format_fault`),
`src/tracer_plan_lines.py` (the L1/L2 and L3 line builders),
`src/tracer_tree.py` (`TraceNode`, the tree-mode sink and the register
footer), `src/tracer_device_lines.py` (the DEVICE USE block),
`src/tracer_recording.py` (`RecordingTracer`, record and replay) and
`src/tracer_buffer.py` (the recorded-call buffer of the plan-time episode
stage). External callers import every public name from `tracer`.

---

## Design

The pure core (planner, composition models, renderers) never reaches a
module-global tracer (A008). Each core entry point takes a `tracer`
parameter typed by the `Tracer` protocol and defaulting to the no-op
`NULL_TRACER`; the driver wires the real `PipelineTracer` at the process
edge. `driver_pipeline._start_tracer` calls `set_trace_enabled(trace)`,
takes a fresh instance from `reset_tracer()` and opens the run with
`start(...)`; that instance is then passed down the pipeline. `get_tracer()`
returns the process instance (creating it if needed); `driver_refusal` and a
few edge tools (`chromatic.panel_render`) use it.

Tracing is controlled by the flag `TRACE_ENABLED`, owned by
`tracer_pipeline` (`tracer.TRACE_ENABLED` reads forward to it through a
PEP 562 module `__getattr__`, so there is one live binding). When `False`,
every `trace_*` method returns immediately and `write` returns `None`.
Tracing is off by default; the driver enables it via
`set_trace_enabled(True)` when the run asks for a trace.

The trace file is named `"{trace_name}.trace"` when `start` is given a
`trace_name`, otherwise `"{genre}_{key}.trace"`. The driver always passes
`trace_name=output_stem(brief)`, the stem shared by every output file of the
piece: `genre[_variant]_key_seed`. The file is written to the `output_dir`
given to `write`, else the one given to `start`; if both are `None`, `write`
returns `None` without raising.

A compose the engine REFUSES (it raises -- an L030 episode rejection, any
precondition assert) still writes its trace (#0377): `driver_refusal`
wraps `driver.compose`, writes the tracer the compose started, closes the
file with a `Refused: <ExceptionType>` block (the message, one indented
line per line) and re-raises. A compose that raises before starting its
own tracer writes nothing.

A woven piece plans each candidate subject against a `RecordingTracer`
(`tracer_recording.py`); only the plan of the subject taken is replayed
into the piece's tracer, so the trace states the one plan that sounded.

---

## Fault type

```python
@dataclass(frozen=True)
class Fault:
    bar:      int       # 1-based bar number
    beat:     Fraction  # beat within bar, 1-based; kept exact
    category: str       # e.g. "parallel_perfect", "unprepared_dissonance"
    message:  str
    severity: str = "error"  # D012 tier
```

`Fault` lives in `tracer_faults.py` (not in `domain.py`) because it is a
diagnostic type, not a domain type; `tracer` re-exports it. The driver
converts the checker's faults into it before `trace_faults`.

`bar_beat` delegates to the single moment-naming authority,
`checker.piece_checker_render.moment(bar=..., beat=...)`, so a fractional
beat is named truthfully (`bar 23 beat 4.75`) and never rounded (finding
0301). `format_fault(fault)` renders one fault as
`<bar_beat>: [<severity>] <category> -- <message>`; the flat lines and the
tree-mode FAULTS list share it.

---

## Trace layers

### Header

Written by `start`:
```
=== <genre> / <affect> / <key> / <tempo> bpm ===
```

### L1 -- Plan summary

Written by `trace_plan` (called by `driver.py` once the plan is built).
`<metre>` is the brief's own metre, printed as given:
```
L1 Plan: <total_bars> bars (<body_bars> body + <close_bars> close) | <n_entries> entries | <n_episodes> episodes | <n_cadences> cadences | <metre> | tempo=<tempo>
```

### L1 -- Subject

Written by the driver right after a Form draws its subject pair (before the plan lines), and
again whenever the 3-voice weave substitutes the next pool subject. It names the subject the
piece plays: the committed library row (the pair's `source_stem`, pinnable again with
`--subject`), or that the subject was composed on demand. A Form that states no subject writes
no such line. The imitative model's own `L1 Subject: kopfmotiv seeded by head gesture ...` line
is separate.

```
L1 Subject: library row <stem> (seed draw|pinned by --subject), sounding in <key>
L1 Subject: composed on demand (no library row), sounding in <key>
L1 Subject: library row <stem> (seed draw), sounding in <key> (weave substitute, draw_offset <k>)
```

### L2 -- Section list

One line per span, in bar order (a cadence sorts by its first bar). Written by
`trace_plan` in the same call as L1:

```
L2 Entry   bar <bar> <local_key> <treatment> voice=<lead_voice> cause=<cause|->
L2 Episode bars <start_bar>-<end_bar> <from_key> -> <to_key> device=<device|-> band v0=(<lo>,<hi>) v1=(<lo>,<hi>) ...[ sequence step=<+n> roots=<degrees>]
L2 Cadence bar <bar> <local_key> <cadence_type>[ [<slot> s<strength> <template> tells=<tells|-> susp=<figure>]]
```

The episode `band` is the planned register band per voice. The `sequence`
suffix appears only on a same-key sequence panel. The cadence bracket
appears only when the cadence has a `slot`; `susp=` only when it carries a
suspension figure.

`voice=` is the PLANNED `lead_voice`; where a woven stretto deployed on other parts, L2w below
names the parts that sounded it.

### L2w -- Woven body

Written by `driver_weave._traced` (called from `driver_weave.weave_body`) once the weave has
assembled the body -- not by `trace_plan`, since only the search knows whether a planned stretto
deployed or was substituted by a plain statement on its planned lead (which writes no line). Only
the woven path writes these lines. One `L2w Stretto` line per stretto the search DEPLOYED, in bar
order: `<lead>` and `<follower>` are the parts that sounded the subject
(`weave_deployed.DeployedStretto`), the pair the mix then reads as `EntrySpec.sounding_parts`;
`<delay>` is the follower's offset in WHOLE NOTES, printed as a bare fraction (`1/2` = a half note
later). Each varied entry writes its `L2w Variation` line (`weave_varied_tally.variation_report`),
and each drawn home part its `L2w Home part` line.

```
L2w Home part <part>: centre <centre>, window <window> (drawn)
L2w Stretto bar <bar>: the subject sounded in v<lead> and, <delay> later, in v<follower>
L2w Variation bar <bar>: sounded <what>; varied seats {<seat>: <count>, ...}
```

(Added 2026-09-30 at the parts core's WS, `nvoice_parts.md` S10.6 items 150-151.)

### L3 -- Render dispatch

One line per rendered span, written through `trace_render_span` by the
code that rendered it (the composition models `imitative`, `periodic` and
`canon_model`, `driver_pipeline` for cadences and episodes,
`realizer.span_render_loop`, and the plan-time episode stage
`planner.episode_cascades`). Shows the note count per voice, for every voice
of the plan.

```
L3 Entry   bar <bar> -> <n_v0> notes v0 | <n_v1> notes v1 | ...
L3 Episode bars <start>-<end> -> <n_v0> notes v0 | <n_v1> notes v1 | ...
L3 Figuration bars <start>-<end> -> <n_v0> notes v0 | <n_v1> notes v1 | ...
L3 Cadence bar <bar> -> <n_v0> notes v0 | <n_v1> notes v1 | ...
L3 Total: <total_notes> notes
```

`L3 Total` is written by `driver.py` after all spans have been rendered.

### L4 -- Fault summary

Written once by `driver_pipeline` after the counterpoint gate has run.

```
Faults: <errors> error(s), <warnings> warning(s) (criterion 2 counts errors; D012 tiers)
  <bar_beat>: [<severity>] <category> -- <message>
  ...
```

A clean piece writes `Faults: 0 error(s), 0 warning(s) (criterion 2 counts errors; D012 tiers)`.

### Scores

Written by `trace_scores` (the evaluation scorer's dashboard, `PieceScores.as_dict()`):
```
Scores:
  <name>: <value to 4 places>
```

### Tree mode

A device model may hand over a whole indented tree (`trace_tree(root, legend)`,
device_schedule_executor.md S8). The tree then REPLACES the flat lines at
serialise time; the faults and scores are rendered as the tree's footer, and
`trace_decision` lines are dropped. The report lines and the register block
(below) appear in both modes.

---

## Protocol: `Tracer`

`typing.Protocol` in `src/tracer.py`; `PipelineTracer`, `NullTracer` and
`RecordingTracer` all satisfy it.

```python
def trace_decision(self, line: str) -> None: ...
def trace_tree(self, root: TraceNode, legend: str) -> None: ...
def trace_render_span(self, spec: EntrySpec | EpisodeSpec | CadenceSpec | FigurationSpec,
                      notes: list[Note], plan: FormalPlan) -> None: ...
def trace_render_total(self, total_notes: int) -> None: ...
def trace_plan(self, plan: FormalPlan, affect: str, tempo: int, metre: tuple[int, int]) -> None: ...
def trace_faults(self, faults: list[Fault]) -> None: ...
def trace_scores(self, scores: dict[str, float]) -> None: ...
def trace_register(self, lines: list[str]) -> None: ...
def trace_report(self, line: str) -> None: ...
```

`NullTracer` implements every method as a no-op; `NULL_TRACER` is its shared
stateless instance and the core's default.

---

## Class: `PipelineTracer`

### `PipelineTracer.__init__(self) -> None`

Empty buffers (flat lines, register lines, report lines), name `"trace"`, no
output directory, no tree.

### `PipelineTracer.start`

```python
def start(
    self,
    genre: str,
    affect: str,
    key: str,
    tempo: int = 0,
    output_dir: Path | None = None,
    trace_name: str | None = None,
) -> None:
```

Resets the line buffer, records the header line, and remembers the name
(`trace_name` if given, otherwise `f"{genre}_{key}"`) and `output_dir`.

### `PipelineTracer.trace_plan`

```python
def trace_plan(
    self,
    plan: FormalPlan,
    affect: str,
    tempo: int,
    metre: tuple[int, int],
) -> None:
```

Appends the L1 Plan and L2 lines (`tracer_plan_lines.plan_lines`).

### `PipelineTracer.trace_decision`

```python
def trace_decision(self, line: str) -> None:
```

Appends one free-form per-decision line (D003). Every `L1 Subject`, `L2w`
and model-specific decision line arrives this way.

### `PipelineTracer.trace_tree`

```python
def trace_tree(self, root: TraceNode, legend: str) -> None:
```

Opens tree mode with the given tree and legend (see Tree mode above).

### `PipelineTracer.trace_render_span`

```python
def trace_render_span(
    self,
    spec: EntrySpec | EpisodeSpec | CadenceSpec | FigurationSpec,
    notes: list[Note],
    plan: FormalPlan,
) -> None:
```

Appends one L3 line for the span (`tracer_plan_lines.render_span_line`),
counting notes per voice over `plan.voice_count` voices.

### `PipelineTracer.trace_render_total`

```python
def trace_render_total(self, total_notes: int) -> None:
```

Appends the `L3 Total` line.

### `PipelineTracer.trace_faults`

```python
def trace_faults(self, faults: list[Fault]) -> None:
```

Appends the L4 fault block, counting `severity == "error"` faults as errors
and the rest as warnings; in tree mode it also hands the faults to the
tree's footer.

### `PipelineTracer.trace_scores`

```python
def trace_scores(self, scores: dict[str, float]) -> None:
```

Appends the `Scores:` block (v1_plan ruling 7); in tree mode it also hands
the scores to the tree's footer.

### `PipelineTracer.trace_register`

```python
def trace_register(self, lines: list[str]) -> None:
```

Keeps the register-authority table (register_authority_specs.md S4.6) in
a persistent buffer that `get_output` emits in both modes, last.

### `PipelineTracer.trace_report`

```python
def trace_report(self, line: str) -> None:
```

Keeps one report-mode measurement line (never gating: the breath report, `docs/Tier4_Specs/breath_report.md`) in a
persistent buffer that `get_output` emits in BOTH modes -- after the flat lines, or after a tree's FAULTS / SCORES
footer -- and before the register block, which is the same kind of buffer (`trace_register`). A `trace_decision`
line is dropped in tree mode; a report line is not.

### `PipelineTracer.get_output`

```python
def get_output(self) -> str:
```

Returns the accumulated trace text: the tree (tree mode) or the flat lines,
then the report lines, then the register footer. Used by `write` and by
tests.

### `PipelineTracer.write`

```python
def write(self, output_dir: Path | None = None) -> Path | None:
```

Writes `get_output()` as UTF-8 to `<dir> / f"{self._name}.trace"`, where
`<dir>` is `output_dir` if given, else the directory passed to `start`
(created if needed). Returns the path written, or `None` if `TRACE_ENABLED`
is `False` or no directory is known.

---

## Module-level API

```python
TRACE_ENABLED: bool = False            # owned by tracer_pipeline; read through tracer

def set_trace_enabled(enabled: bool) -> None:
    """Turn tracing on or off globally."""

def get_tracer() -> PipelineTracer:
    """Return the global tracer instance, creating it if needed."""

def reset_tracer() -> PipelineTracer:
    """Discard the current tracer and return a fresh one."""

NULL_TRACER: NullTracer                # the core's no-op default
```

---

## Integration points

| Caller | Call | When |
|---|---|---|
| `driver_pipeline._start_tracer` | `set_trace_enabled(trace)`, `reset_tracer()`, then `tracer.start(...)` | Before planning |
| `driver.py` | `tracer.trace_plan(plan, affect, tempo, metre)` | After the plan is built |
| Planner, models, `driver_weave`, driver | `tracer.trace_decision(line)` | At each traced decision |
| Composition models, `driver_pipeline`, `realizer.span_render_loop`, `planner.episode_cascades` | `tracer.trace_render_span(spec, notes, plan)` | After each span renders |
| `driver.py` | `tracer.trace_render_total(len(all_notes))` | After all spans |
| `driver_pipeline` | `tracer.trace_faults(faults)` then `tracer.trace_scores(scores.as_dict())` | After the gate and the scorer |
| `driver.py` | `tracer.write(output_dir)` | After the piece is written |
| `driver_refusal` | `get_tracer().write()` and the `Refused:` block | When a compose raises |

---

## Tests

`tests/tracer_test.py`:
- `check_write_accepts_non_ascii_message` -- a decision line carrying an
  em-dash writes as UTF-8 instead of raising.
- `check_a_report_line_reaches_a_flat_trace_before_the_register_block`
- `check_a_report_line_survives_tree_mode_where_a_decision_line_does_not`
- `check_the_null_tracer_takes_a_report_line`

`tests/tracer_tree_test.py` covers `render_tree` (box drawing, no trailing
whitespace, depth-two indentation), the legend (its part labels, the two-part
form, refusal of fewer than two parts), the sink, and `TraceNode` being frozen.
`tests/formal_planner_test.py` carries `check_tracer_disabled_by_default`,
`check_tracer_plan_and_write` and `check_tracer_singleton`.
`tests/tracer_recording_test.py` checks that `RecordingTracer` records every
protocol method and replays the calls in order.
