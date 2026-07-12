## 2026-07-12 (08:37) — bwv1054 key transposition: register-adaptation + publish (#0153)

#0153 (compass overflow) resolved WITHOUT expanding the compass (proven to
backfire -- peaks anchor to the ceiling): emit._seat_in_compass re-seats an
out-of-compass chord tone onto the nearest in-compass chord tone, and
root_pos(tie_high) stops the tutti head dropping a register in sharp keys. No key
crashes now; G byte-identical, E/F clean, A/D 1 minor parallel each, A playable.
C/Bb residual leaps left as follow-up. Published the G version as
009_Bach_ritornello_G_Major via publish.py: added an optional genre `title` (genre
YAML -> ResolvedBrief -> naming) so the bundle is named for composer+Form, not the
bwv1054 catalogue number, and bound `ensemble: harpsichord` so the genre is
publishable. Falsifiable tests in tests/ritornello_register_test.py + publisher_test.py.
