# Result: Add pitch_reversal transform

## Code Changes

### transform.py
- Added `pitch_reversal` case to `apply_transform`: reverses degree sequence, keeps durations unchanged.
- Updated assert message to include `pitch_reversal`.

### cells.py
- Added `"pitch_reversal"` to `EPISODE_CELL_TRANSFORMS`: now `("inversion", "pitch_reversal")`.

### tests/sg_transform_test.py
- Added `check_pitch_reversal`: degrees reversed, durations unchanged.

### tests/sg_cells_compat_test.py
- Added `check_cell_extraction_has_pitch_reversal`: at least one extracted cell has the transform.

## Verification
Pipeline produces 233-294 cells (up from 158-198), more episode block variety.
