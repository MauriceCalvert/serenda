# vendor / barok / datalayer

The vendored **corpus data layer** — a lightweight object mapping over a corpus SQLite DB, from
the inherited *barok* codebase.

- `db.py`, `basemodel.py`, `dynamicquery.py`, `dotdict.py` — the connection, the model base,
  the query builder and the attribute-access dict everything is returned in.
- `piece.py`, `track.py`, `note.py`, `chord.py` — the musical entities.
- `composer.py`, `instrument.py`, `meta.py` — the catalogue and header tables.
- `piececrosstab.py` — cross-tabulated piece views.

This maps the **legacy** schema (`tPiece` / `tTrack` / `tNote` / `tMeta`). The canonical Bach
corpus deliberately has no `vPiece` view, so a stale reader fails loudly instead of misjoining
ids — read that DB with the harness's own canonical reader, not this.

## Outputs

None — a read library.
