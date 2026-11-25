# intrada

The rule slice of the consort intrada, read by the `phrase_exchange` Form (`docs/Tier3_Design/intrada/_readme.md`).
Authored from seven Posch intradas (*Musicalische Tafelfreudt*, 1621) and one Schein intrada (*Banchetto musicale*,
1617), read note by note, with the corpus's courantes and canzonas as comparative evidence. Every record states a
`source`: its basis (`sources`, `corpus` or `ruling`) and its witnesses. The loader is
`src/composition_model/phrase_exchange_rules.py`, and `tests/phrase_exchange_rules_test.py` holds the fixtures it
refuses.

- `rhythm.yaml` — the unit (a semiquaver), the window (a half bar) and the cells: each one window's rhythm and the
  diatonic step into each note.
- `phrases.yaml` — the four calls and the phrase kinds. Each kind is one row per window (carrier, cells, the other
  recorders, the viol, a clausula degree) with its alternative progressions.
- `form.yaml` — the strain plans per home mode, where each strain closes, the major final third and the related keys
  a phrase may move to.
- `departures.yaml` — the planned departures from the sources' norms, their strengths and the count alternatives a
  seed draws from.
