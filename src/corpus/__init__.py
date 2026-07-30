"""Corpus substrate: the DB builders, the gesture-vocabulary miner, and the
canonical-corpus pipeline.

UPSTREAM of composition (A009): this package produces the corpus DBs under
<repo>/corpus/, the .note samples and the mined vocab/*.yaml that the engine
consumes. Nothing in the engine may import it -- only analysis/ may.
"""
