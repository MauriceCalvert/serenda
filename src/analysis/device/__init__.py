"""The device analyser (the grammar decompiler): Part 1 DECORATE
(`device_probe`), the deterministic DETECT of catalogued vocabulary (`detect`),
Part 3 RELATIONS (`device_relations`, `device_relations_cli`), per-type grammar
emission (`extract_type_grammars`), figure-realization recipe mining (`recipes`),
and the round-trip acceptance gate (`device_recover`). Its discovery input is a
CALLER-NAMED discovery-schema JSON plus a decorated `.txt` set (`discovery_io`):
the committed `analysis/discovery/<workset>/` trees were deleted with the corpus
rebuild, because their piece ids addressed the retired `bach.db`.
"""
