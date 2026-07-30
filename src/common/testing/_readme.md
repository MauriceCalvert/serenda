# common / testing

**Test doubles and fixture builders**, kept in the source tree so any layer's tests can build
a valid domain object without hand-assembling one.

- `dto_builders.py` — builders for the `common.domain` value contracts.
- `service_builders.py` — builders for the value contracts owned by higher layers.
- `fakes.py` — fakes for the shell / edge ports (file, render, MIDI IO).
- `service_fakes.py` — fakes for the service ports.

The fakes exist because the domain is a pure functional core and all IO lives at the edges:
a test substitutes an edge rather than touching the disk.

## Outputs

None — test support only.
