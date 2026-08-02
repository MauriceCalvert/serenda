"""Constants shared across canonical-corpus phases (L002: minimal scope by reach).

Only values used by TWO OR MORE phase modules live here; a single-module constant is
module-private in its module. Loader-only judgement constants (percussion channel,
the absurdity pitch window) live in midi_load/note_pairing.py.

The rosters below are each rendered into a CHECK constraint by canonical_schema AND
consulted by the pass that writes the column, so a value the DDL forbids cannot be
written and a value a writer invents cannot pass the DDL.
"""
from __future__ import annotations

# Junk budget: a movement is junk when junk_notes / notes exceeds this. NOT the
# duration-doubt budget, which is also 2% -- a doubtful duration is a real note read
# imperfectly; junk is a note that should not exist.
JUNK_MAX = 0.02

# The duration-doubt budget (operator ruling D10). This corpus WRITES its IOI durations
# above the budget and flags them `durationDoubt = 1` rather than withholding them:
# refusal would delete the measurement, and "clean is a named selection, not a smaller
# copy" makes the strict reading a query (vNoteStrict), not the only thing on disk. The
# budget therefore governs visibility: certify names every movement above it and the
# strict views withhold exactly those durations.
DURATION_DOUBT_MAX = 0.02

# Why a LOADED file yielded no tFile row. The refusal is RECORDED rather than logged:
# a report that lives in a log line stops existing when the build ends, and certify
# gates presence exactly as it gates the exclusion roster.
FILE_UNIDENTIFIED = "unidentified"   # no catalogue work matches the filename
FILE_MULTI_WORK = "multi_work"       # resolves to several works; E4 refuses it
FILE_UNPOSITIONED = "unpositioned"   # states a SUB-movement letter (POP D3 residue)
FILE_REJECTS = (FILE_UNIDENTIFIED, FILE_MULTI_WORK, FILE_UNPOSITIONED)

# The collection a file belongs to. Selection's `named_source` rule keys on it: the
# descriptive file carries the human title, the bwv-style sibling is a bare catalogue
# dump of the same music.
FILE_SOURCE_BWV = "bwv"              # bwv0846_01.mid
FILE_SOURCE_NAMED = "named"          # 'Well_tempered Clavier ... BWV877 - 1.Prelude.mid'
FILE_SOURCES = (FILE_SOURCE_BWV, FILE_SOURCE_NAMED)

# Where a movement's ORDINAL came from -- its position in the work (E2). #0217 was an
# ordinal nobody could audit; recording the witness makes a wrong one one file's
# error, findable by query.
ORDINAL_AUTHORITIES = ("filename", "track_name", "midi_marker", "catalogue", "single")

# The one authority that ATTESTS NOTHING. `single` means "no source stated a position,
# and this file yielded one movement, so it is movement 1" -- true of a work with one
# movement and of a WHOLE-WORK file the markers could not split, and those are not the
# same claim. It is why a `single` ordinal may not reach the catalogue (file_plan), and
# -- finding 0239 -- why it may not win a selection against a sibling that states one:
# a file holding a whole prelude AND fugue was preferred as the work's "prelude".
UNATTESTED_ORDINAL = "single"

# Work genres that name the WORK rather than any one movement's form. Here, beside
# UNATTESTED_ORDINAL and for the identical reason: TWO phases now ask the question --
# `file_plan` (load) when a lone unattested movement inherits its work's genre (#0252
# rule 2), and `interpret_occasion` (interpret) when a movement's form falls through to
# the work's. A copy in each is a second source of truth, and the load-side one writes
# `tMovement.genre`, the ADDRESSABLE column, so it is the copy that would go wrong.
#
# `concerto` and `variation` joined the set at #0261: a movement of a concerto is an
# Allegro and a movement of a variation set is one variation, so neither IS the work's
# genre. They were reachable only through `occasion`, which has no consumer, until rule 2
# made this set decide an addressable column.
WORK_CONTAINERS = frozenset({"suite", "partita", "sonata", "cantata", "mass", "passion",
                             "oratorio", "magnificat", "motet", "trio", "song",
                             "concerto", "variation"})

# A genre naming TWO forms names the work: 'prelude-and-fugue' is a container exactly as
# 'suite' is. Matched STRUCTURALLY rather than enumerated (#0261) -- `tWork.genre` holds
# NINE such pairs today and the finding that named them listed seven, which is the whole
# argument against an enumeration. A hyphen alone is not the signal: a 'chorale-prelude'
# names ONE form and must still propagate, so the connective is matched, not the
# punctuation.
COMPOUND_CONNECTIVE = "-and-"


def is_work_container(work_genre: str) -> bool:
    """True where the genre names the WORK rather than one movement's own form."""
    genre = work_genre.lower()
    if COMPOUND_CONNECTIVE in genre:
        return True
    return genre in WORK_CONTAINERS

# Where a movement's TITLE came from, in the order E15 ranks the sources: the catalogue
# first, then the MIDI track name (it states its own BWV and ordinal, so it can be
# audited), then the filename -- last because it is the only source that makes no
# checkable claim about what it names. `none` is a real answer.
TITLE_AUTHORITIES = ("catalogue", "track_name", "filename", "none")

# Where a movement's METRE came from (E13). The catalogue wins where it speaks; the
# MIDI fills the rest; `none` where neither does -- an unknown metre is a better answer
# than a wrong one.
METRE_AUTHORITIES = ("catalogue", "midi", "none")

# Where a movement's KEY came from (finding 0241), ranked as METRE_AUTHORITIES ranks the
# metre's, and for the same reason. `midi` is the WEAK reading and is named so on every
# row that carries it: the key-signature byte is a signature rather than a key (E-flat
# major and C minor are both "3 flats"), and a file that states none yields the zero-
# accidental default, so `C` may mean "C major" or "nobody said". Before this existed,
# 40% of the single-movement works whose catalogue key is one clean major/minor key
# carried a movement key that CONTRADICTED it.
KEY_AUTHORITY_CATALOGUE = "catalogue"
KEY_AUTHORITY_MIDI = "midi"
KEY_AUTHORITY_NONE = "none"
KEY_AUTHORITIES = (KEY_AUTHORITY_CATALOGUE, KEY_AUTHORITY_MIDI, KEY_AUTHORITY_NONE)

# Why one movement of a (work, ordinal) set is the preferred reading (E14). Ordered as
# selection applies them; `path_order` writes its own reason rather than borrowing
# `quantise_quality`, which would claim quality decided a tie quality did not break.
PREFERENCE_REASONS = ("operator", "only_file", "stated_ordinal", "substantial",
                      "quantise_quality", "named_source", "path_order")

# IDENTITY BEFORE QUALITY, second half (#0253/#0254). `stated_ordinal` asks whether a
# candidate's POSITION was stated; this asks whether the candidate is the movement's
# music at all. A window holding a tenth of what a sibling holds at the same (work,
# ordinal) is a FRAGMENT, not a rival reading, and `quantise_quality` cannot see that --
# a five-note marker window quantises perfectly, which is how BWV 995's "Prelude" came to
# be five notes and the Goldberg's Aria thirty-two notes of a canon from another work.
#
# ONE ORDER OF MAGNITUDE, which is #0254's own criterion, and the boundary is measured
# rather than chosen: over the 505 multi-candidate sets of the 2026-08-02 corpus, this
# floor moves 11 sets and every one is a defect named in #0253 or #0254 (BWV 988 x5,
# 995 x2, 248 x2, 1079, 596). The nearest LEGITIMATE case is BWV 813's Allemande, whose
# two encodings differ 2.01x because one writes its repeat out -- a factor of five clear
# of the floor. A 25% floor swallows it, and SPEC section 14 forbids exactly that: a
# written-out repeat must not read as a different movement.
#
# This is a THRESHOLD, not an order. "Longer is better" is what section 14 refuses; "a
# tenth of the music is not the same music" is a statement about identity, and it is
# projected as a boolean for the same reason `ordinal_stated` is.
SUBSTANTIAL_SHARE_MIN = 0.10

# The certify gate's floor for the same property, and it is DELIBERATELY not the same
# number. Certify asks a weaker question -- may a preferred movement hold under this
# share of a REJECTED sibling's notes? -- and the answer must stay true where
# `stated_ordinal` legitimately prefers a small candidate: a per-movement file's 416-note
# Allemande beating a 9,065-note whole-suite file (BWV 815/1, 4.6%) is the #0239 fix
# working, not a fault. Measured: at 1% exactly BWV 995/1 and /2 violate it and nothing
# else does, which is what the finding states.
PREFERRED_SHARE_MIN = 0.01

# The two recognition grids per whole note: coarse = 2^8*3*5 (binary to 1/256 +
# triplets + quintuplets), fine adds one factor of 2 and of 3 (nested triplets). An
# onset tick fits grid G iff onset_tick * (G/4) % ppq == 0.
GRID_COARSE = 3840
GRID_FINE = 23040

# A time signature whose numerator is 1 is an ANACRUSIS MARKER, not a metre. Measured
# over the corpus: of the 285 numerator-1 events that have a successor, 269 (94.4%) are
# followed by a real metre exactly one such bar later -- the sequencer wrote the pickup
# as its own short bar and then restored the metre. The events are given data and are
# read faithfully; what may not happen is a movement taking one as its metre, which
# would serve an Allemande in 1/16. tMovement.time_num CHECKs it and certify gates it.
METRE_MIN_NUMERATOR = 2
