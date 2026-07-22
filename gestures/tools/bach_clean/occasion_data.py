"""Occasion vocabulary + mapping tables for the clean corpus (data, spec S3).

The clean-corpus occasion vocabulary is the composer's ``data/genres/*.yaml`` stem set
UNION this module's ``EXTRA`` -- analysis-corpus occasions (chorale, canon, variation,
duetto, the tempo-marking movements, cantata movement types) that legitimately name
period 2-4-voice Bach but are not *composition* genres, so they do not belong in
``data/genres`` (which drives the generator). Operator ruling 2026-07-22: extend the
occasion set so the chorale-prelude / tempo-movement repertoire gets a ``name``.

``TITLE_MAP`` maps a *filename* keyword to an occasion (movement-level; drives the
title-count split oracle). ``CAT_TITLE_MAP`` maps a *catalogue Title* prefix to an
occasion (work-level fallback for hymn-named chorales etc., which carry no genre word
in the filename). Both are pure data; the operator may veto any row.
"""
from __future__ import annotations

# filename keyword (lowercased) -> occasion stem.
TITLE_MAP: dict[str, str] = {
    "praeludium": "prelude", "praeambulum": "prelude", "prelude": "prelude",
    "fughetta": "fughetta", "fugue": "fugue", "fuga": "fugue",
    "contrapunctus": "fugue", "invention": "invention", "sinfonia": "invention",
    "fantasia": "fantasia", "fantasie": "fantasia", "fantasy": "fantasia",
    "toccata": "toccata", "ricercar": "ricercar", "canzona": "canzona",
    "capriccio": "capriccio", "chaconne": "chaconne", "ciaccona": "chaconne",
    "passacaglia": "passacaglia", "overture": "overture", "ouverture": "overture",
    "rondeau": "rondeau", "allemande": "allemande", "courante": "courante",
    "corrente": "courante", "sarabande": "sarabande", "gigue": "gigue",
    "giga": "gigue", "gavotte": "gavotte", "bourree": "bourree", "menuet": "minuet",
    "minuet": "minuet", "passepied": "passepied", "loure": "loure",
    "rigaudon": "rigaudon", "hornpipe": "hornpipe", "polonaise": "polonaise",
    "pastorale": "pastorale", "musette": "musette", "entree": "entree",
    "arioso": "arioso", "aria": "aria", "air": "aria", "siciliano": "siciliano",
    "sicilienne": "sicilienne", "canon": "canon", "variatio": "variation",
    "duetto": "duetto", "duet": "duetto",
    # tempo-marking movements (concerto / sonata / suite): each its own occasion so
    # movements of one work stay name-distinct (spec S6 uniqueness).
    "prestissimo": "prestissimo", "allegretto": "allegretto", "allegro": "allegro",
    "adagio": "adagio", "andante": "andante", "larghetto": "larghetto",
    "largo": "largo", "presto": "presto", "vivace": "vivace", "grave": "grave",
    "moderato": "moderato", "affettuoso": "affettuoso",
    # cantata movement types that survive the 2-4-track filter.
    "recitative": "recitative", "chorus": "chorus", "choral": "chorale",
    "chorale": "chorale", "sinfonie": "sinfonia_mvt",
}

# container words (lowercased) -> occasion, checked ONLY as a fallback when the
# filename carries no movement-title keyword (operator ruling 2026-07-22: keep an
# un-splittable multi-movement suite/sonata whole, occasion=suite). Kept OUT of the
# split scan so a movement file ("French Suite ... - Allemande") splits on the dance,
# not on "suite".
CONTAINER_MAP: dict[str, str] = {
    "partita": "partite", "suite": "suite", "sonata": "sonata",
    "concerto": "concerto", "ouverture": "suite", "overture": "suite",
}

# catalogue-Title prefix (lowercased) -> occasion (work-level fallback).
CAT_TITLE_MAP: dict[str, str] = {
    "chorale setting": "chorale", "chorale prelude": "chorale",
    "duet ": "duetto", "goldberg variations": "variation",
}

# occasions this module contributes beyond data/genres (for the known-set union).
EXTRA: frozenset[str] = (frozenset(TITLE_MAP.values()) | frozenset(CAT_TITLE_MAP.values())
                         | frozenset(CONTAINER_MAP.values()))
