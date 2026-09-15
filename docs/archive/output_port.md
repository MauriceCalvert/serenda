# Spec: output_port.py (ARCHIVED 2026-09-15, operator ruling)

> **MODULE ABSENT (corrected 2026-09-15).** No `src/output_port.py` exists and no commit ever
> added one; nothing in `src/`, `tools/` or `tests/` names `OutputPort` or a format registry.
> The output boundary is built instead as injected `typing.Protocol` ports in
> `src/exordium/exordium_buildmid.py` ("Phase 2 shell port, kind 4 / A008"): `MidiWriter`
> (production `REAL_MID_WRITER`) and `NoteWriter` (production `NOTE_WRITER`), passed as
> keyword parameters of `driver.compose`, with in-memory doubles in
> `src/common/testing/fakes.py`. MusicXML is written by `output.musicxml_writer.write_musicxml`,
> called from `output.engrave.engrave_score`, which `src/driver_outputs.py` calls directly.
> Kept for history.

**Responsibility:** Define the abstract output interface (A006). The
domain layer calls this module; it never imports `midi_writer`,
`note_writer`, or `musicxml_writer` directly. `output_port.py`
dispatches to the registered implementation. Adding a new output format
means registering a new implementation, not touching the domain.

**File:** `src/output_port.py`

---

## Design

`OutputPort` is an abstract base class with a single method. The module
holds a registry mapping format strings to `OutputPort` subclasses, and
a top-level `write` function that looks up the format and delegates.

Registered implementations at module load time:
- `"midi"` → `MidiOutputPort` (wraps `midi_writer.write_midi`)
- `"note"` → `NoteOutputPort` (wraps `note_writer.write_note`)
- `"musicxml"` → `MusicXmlOutputPort` (wraps `musicxml_writer.write_musicxml`)

---

## Class: `OutputPort` (abstract)

```python
from abc import ABC, abstractmethod
```

### `OutputPort.write(self, notes: list[Note], plan: FormalPlan, path: Path, scoring: Scoring, tempo: int) -> None`

Abstract. Write `notes` to `path` in the format this implementation
handles. `plan` provides metadata (bar_length, genre, entries, etc.)
needed by non-MIDI writers; MIDI writers ignore it. Raises `ValueError`
for empty `notes`. Raises `FileNotFoundError` if the parent directory
of `path` does not exist.

---

## Class: `MidiOutputPort(OutputPort)`

Concrete implementation. Delegates to
`midi_writer.write_midi(notes, scoring, tempo, path)`.
Ignores `plan`. No logic of its own.

---

## Class: `NoteOutputPort(OutputPort)`

Concrete implementation. Delegates to
`note_writer.write_note(notes, plan, path)`.
Ignores `scoring` and `tempo`. No logic of its own.

---

## Class: `MusicXmlOutputPort(OutputPort)`

Concrete implementation. Delegates to
`musicxml_writer.write_musicxml(notes, plan, path)`.
Ignores `scoring` and `tempo`. No logic of its own.

---

## Module-level registry and `write` function

```python
_REGISTRY: dict[str, OutputPort] = {}

def register(format_name: str, port: OutputPort) -> None:
    """Register an OutputPort implementation for format_name."""

def write(
    notes: list[Note],
    plan: FormalPlan,
    path: Path,
    scoring: Scoring,
    tempo: int,
    format_name: str = "midi",
) -> None:
    """Write notes to path using the registered port for format_name."""
```

`write` asserts `format_name in _REGISTRY` before dispatching.

At module load time, all three implementations are registered:

```python
register("midi",     MidiOutputPort())
register("note",     NoteOutputPort())
register("musicxml", MusicXmlOutputPort())
```

---

## Tests

### `test_write_dispatches_to_midi`
Assert that calling `output_port.write(…, format_name="midi")` produces
a file at the given path.

### `test_write_dispatches_to_note`
Assert that calling `output_port.write(…, format_name="note")` produces
a `.note` file at the given path.

### `test_write_dispatches_to_musicxml`
Assert that calling `output_port.write(…, format_name="musicxml")`
produces a `.musicxml` file at the given path.

### `test_write_unknown_format_raises`
Assert `output_port.write(…, format_name="unknown")` raises
`AssertionError`.

### `test_register_and_write_custom_format`
Register a stub `OutputPort` that records its arguments. Assert
`output_port.write(…, format_name="stub")` invokes the stub's `write`
method with the correct arguments including `plan`.
