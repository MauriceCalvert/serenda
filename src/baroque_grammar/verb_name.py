"""The closed 14-verb vocabulary (doc SS1).

Every node in the grammar tree draws from exactly these verbs; no node ever
coins a new one (the closed-alphabet pillar). Partitioned by what they act on:

  MATERIAL {STATE, RESTATE, ANSWER, COMBINE, SPIN, GROUND} -- deploy the mined cell(s).
  FRAME    {TRANSIT, GATHER, CLOSE}                        -- the authored tonal skeleton.
  SURFACE  {INTENSIFY, SWAP, CONTRAST, BREATHE, LIQUIDATE} -- texture and time.

LIQUIDATE (identity-fragmenting run-up to a close) is the 14th verb -- it appears
in the ThroughComposed / SectionalToccata sentences and the step-9 Prelude verb
list; the doc SS1 partition table omitting it is a doc gap corrected here.
"""
from enum import Enum, auto


class Verb(Enum):
    STATE = auto()
    RESTATE = auto()
    ANSWER = auto()
    COMBINE = auto()
    SPIN = auto()
    GROUND = auto()
    TRANSIT = auto()
    GATHER = auto()
    CLOSE = auto()
    INTENSIFY = auto()
    SWAP = auto()
    CONTRAST = auto()
    BREATHE = auto()
    LIQUIDATE = auto()
