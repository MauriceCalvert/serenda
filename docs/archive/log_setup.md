# Spec: log_setup.py (ARCHIVED 2026-09-15, operator ruling)

> **NOT BUILT (verified 2026-09-15).** No `src/log_setup.py` has ever been committed and nothing
> centralises logging: entry points configure the root logger themselves with
> `logging.basicConfig` (e.g. `tools/compose.py:65`). The only `configure_logging` in the tree is
> the DCP sweep's own helper (`src/subject_generator/subject_dcp_pool.py:48`), not this API.
> L016, L017 and D003 still stand (`laws.md`); the "Brief fallback warning format (L021)" section
> below is obsolete, since L021 now forbids the fallback and requires a throw at source. Kept for
> history.

**Responsibility:** Configure the application-wide logger. Single point
of truth for log format, level, and handler (L017, D003). Every module
obtains its logger via `logging.getLogger(__name__)`; no module calls
`logging.basicConfig` directly.

**File:** `src/log_setup.py`

---

## Usage

Call `configure_logging()` once, at application entry point (e.g. the
top of `main.py` or the CLI wrapper), before any other module is
imported that uses logging.

Every module declares its logger at module level:

```python
import logging
logger = logging.getLogger(__name__)
```

No module calls `print()` (L016). No module calls `logging.basicConfig()`
or sets handlers on the root logger directly.

---

## Function: `configure_logging`

```python
def configure_logging(
    level: int = logging.INFO,
    stream: TextIO | None = None,
) -> None:
```

Configures the root logger with a single `StreamHandler` writing to
`stream` (defaults to `sys.stderr`).

Format:
```
%(asctime)s  %(levelname)-8s  %(name)s  %(message)s
```

Date format: `%H:%M:%S` (time only; sufficient for a single-session
tool).

Calling `configure_logging` more than once is safe: it clears existing
handlers on the root logger before adding the new one, so repeated calls
in tests do not accumulate handlers.

---

## Log levels — conventions

| Level    | When to use                                                  |
|----------|--------------------------------------------------------------|
| DEBUG    | Internal loop steps, per-note decisions, fallback attempts   |
| INFO     | Section boundaries, planner phase completions                |
| WARNING  | Brief fallback triggered (L021); recoverable musical limits  |
| ERROR    | Should not occur in normal operation; reserved for assertions that were caught in a known defensive spot |

No module uses `CRITICAL`. Fatal conditions raise exceptions, not log
entries.

---

## Brief fallback warning format (L021)

When a YAML/brief configuration makes something impossible, log at
WARNING with this exact structure so the trace is parseable without
source (D003):

```
BRIEF_FALLBACK  what_failed=<name>  why=<reason>  suggestion=<suggestion>
```

Example:
```
BRIEF_FALLBACK  what_failed=suspension  why=tension_0.3_below_threshold_0.4  suggestion=raise_tension_or_shorten_cadence
```

The tone is sarcastic but kind; see L021. The message is still
machine-readable — the sarcasm is in the `suggestion` field value, not
in the structure.

---

## Tests

### `test_configure_logging_sets_handler`
Call `configure_logging()`; assert `logging.getLogger().handlers` has
exactly one handler.

### `test_configure_logging_idempotent`
Call `configure_logging()` twice; assert handler count is still 1.

### `test_configure_logging_custom_level`
Call `configure_logging(level=logging.DEBUG)`; assert root logger level
is `DEBUG`.
