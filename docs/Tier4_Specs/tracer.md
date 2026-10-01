# Spec: tracer.py

**Responsibility:** Accumulate structured diagnostic lines during a
pipeline run and write a `.trace` file on completion (D003). The trace
must allow debugging of any pipeline decision without access to source
code or a debugger.

**File:** `src/tracer.py`

---

## Design

A module-level singleton (`PipelineTracer`) is initialised once per
run and called from `planner.py` and `renderer.py`. All callers use
`get_tracer()` to obtain the instance. The singleton is reset at the
start of each new piece via `reset_tracer()`.

Tracing is controlled by the module-level flag `TRACE_ENABLED`. When
`False`, every `trace_*` method returns immediately and `write` returns
`None`. Tracing is off by default; the entry point enables it via
`set_trace_enabled(True)`.

The trace file is named `"{genre}_{key}_{seed}.trace"` and written to the
configured `output_dir`. If `output_dir` is `None`, `write` returns
`None` without raising.

A compose the engine REFUSES (it raises -- an L030 episode rejection, any
precondition assert) still writes its trace (#0377): `driver_refusal`
wraps `driver.compose`, writes the tracer the compose started, closes the
file with a `Refused: <ExceptionType>` block (the message, one indented
line per line) and re-raises. A compose that raises before starting its
own tracer writes nothing.

---

## Fault type

```python
@dataclass(frozen=True)
class Fault:
    bar:      int    # 1-based bar number
    beat:     float  # beat within bar, 1-based
    category: str    # e.g. "parallel_fifth", "cross_relation"
    message:  str    # human-readable description
```

`Fault` is defined here (not in `domain.py`) because it is a diagnostic
type, not a domain type. It is used only by `tracer.py` and the
counterpoint checker (roadmap: see `workflow/todo.md`).

`bar_beat` property:

```python
@property
def bar_beat(self) -> str:
    return f"{self.bar}.{self.beat:.0f}"
```

---

## Trace layers

### L1 — Plan summary

Written once after `Planner.plan` completes. Shows:
- genre, affect, home key, metre, tempo
- total bars
- entry count, episode count, cadence count

Format:
```
=== <genre> / <affect> / <key> ===
L1 Plan: <total_bars> bars | <n_entries> entries | <n_episodes> episodes | <n_cadences> cadences | <metre> | tempo=<tempo>
```

### L1 — Subject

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

### L2 — Section list

One line per section, in bar order. Written after `Planner.plan`
completes (same call as L1). Format varies by section type:

```
L2 Entry   bar <bar> <local_key> <treatment> voice=<lead_voice>
L2 Episode bars <start_bar>-<end_bar> <from_key> -> <to_key>
L2 Cadence bar <bar> <local_key> <cadence_type>
```

`voice=` is the PLANNED `lead_voice`; where a woven stretto deployed on other parts, L2w below
names the parts that sounded it.

### L2w — Deployed woven stretto

One line per stretto the weave's search DEPLOYED, in bar order, written by
`driver_weave._weave_body_substituting` once the weave has assembled the body -- NOT after
`Planner.plan`, since only the search knows whether a planned stretto deployed or was substituted
by a plain statement on its planned lead (which writes no line). Only the woven path writes it.
`<lead>` and `<follower>` are the parts that sounded the subject (`weave_deployed.DeployedStretto`),
the pair the mix then reads as `EntrySpec.sounding_parts`. `<delay>` is the follower's offset in
WHOLE NOTES, printed as a bare fraction (`1/2` = a half note later).

```
L2w Stretto bar <bar>: the subject sounded in v<lead> and, <delay> later, in v<follower>
```

(Added 2026-09-30 at the parts core's WS, `nvoice_parts.md` S10.6 items 150-151.)

### L3 — Render dispatch

One line per section, written by `Renderer.render` after each section
is dispatched and its notes are returned. Shows note count per voice.

```
L3 Entry   bar <bar> -> <n_v0> notes v0 | <n_v1> notes v1
L3 Episode bars <start>-<end> -> <n_v0> notes v0 | <n_v1> notes v1
L3 Cadence bar <bar> -> <n_v0> notes v0 | <n_v1> notes v1
L3 Total: <total_notes> notes
```

`L3 Total` is written after all sections have been dispatched.

### L4 — Fault summary

Written once after counterpoint checking completes (or after
`validate_render` if no separate checker exists).

```
Faults: <n>
  <bar>.<beat>: <category> -- <message>
  ...
```

Zero faults:
```
Faults: 0
```

---

## Class: `PipelineTracer`

### `PipelineTracer.__init__(self) -> None`

### `PipelineTracer.start`

```python
def start(
    self,
    genre: str,
    affect: str,
    key: str,
    output_dir: Path | None = None,
    trace_name: str | None = None,
) -> None:
```

Resets the internal buffer and records the header line. If
`trace_name` is provided, uses it for the filename; otherwise
`f"{genre}_{key}"`.

### `PipelineTracer.trace_plan`

```python
def trace_plan(
    self,
    plan: FormalPlan,
    affect: str,
    tempo: int,
) -> None:
```

Writes L1 and L2 lines.

### `PipelineTracer.trace_render_span`

```python
def trace_render_span(
    self,
    spec: EntrySpec | EpisodeSpec | CadenceSpec,
    notes: list[Note],
    plan: FormalPlan,
) -> None:
```

Writes one L3 line for the section. Counts notes per voice. Derives
the bar range from `spec` and `plan.bar_length`.

### `PipelineTracer.trace_render_total`

```python
def trace_render_total(self, total_notes: int) -> None:
```

Writes the `L3 Total` line.

### `PipelineTracer.trace_faults`

```python
def trace_faults(self, faults: list[Fault]) -> None:
```

Writes the L4 fault block.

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

Returns accumulated trace text. Used by tests.

### `PipelineTracer.write`

```python
def write(self, output_dir: Path | None = None) -> Path | None:
```

Writes the buffer to `output_dir / f"{self._name}.trace"`. Returns
the path written, or `None` if `TRACE_ENABLED` is `False` or
`output_dir` is `None`.

### `PipelineTracer.clear`

```python
def clear(self) -> None:
```

Discards the buffer.

---

## Module-level API

```python
TRACE_ENABLED: bool = False

def set_trace_enabled(enabled: bool) -> None:
    """Turn tracing on or off globally."""

def get_tracer() -> PipelineTracer:
    """Return the global tracer instance, creating it if needed."""

def reset_tracer() -> PipelineTracer:
    """Discard the current tracer and return a fresh one."""
```

---

## Integration points

| Caller | Call | When |
|---|---|---|
| Entry point (`main.py`) | `set_trace_enabled(True)` then `get_tracer().start(...)` | Before `Planner.plan` |
| `planner.py` | `get_tracer().trace_plan(plan, affect, tempo)` | After `plan()` returns |
| `renderer.py` | `get_tracer().trace_render_span(spec, notes, plan)` | After each section renders |
| `renderer.py` | `get_tracer().trace_render_total(len(all_notes))` | After all sections |
| Counterpoint checker (roadmap) | `get_tracer().trace_faults(faults)` | After fault collection |
| Entry point | `get_tracer().write(output_dir)` | After all rendering |

---

## Tests

### `test_trace_disabled_by_default`
Assert `TRACE_ENABLED == False` at import time.

### `test_set_trace_enabled`
Call `set_trace_enabled(True)`; assert `TRACE_ENABLED == True`.
Reset after test.

### `test_write_returns_none_when_disabled`
With `TRACE_ENABLED=False`, call `tracer.write(tmp_path)`;
assert return value is `None` and no file is created.

### `test_trace_plan_l1_line`
Enable tracing; call `start` then `trace_plan(plan, "Freudigkeit", 120)`;
assert `get_output()` contains `"L1 Plan:"`.

### `test_trace_plan_l2_entry_line`
Assert `get_output()` contains `"L2 Entry"`.

### `test_trace_plan_l2_episode_line`
Assert `get_output()` contains `"L2 Episode"`.

### `test_trace_faults_zero`
Call `trace_faults([])`; assert output contains `"Faults: 0"`.

### `test_trace_faults_nonzero`
Call `trace_faults([Fault(bar=3, beat=1.0, category="parallel_fifth", message="G/D to A/E")])`;
assert output contains `"parallel_fifth"` and `"3.1"`.

### `test_write_creates_file`
Enable tracing; run `start`, `trace_plan`, `write(tmp_path)`;
assert a `.trace` file exists in `tmp_path`.

### `test_reset_tracer_clears_buffer`
Accumulate some lines; call `reset_tracer()`; assert
`get_tracer().get_output() == ""`.

### `test_get_tracer_singleton`
Assert `get_tracer() is get_tracer()`.
