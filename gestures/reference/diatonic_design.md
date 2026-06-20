# Barok 2.0 - High-Level Design Document

**Version:** 2.0  
**Date:** November 2025  
**Status:** Design Phase

---

## 1. Project Goal

Build a hierarchical music generation system that composes baroque-style music by:
1. Learning **structural patterns** (when to introduce vs. repeat musical motifs)
2. Using **diatonic representation** (scale degrees in key context, not chromatic intervals)
3. Generating **coherent compositions** with recognizable repetition and variation

**Success Criteria:**
- Generated music shows clear AABBA-type structure (not random wandering)
- Patterns repeat 5-10 times on average (not unique every time)
- Music stays in key (no chromatic drift accumulating accidentals)
- Training pointer accuracy >85% (model learns to repeat patterns)

---

## 2. Previous Work Analysis

### 2.1 What We Built (source/composite)

**Pointer-based architecture:**
- Structure generator predicts operations (NEW/REPEAT/END) + pointers to previous patterns
- Pattern extraction via SIATEC (geometric) + Sequitur (hierarchical)
- Training on 405 Haydn pieces

**What worked:**
- SIATEC+Sequitur algorithms extract patterns correctly
- Pointer network architecture conceptually sound
- Training loop, early stopping, metrics tracking all functional

**What failed:**
- Chromatic intervals caused vocabulary explosion (31k→2k patterns, still too many)
- 79% train pointer accuracy, but generation showed 70% NEW operations (no repetition)
- Chromatic drift after 20 patterns (pitch wanders, accumulates accidentals)
- Model learned dataset statistics but not musical structure

### 2.2 Root Cause

**Chromatic representation fundamentally wrong for baroque music.**

Problem: "C→D→E in C major" vs "D→E→F# in D major" = different chromatic patterns `[+2,+2]` vs `[+2,+2]`, but musically identical (major scale ascent).

With 500 chromatic patterns across 12 keys, each pattern seen only 5 times in training. Not enough repetition for model to learn "repeat this pattern."

Solution: Diatonic representation. "Scale ascent" pattern `[+1,+1]` identical in all keys, seen 60 times, model learns to repeat it.

### 2.3 Reusable Components

**Keep (proven algorithms):**
- SIATEC pattern extraction (`source/composite/siatec.py`)
- Sequitur grammar induction (`source/composite/sequitur.py`)
- Transformer-based structure model architecture
- Training infrastructure (optimizer, scheduler, early stopping)
- Pointer network attention mechanism

**Discard (fundamentally flawed):**
- All chromatic interval representation
- VQ-VAE melody model (obsolete with explicit diatonic patterns)
- Dataset with 31k→2k patterns (vocabulary still too large)
- Current pattern descriptors (computed from chromatic intervals)

---

## 3. Architecture

### 3.1 System Layers (Strict Acyclic Dependencies)

```
┌────────────────────────────────────┐
│      generation/                   │  Orchestrator (uses all below)
│  composer.py: end-to-end pipeline  │
└──────────┬─────────────────────────┘
           │
    ┌──────┴──────┐
    ▼             ▼
┌─────────┐  ┌──────────┐
│structure│  │realization│           Separate concerns
│ (what)  │  │  (how)    │
└────┬────┘  └─────┬─────┘
     │             │
     └──────┬──────┘
            ▼
    ┌──────────────┐
    │  analysis/   │                 Pattern extraction
    │  extractor   │
    └──────┬───────┘
           │
    ┌──────┴──────┐
    ▼             ▼
┌────────┐  ┌──────────┐
│ core/  │  │  data/   │             Foundation (no deps)
│Key,Pat │  │ MIDI I/O │
└────────┘  └──────────┘
```

**Dependency Rules:**
- Lower layers NEVER import higher layers
- Each layer has single, well-defined responsibility
- Interfaces defined in `__init__.py`, implementation private

**Module Structure:**
```
barok/
├── core/          # Key, DiatonicPattern, Note (immutable value objects)
├── data/          # CorpusDatabase, MIDI I/O, Piece
├── analysis/      # PatternExtractor, SIATEC, Sequitur, Vocabulary
├── structure/     # StructureModel, Dataset, Trainer, Generator
├── realization/   # DiatonicRealizer (pattern+key → notes)
├── generation/    # Composer (end-to-end: structure → realization → MIDI)
├── training/      # TrainerBase, Metrics, Callbacks (infrastructure)
└── utils/         # Progress bars, plotting (pure utilities)
```

### 3.2 Why This Architecture?

**Modularity enables:**
- Test structure learning without worrying about note realization
- Swap realization strategies (simple→rule-based→neural)
- Reuse structure model for different instruments/styles
- Unit test each layer independently

**Acyclic dependencies ensure:**
- No circular imports
- Clear build order (core→data→analysis→structure→realization→generation)
- Easy to reason about data flow

---

## 4. Processing Flow

### 4.1 Training Pipeline

```
MIDI Files (405 Haydn pieces)
    ↓
[Data Layer] Load pieces, detect keys
    ↓
Pieces with key context
    ↓
[Analysis Layer] Extract patterns
    ├─ SIATEC: find repeated chromatic fragments
    ├─ Sequitur: discover hierarchical structure
    └─ Convert: chromatic → diatonic (using piece key)
    ↓
Raw diatonic patterns (100k occurrences)
    ↓
[Analysis Layer] Build vocabulary
    ├─ Deduplicate by signature
    ├─ Filter: ≥20 occurrences, ≥3 pieces
    └─ Top 500 by frequency × piece_diversity
    ↓
PatternVocabulary (500 patterns)
    ↓
[Structure Layer] Create training dataset
    ├─ For each piece: pattern sequence → operations/pointers
    ├─ Operations: NEW (introduce), REPEAT (reuse), END
    └─ Pointers: index of previous occurrence (for REPEAT)
    ↓
StructuralDataset (365 train, 40 val sequences)
    ↓
[Structure Layer] Train model
    └─ Transformer predicts: operation + pointer
    ↓
Trained StructureModel
```

### 4.2 Generation Pipeline

```
Generation Request (target_length=64 patterns)
    ↓
[Structure Layer] Generate abstract structure
    └─ Autoregressively predict: operations + pointers
    ↓
Abstract sequence: [(NEW,-1), (REPEAT,0), (NEW,-1), (REPEAT,2), (REPEAT,1), (END,-1)]
                   Meaning:    [A,       A,          B,         B,          A,          END]
    ↓
[Structure Layer] Resolve to pattern IDs
    └─ NEW → sample from vocabulary (weighted by frequency)
    └─ REPEAT → use pattern_id from pointed position
    ↓
Pattern ID sequence: [42, 42, 103, 103, 42]
                     (pattern 42 appears 3x, pattern 103 appears 2x)
    ↓
[Realization Layer] Realize each pattern as notes
    ├─ Select starting pitch (within comfortable range)
    ├─ Choose target key (e.g., C major)
    └─ For each pattern: apply scale degree intervals in key
    ↓
Note sequences
    ↓
[Realization Layer] Connect patterns smoothly
    └─ Adjust starting pitch of each pattern for voice leading
    ↓
Final note sequence
    ↓
[Data Layer] Write MIDI
    ↓
Generated composition.mid
```

---

## 5. Core Data Structures

### 5.1 Key (core/key.py)

```python
class Key:
    tonic: int          # 0-11 (C=0)
    mode: Mode          # MAJOR or MINOR
    
    def pitch_to_scale_degree(pitch: int) -> Tuple[int, int]  # (degree 1-7, offset -1/0/+1)
    def scale_degree_to_pitch(degree: int, offset: int, octave: int) -> int

def detect_key(pitches: List[int]) -> Key  # Krumhansl-Schmuckler algorithm
```

**Example:**
```
Key = C major
pitch=60 (C)  → (degree=1, offset=0)  # Tonic, natural
pitch=62 (D)  → (degree=2, offset=0)  # Supertonic, natural
pitch=63 (Eb) → (degree=3, offset=-1) # Mediant, flatted
```

### 5.2 DiatonicPattern (core/pattern.py)

```python
@dataclass(frozen=True)
class DiatonicPattern:
    intervals: Tuple[int, ...]    # Scale degree intervals: +1=step up, -1=step down
    durations: Tuple[float, ...]  # Quarter notes per note
    
    # Note: n intervals = n+1 notes, so len(durations) = len(intervals) + 1

@dataclass
class PatternOccurrence:
    piece_id: int
    position: int     # Note index in piece
    key: Key          # Key context for this occurrence

@dataclass
class CatalogPattern:
    pattern: DiatonicPattern
    pattern_id: int
    occurrences: List[PatternOccurrence]
```

**Example Data Flow:**

```
Chromatic in Haydn piece #42 (C major):
  Notes: C(0.5) D(0.5) E(0.5) D(0.5)
  Pitches: [60, 62, 64, 62]
  
Convert to diatonic:
  Scale degrees: [1, 2, 3, 2]
  Intervals: [+1, +1, -1]          # 1→2, 2→3, 3→2
  Durations: [0.5, 0.5, 0.5, 0.5]
  
DiatonicPattern([+1, +1, -1], [0.5, 0.5, 0.5, 0.5])

Same pattern in piece #87 (D major):
  Notes: D(0.5) E(0.5) F#(0.5) E(0.5)
  Pitches: [62, 64, 66, 64]
  Scale degrees: [1, 2, 3, 2]
  Intervals: [+1, +1, -1]          # IDENTICAL!
  
Both occurrences → same pattern in vocabulary
```

### 5.3 PatternVocabulary (analysis/vocabulary.py)

```python
class PatternVocabulary:
    patterns: List[CatalogPattern]       # Indexed by pattern_id
    pattern_to_id: Dict[str, int]        # signature → pattern_id
    
    def add_patterns(patterns_with_occurrences)
    def get_pattern(pattern_id: int) -> CatalogPattern
    def find_pattern_id(pattern: DiatonicPattern) -> int
```

**Example:**
```
Vocabulary (size=500):
  pattern_id=0: DiatonicPattern([+1, +1, -1], [0.5]*4)  # 150 occurrences, 42 pieces
  pattern_id=1: DiatonicPattern([-1, -1, -1], [0.25]*4) # 87 occurrences, 31 pieces
  ...
  pattern_id=499: DiatonicPattern([+2, -1], [1.0, 0.5, 0.5]) # 22 occurrences, 5 pieces
```

### 5.4 Structure Representation (structure/model.py)

```python
class Operation(Enum):
    NEW = 0      # Introduce new pattern
    REPEAT = 1   # Repeat previous pattern
    END = 2      # End sequence

# Training example:
piece → pattern sequence: [A, A, B, A, B, B, C]
      → operations:       [NEW, REPEAT, NEW, REPEAT, REPEAT, REPEAT, NEW]
      → pointers:         [-1,  0,      -1,  0,      2,      4,      -1]
                          # REPEAT at pos 1 points to pos 0 (pattern A)
                          # REPEAT at pos 3 points to pos 0 (pattern A again)
                          # REPEAT at pos 4 points to pos 2 (pattern B)
                          # REPEAT at pos 5 points to pos 4 (pattern B again)
```

### 5.5 Complete Data Flow Example

```
[INPUT] Haydn String Quartet Op.1 No.1, 1st movement (piece_id=42)
  
[DATA] Load from database:
  Notes: [C5(0.5), D5(0.5), E5(1.0), D5(0.5), C5(0.5), C5(1.0), ...]
  Key: C major (auto-detected)

[ANALYSIS] Extract patterns:
  Fragment 1 (positions 0-3): C→D→E→D
    Scale degrees: [1,2,3,2]
    Intervals: [+1,+1,-1]
    Durations: [0.5,0.5,1.0,0.5]
    → DiatonicPattern([+1,+1,-1], [0.5,0.5,1.0,0.5])
  
  Fragment 2 (positions 4-5): D→C→C
    Scale degrees: [2,1,1]
    Intervals: [-1,0]
    Durations: [0.5,0.5,1.0]
    → DiatonicPattern([-1,0], [0.5,0.5,1.0])
  
  Fragment 1 repeated at positions 10-13: C→D→E→D (same pattern!)

[ANALYSIS] Build vocabulary:
  After processing all 405 pieces:
    Pattern #42: DiatonicPattern([+1,+1,-1], [0.5,0.5,1.0,0.5])
      Occurrences: 143 total, 38 pieces
    Pattern #103: DiatonicPattern([-1,0], [0.5,0.5,1.0])
      Occurrences: 67 total, 22 pieces

[STRUCTURE] Create training sequence for piece 42:
  Patterns found: [#42, #103, #42, ...]
  Operations: [NEW, NEW, REPEAT, ...]
  Pointers: [-1, -1, 0, ...]  # Position 2 repeats position 0

[STRUCTURE] Train model on all pieces:
  Input: pattern descriptors (12-dim) + positional features (3-dim)
  Output: operation logits (3-dim) + pointer scores (variable length)
  Loss: cross_entropy(operations) + cross_entropy(pointers for REPEAT ops)

[GENERATION] Generate new piece:
  Step 0: Model predicts NEW → sample pattern #42 from vocabulary
  Step 1: Model predicts REPEAT, pointer=0 → reuse pattern #42
  Step 2: Model predicts NEW → sample pattern #103
  Step 3: Model predicts REPEAT, pointer=2 → reuse pattern #103
  
  Abstract structure: [#42, #42, #103, #103]

[REALIZATION] Convert to notes:
  Key: C major, start_pitch: C5 (60)
  
  Pattern #42 at pos 0: [+1,+1,-1] with durations [0.5,0.5,1.0,0.5]
    Start: C5 (degree=1)
    Apply intervals in C major: 1→2→3→2
    Notes: C5(0.5), D5(0.5), E5(1.0), D5(0.5)
  
  Pattern #42 at pos 1: (same pattern, same key)
    Start: D5 (voice leading from previous phrase end)
    Apply intervals: D5→E5→F5→E5
  
  Pattern #103 at pos 2: [-1,0] with durations [0.5,0.5,1.0]
    Start: E5
    Apply intervals: E5→D5→D5

[OUTPUT] MIDI file:
  Notes: [C5(0.5), D5(0.5), E5(1.0), D5(0.5), D5(0.5), E5(0.5), ...]
```

---

## 6. Design Rationale

### 6.1 Why Diatonic Representation?

**Problem with chromatic:**
- 500 patterns × 12 keys = 6000 effective patterns
- Each seen ~5 times in training → insufficient for learning
- Chromatic drift: pitch wanders outside tonal center

**Solution with diatonic:**
- 500 patterns work in ALL keys (transposition invariance)
- Each seen ~60 times in training (12× more data per pattern)
- Stays in key by construction (scale degrees wrap at octave)

**Trade-off accepted:** Lose chromatic passing tones (~5% of baroque music). But 95% diatonic coverage with learnable structure beats 100% chromatic coverage with unlearnable chaos.

### 6.2 Why Separate Structure and Realization?

**Hierarchical composition is how music works:**
- Structural level: "I'll repeat this motif in the dominant, then introduce new material"
- Note level: "The motif is C-E-G with quarter-note rhythm"

**Benefits:**
- Test structure learning independently (mock realization)
- Swap realizers (deterministic → rule-based → neural)
- Reuse structure model (baroque→classical→romantic just needs different realizer)
- Debug easily (is problem in structure prediction or note realization?)

### 6.3 Why 500 Patterns, Not 2000?

**Training analysis showed:**
- 2000 patterns: NEW=25%, REPEAT=75%, pointer_accuracy=79%, but generation=70% NEW
- Model learning dataset statistics, not musical structure
- 21% pointer errors compound exponentially over 64 steps

**With 500 patterns:**
- Each pattern seen 4× more often (80 vs 20 occurrences)
- Fewer distractors during NEW operation (500-way vs 2000-way classification)
- Expected: NEW=15%, REPEAT=85%, pointer_accuracy=90%+

**Risk:** Lower coverage (25% vs 32% of corpus notes matched). Mitigation: Acceptable if structure is learnable.

### 6.4 Why Pointer Network Over Sequence Labeling?

**Alternative considered:** Label each pattern occurrence with pattern_id, train sequence labeler.

**Rejected because:**
- Doesn't capture repetition structure (which previous occurrence to repeat)
- Can't generalize to new pattern combinations
- Requires seeing exact pattern sequences in training

**Pointer network:**
- Learns "this pattern is similar to that previous one, repeat it"
- Generalizes to novel pattern orderings
- Explicitly models repetition structure (pointer attention over history)

---

## 7. Testing Strategy

### 7.1 Unit Test Coverage Requirements

**Target: 90%+ line coverage, 100% of public APIs**

**Layer-by-layer testing:**

**core/ (Foundation - 100% coverage required):**
- `test_key.py`: All 24 keys, pitch↔scale_degree roundtrips, edge cases (pitch=0,127)
- `test_pattern.py`: Valid/invalid patterns, signature uniqueness, transposition
- `test_note.py`: Valid ranges, transposition, edge cases

**data/ (I/O - 95% coverage):**
- `test_database.py`: Load pieces, filter by composer/length, key detection
- `test_midi_io.py`: Read/write roundtrips, malformed MIDI handling
- Mock database for fast tests (don't hit real DB)

**analysis/ (Complex logic - 85% coverage):**
- `test_extractor.py`: End-to-end on synthetic pieces, known patterns extracted
- `test_siatec.py`: Known repeated fragments found
- `test_sequitur.py`: Grammar correctness on simple sequences
- `test_vocabulary.py`: Deduplication, filtering, statistics

**structure/ (ML model - 80% coverage):**
- `test_model.py`: Forward pass shapes, loss computation, edge cases (empty sequence)
- `test_dataset.py`: Correct operations/pointers generated from pattern sequences
- `test_generator.py`: Generates valid structures (no invalid pointers)
- Mock vocabulary for deterministic tests

**realization/ (Deterministic - 95% coverage):**
- `test_realizer.py`: Pattern→notes in all keys, voice leading, pitch range constraints

**generation/ (Integration - 70% coverage):**
- `test_composer.py`: End-to-end on mock components, valid MIDI output

### 7.2 Integration Tests

**Critical paths:**
1. **Training pipeline:** corpus → vocabulary → dataset → trained model
   - Use small corpus (10 pieces)
   - Verify vocabulary size, dataset sequences
   - Train for 5 epochs, check loss decreases

2. **Generation pipeline:** model → structure → realization → MIDI
   - Use pre-trained model
   - Generate 10 pieces
   - Verify MIDI parseable, notes in valid range, no crashes

3. **Roundtrip:** Extract patterns from generated pieces
   - Generate piece
   - Re-extract patterns
   - Verify some patterns match vocabulary

### 7.3 Test Data Strategy

**Synthetic data for unit tests:**
- `fixtures/synthetic_piece.py`: Programmatically create pieces with known patterns
- Example: Piece with pattern [A,A,B,A,B,B] embedded at known positions

**Mini-corpus for integration:**
- `fixtures/mini_corpus/`: 10 hand-selected Haydn pieces (diverse, clean)
- Pre-computed expected vocabulary (stored as JSON for validation)

**Full corpus for validation:**
- Run on real 405-piece Haydn corpus
- Compare metrics to baseline (current system)

### 7.4 Property-Based Testing (Hypothesis)

**Use for complex invariants:**

```python
@given(st.integers(min_value=0, max_value=127))
def test_pitch_to_scale_degree_roundtrip(pitch):
    key = Key(0, Mode.MAJOR)
    degree, offset = key.pitch_to_scale_degree(pitch)
    octave = pitch // 12
    reconstructed = key.scale_degree_to_pitch(degree, offset, octave)
    assert reconstructed == pitch

@given(st.lists(st.integers(min_value=-7, max_value=7), min_size=1, max_size=20))
def test_pattern_intervals_valid(intervals):
    durations = [0.5] * (len(intervals) + 1)
    pattern = DiatonicPattern(tuple(intervals), tuple(durations))
    assert pattern.length == len(intervals) + 1
```

---

## 8. Implementation Plan

### Phase 1: Foundation (Week 1, Days 1-7)

**Goal:** Rock-solid base with 100% test coverage

**Days 1-2: Core layer**
- Implement `Key`, `Mode`, `detect_key()` with full validation
- Write 50+ unit tests (all edge cases, all 24 keys)
- Implement `DiatonicPattern`, `Note` with immutability guarantees

**Days 3-4: Data layer**
- Implement `CorpusDatabase` (read-only interface to existing DB)
- Implement MIDI I/O (use mido library, handle edge cases)
- Test on real Haydn corpus (verify can load all 405 pieces)

**Days 5-7: Analysis layer foundation**
- Port SIATEC from `source/composite/siatec.py` (already working)
- Port Sequitur from `source/composite/sequitur.py` (already working)
- Write clean interfaces, add tests
- Implement `PatternVocabulary` with serialization

**Deliverable:** Passing test suite (90%+ coverage), can load corpus and detect keys

### Phase 2: Pattern Extraction (Week 2, Days 8-14)

**Goal:** Build diatonic vocabulary from corpus

**Days 8-10: Diatonic conversion**
- Implement `PatternExtractor._extract_chromatic_patterns_from_piece()`
- Implement `PatternExtractor._convert_to_diatonic()` with key context
- Test on synthetic pieces with known patterns

**Days 11-12: Vocabulary building**
- Implement `_deduplicate_patterns()` by signature
- Implement `_filter_patterns()` (≥20 occurrences, ≥3 pieces, top 500)
- Run on full corpus, verify vocabulary statistics

**Days 13-14: Validation and caching**
- Implement vocabulary caching (pickle)
- Generate vocabulary statistics report
- Validate: 500 patterns, 60+ avg occurrences, 10+ avg pieces per pattern

**Deliverable:** PatternVocabulary with 500 diatonic patterns from Haydn corpus

### Phase 3: Structure Model (Week 3, Days 15-21)

**Goal:** Train neural model to predict operations/pointers

**Days 15-16: Dataset preparation**
- Implement `StructuralDataset` (converts pattern sequences → operations/pointers)
- Implement pattern descriptor computation (diatonic stats: mean interval, rhythm entropy, etc.)
- Test on small corpus, verify data shapes

**Days 17-19: Model architecture**
- Port transformer + pointer network from `source/composite/structure_generator.py`
- Clean up: remove chromatic baggage, add type hints
- Implement forward pass with assertions

**Days 20-21: Training**
- Implement training loop (reuse `source/composite/trainer.py` structure)
- Train on full corpus (365 train, 40 val)
- Target metrics: op_accuracy>95%, pointer_accuracy>85%, val loss converges

**Deliverable:** Trained structure model achieving >85% pointer accuracy

### Phase 4: Generation (Week 4, Days 22-28)

**Goal:** End-to-end composition pipeline

**Days 22-23: Structure generation**
- Implement `StructureGenerator.generate()` (operations + pointers only)
- Add diagnostics (operation counts, pattern reuse statistics)
- Test: generates valid sequences, REPEAT>80%, patterns reused 5-10 times

**Days 24-25: Realization**
- Implement `DiatonicRealizer.realize()` (pattern + key → notes)
- Implement voice leading (smooth pitch transitions between patterns)
- Test: all patterns realizable in all keys, no MIDI pitch overflow

**Days 26-27: End-to-end pipeline**
- Implement `Composer.compose()` (structure → patterns → notes → MIDI)
- Generate 20 test pieces
- Listen to results, debug issues

**Day 28: Validation**
- Compare to old system (structure quality, note quality, listener test)
- Generate training diagnostics report
- Document remaining issues

**Deliverable:** Working system generating baroque-style MIDI files

### Phase 5: Refinement (Week 5, optional)

**Days 29-35: Improvements based on Phase 4 results**
- Tune vocabulary filtering (if patterns too generic/specific)
- Tune generation temperature (if too repetitive/chaotic)
- Add variation to realization (ornaments, dynamics)
- Improve voice leading
- Bug fixes

---

## 9. What Could Go Wrong (WCGW) & Mitigation

### 9.1 Vocabulary Quality

**Risk:** 500 patterns too generic (e.g., all scales) or too specific (never repeat in generation)

**Symptoms:** 
- Generation uses only 50 patterns repeatedly → too generic
- Generation never repeats patterns → too specific

**Mitigation:**
- Monitor vocabulary statistics: length distribution, piece diversity
- If too generic: increase min_pattern_length from 4→6
- If too specific: decrease min_occurrences from 20→10, increase max patterns 500→1000
- Inspect top 50 patterns manually, ensure musical variety

### 9.2 Key Detection Failures

**Risk:** Krumhansl-Schmuckler misdetects keys (especially for short or chromatic pieces)

**Symptoms:** Patterns have wrong intervals, training loss doesn't decrease

**Mitigation:**
- Validate detected keys: print key for each piece, spot-check against scores
- Filter out ambiguous detections (correlation < 0.7)
- Manual key annotation for problem pieces
- Alternative: use key signatures from MIDI files (if available)

### 9.3 Structure Model Doesn't Learn

**Risk:** Even with diatonic, pointer accuracy stagnates <80%

**Symptoms:** Training loss plateaus, pointer accuracy <80%, generation shows no repetition

**Root causes:**
- Vocabulary still too large (500→300 patterns)
- Patterns too similar (hard to distinguish)
- Dataset too small (405 pieces insufficient)

**Mitigation:**
- Aggressive vocabulary filtering: top 300 by frequency
- Data augmentation: transpose all pieces to all 12 keys (405→4860 pieces)
- Add pattern similarity features to descriptors
- Increase model capacity (deeper transformer)

### 9.4 Chromatic Drift Still Occurs

**Risk:** Diatonic patterns drift due to rounding errors or octave issues

**Symptoms:** Generated notes drift out of comfortable range after 50 patterns

**Mitigation:**
- Clamp pitch range: if pitch <48 or >84, transpose up/down octave
- Realization layer tracks cumulative pitch, applies corrections
- Add "return to tonic" heuristic every 8 patterns

### 9.5 Generated Music Sounds Mechanical

**Risk:** Technically correct but musically boring (robotic rhythm, no dynamics)

**Symptoms:** Listener test: "sounds like MIDI from 1995"

**Mitigation:**
- Add variation to realization: 
  - Randomize note start times (±10ms swing)
  - Vary velocity (55-75, with phrase shaping)
  - Add occasional ornaments (grace notes, trills)
- Not in scope for v2.0, but document for v2.1

### 9.6 Implementation Takes Longer Than 4 Weeks

**Risk:** Debugging, refactoring, testing consume more time

**Mitigation:**
- **Must-have for v2.0:** Phases 1-4 (foundation, extraction, training, generation)
- **Nice-to-have:** Variation, ornaments, dynamics (defer to v2.1)
- **Checkpoints:** End of each phase, decide continue vs. pivot
- **Fallback:** If Phase 3 fails (model won't train), revert to deterministic structure generation (hand-crafted AABBA forms)

### 9.7 Python Package Structure Issues

**Risk:** Import problems, cyclic dependencies, deployment headaches

**Mitigation:**
- Use `pyproject.toml` with proper package metadata
- Install in editable mode: `pip install -e .`
- Enforce acyclic deps with `import-linter` in CI
- Test imports in isolation: `python -c "from barok.core import Key"`

### 9.8 Test Coverage Illusion

**Risk:** High line coverage but low assertion quality (tests pass but don't validate)

**Mitigation:**
- Code review: every test must have `assert` statements
- Mutation testing: use `mutmut` to verify tests catch bugs
- Property-based testing for complex invariants
- Integration tests catch what unit tests miss

---

## 10. Code Quality Requirements

**Non-negotiable standards:**

### 10.1 Type Safety
- Every function signature fully type-hinted
- Use `mypy --strict` to enforce
- No `Any` types except for serialization/deserialization

### 10.2 Validation
- Every data class with `__post_init__` validation
- Fail fast: raise `ValueError`/`TypeError` immediately on invalid input
- No silent failures or default fallbacks

### 10.3 Immutability
- Data classes marked `frozen=True` where possible
- Core types (Key, Pattern, Note) immutable
- Mutable types (Vocabulary, Dataset) encapsulated with clear mutation points

### 10.4 Documentation
- Docstrings for all public APIs (Google style)
- Type hints serve as inline documentation
- Complex algorithms: 2-3 sentence explanation + reference paper
- No docstrings for private methods (code should be self-explanatory)

### 10.5 Testing
- Every module has corresponding `test_*.py`
- Test file structure mirrors source structure
- Use pytest fixtures for shared test data
- Use parametrize for exhaustive case coverage

### 10.6 Naming
- Classes: `PascalCase` (Pattern, KeyDetector)
- Functions/methods: `snake_case` (detect_key, compute_loss)
- Constants: `UPPER_SNAKE_CASE` (DEFAULT_PATTERN_LENGTH)
- Private: prefix `_` (\_extract_fragment)

### 10.7 Module Size
- Target: 200-400 lines per module
- If >500 lines, split into submodules
- Each module has single, clear responsibility

### 10.8 Dependency Injection
- Pass dependencies explicitly (no hidden global state)
- Example: `PatternExtractor(config)` not `PatternExtractor()` reading global config
- Enables mocking for tests

### 10.9 Error Handling
- Raise specific exceptions (`ValueError`, not `Exception`)
- Include context in error messages
- Let exceptions propagate (don't catch unless handling)

### 10.10 Logging
- Use Python `logging` module
- INFO for progress, DEBUG for diagnostics
- No `print()` in library code (only in CLI tools)

---

## 11. Success Metrics

### 11.1 Quantitative (Required)

**Training:**
- Pointer accuracy >85% (train), >80% (validation)
- Operation accuracy >95%
- Training completes in <6 hours on GPU

**Generation:**
- NEW operations <20% (most operations are REPEAT)
- Patterns repeat 5-10 times on average
- Max pattern reuse >20 (some patterns very frequent)
- Generated MIDI parseable by all standard tools

**Coverage:**
- Test coverage >85% overall, >95% for core/data
- All public APIs tested
- No crashes on 405-piece corpus

### 11.2 Qualitative (Desired)

**Listening test:**
- 5 human listeners (including you)
- Generate 10 pieces
- Rate 1-5: coherence, repetition, musicality
- Target: avg >3.0 (acceptable), >4.0 (good)

**Comparison:**
- Side-by-side with old system (source/composite)
- Metrics: operation distribution, reuse statistics, subjective quality
- Goal: clear improvement on repetition metrics

**Code quality:**
- New developer can understand architecture in <2 hours
- Adding new pattern descriptor takes <1 hour
- No "WTF/minute" reactions during code review

---

## 12. Out of Scope (Deferred to v2.1+)

**Not implementing in v2.0:**
- Multi-voice/polyphony (only melody line)
- Key modulation during generation (single key per piece)
- Tempo/rubato (fixed tempo)
- Dynamics/articulation (fixed velocity)
- Multiple composers (Haydn only)
- Real-time generation (batch mode only)
- Web interface (CLI only)
- Model interpretability (black box acceptable)

**Rationale:** Focus on core structural learning problem. Bells and whistles later.

---

## 13. Decision Log

**Key architectural decisions with rationale:**

| Decision | Alternatives Considered | Rationale |
|----------|------------------------|-----------|
| Diatonic representation | Chromatic intervals, absolute pitches | Transposition invariance, vocabulary compression |
| Separate structure/realization | End-to-end note generation | Modularity, testability, reusability |
| 500 patterns max | 1000, 2000, unlimited | Balance coverage vs. learnability |
| Pointer network | Sequence labeling, VAE | Explicit repetition modeling |
| Transformer architecture | RNN, Mamba | Proven, debuggable, good attention |
| SIATEC+Sequitur | Suffix trees, neural extraction | Already working, geometric+hierarchical |
| 405-piece corpus | Expand to Bach/Mozart | Clean dataset, single style |
| PyTorch | TensorFlow, JAX | Your existing codebase |

---

## 14. Next Steps

1. **Review this design** (you)
2. **Approve/revise** (30 min discussion)
3. **Begin Phase 1** (Day 1: implement core/key.py with tests)
4. **Daily standups** (5 min: progress, blockers, next)
5. **Weekly reviews** (end of each phase: metrics, pivot decisions)

**First code to write:**
```python
# barok/core/key.py
from enum import Enum
from dataclasses import dataclass
from typing import Tuple, List

class Mode(Enum):
    MAJOR = "major"
    MINOR = "minor"

@dataclass(frozen=True)
class Key:
    tonic: int  # 0-11
    mode: Mode
    
    def __post_init__(self):
        if not 0 <= self.tonic <= 11:
            raise ValueError(f"tonic must be 0-11, got {self.tonic}")
    
    def scale_degrees(self) -> Tuple[int, ...]:
        """Return semitone offsets for each scale degree."""
        ...
    
    def pitch_to_scale_degree(self, pitch: int) -> Tuple[int, int]:
        """Convert MIDI pitch to (degree 1-7, offset -1/0/+1)."""
        ...

def detect_key(pitches: List[int]) -> Key:
    """Detect key using Krumhansl-Schmuckler algorithm."""
    ...
```

---

**Document Status:** Design complete, ready for implementation approval.

**Estimated effort:** 4 weeks (160 hours) for working v2.0 system.

**Risk level:** Medium (architectural improvements proven, implementation is systematic).
