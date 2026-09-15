# Spec: utils.py (ARCHIVED 2026-09-15, operator ruling)

> **NOT BUILT (verified 2026-09-15).** No `src/utils.py` has ever been committed, and no
> `def debugging` or `sys.gettrace` call exists in any `.py` file. The consumer named below is
> gone too: no live `write_note` (`src/exordium/exordium_buildmid.py:343`,
> `src/midi/subject_writer_midi.py:75`) takes an `extended` parameter. Nothing replaced it. Kept
> for history.

**Responsibility:** Shared cross-cutting utilities with no musical content
and no dependency on any other sérenda module. Pure helpers used by more
than one module.

**File:** `src/utils.py`

---

## Functions

### `debugging() -> bool`

Returns `True` if a debugger is currently attached to this Python
process, `False` otherwise.

Implementation: `sys.gettrace() is not None`. CPython sets the trace
function when pdb, PyCharm, VS Code, or any other debugger attaches;
it is `None` in normal execution.

This function has no side effects and may be called at any time,
including at module initialisation. It is not cached — each call
reflects the current state of the trace function.

Used by `note_writer.write_note` to determine the default value of the
`extended` parameter when the caller does not supply one.

---

## Tests

### `test_debugging_returns_bool`
Assert `isinstance(debugging(), bool)`.

### `test_debugging_false_in_plain_test`
Assert `debugging() is False` when the test is run without a debugger
(i.e. `pytest` from the command line). This test must be skipped or
xfail-marked when run inside a debugging session.
