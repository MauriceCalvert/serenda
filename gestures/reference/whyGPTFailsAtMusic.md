# Why GPT Fails at Baroque Music (and What Would Work)

## Summary

GPT-style transformers cannot learn musical repetition because next-token prediction is the wrong objective. Musical repetition requires *referential copying* ("repeat what happened at position X"), not *statistical prediction* ("what typically follows Y"). The solution is hierarchical generation: a grammar-based structure planner that explicitly represents repetition, with neural networks only handling local surface realisation.

---

## Part 1: The Problem

### 1.1 What GPT Learns vs What Music Needs

**Text patterns GPT learns well:**
- Distributional: "If (x) {" → next token is likely code
- Stylistic: formal opening → expect formal closing
- Local coherence: character mentioned → pronouns follow

These are *statistical* patterns: "what typically follows X?"

**Musical repetition requires:**
- Positional memory: "What happened at position Y?"
- Structural decision: "Now do it again"
- Controlled variation: "With these modifications"

That's *referential* copying, not statistical prediction.

### 1.2 The Training Signal Problem

The training signal — next-token cross-entropy loss — doesn't distinguish:
- "Good because it's the right style"
- "Good because it's the same as bar 1"

Both produce low loss if the note is plausible. The model has no incentive to learn *literal* repetition over *stylistically similar* continuation.

### 1.3 Attention Can Copy, But Won't

Transformer attention *can* theoretically copy from earlier positions. But:
- Training signal is weak (just one correct token among many plausible)
- No explicit "this is a repeat" supervision
- Musical repetition is often inexact (transposed, embellished)
- The model must learn that "similar but different" is the goal

### 1.4 Analogy to Text

GPT can write *in the style of* a paragraph, but struggles to write "repeat paragraph 1 verbatim here". Same problem.

Music is unusual: literal large-scale repetition is the norm. Language doesn't work that way. Code has functions (named repetition), but calling a function is explicit syntax, not implicit pattern continuation.

---

## Part 2: Failed Approach (source/composer/)

### 2.1 What Was Built

The `D:\projects\Barok\barok\source\composer\` codebase tried sophisticated solutions:

**Infrastructure:**
- Multi-field embeddings (pitch, duration, clock separate)
- RoPE positional encoding for length extrapolation
- Hierarchical attention biasing (heads specialise on different temporal ranges)
- Sequitur fragment discovery (`sequitursynth.py`, `fragmentlabels.py`)
- Fragment consistency loss (`fragmentloss.py`)

**The fragment system:**
```python
# fragmentlabels.py - extracts repeated patterns
def extract_fragments(tones: List[ToneBase]) -> List[FragmentInfo]:
    grammar: Grammar = parse(sequence)  # Sequitur
    # ... find repeated patterns, return with occurrences

# fragmentloss.py - auxiliary loss
def fragment_consistency_loss(embeddings, fragment_ids):
    # Tokens from same fragment should have similar embeddings
    # Computes mean pairwise L2 distance within fragments
```

### 2.2 Why It Failed

The fragment knowledge feeds the wrong stage:

```
fragment_consistency_loss: "learn that these tokens go together"
                    ↓
             GPT weights (internal representation)
                    ↓  
       next_token_prediction: "what note comes next?"
```

The model might *recognise* "I'm in fragment X" but has no mechanism to *decide* "repeat fragment X here" or *execute* "emit the notes of fragment X".

**The fundamental mistake:** Fragment as auxiliary loss, not as output target.

| What was built | What's needed |
|----------------|---------------|
| Fragment as auxiliary loss | Fragment as **output target** |
| "These tokens are similar" | "Now emit fragment #3" |
| Pattern recognition | Pattern **execution** |

### 2.3 Results

From `_readme.txt`:
- Various architectures tried (4-16 layers, 2-4 heads, different embeddings)
- Best accuracy ~77% (next-token prediction)
- No evidence of learned repetition structure
- Output sounds "plausible" but not "structured"

---

## Part 3: The Solution — Grammar + NN Hybrid

### 3.1 Core Insight

**Don't predict notes. Predict compression instructions.**

If the output representation explicitly encodes "repeat fragment X with transform T", repetition becomes trivial — it's in the representation, not learned in the weights.

### 3.2 Three-Component Architecture

```
┌─────────────────────────────────────────────────────┐
│  1. Structure Planner (Grammar Sampler)              │
│  - Sample derivation tree from P(tree | style)       │
│  - Bind variables (motifs instantiated once, reused) │
│  - Explicit back-references for repetition           │
└──────────────────────┬──────────────────────────────┘
                       │ Derivation tree + constraints
                       ▼
┌─────────────────────────────────────────────────────┐
│  2. Repetition Manager                               │
│  - Tracks: "section A = bars 1-8", "motif X = ..."  │
│  - Resolves: "bar 17 = copy A, transpose +5"        │
│  - Explicit pointers, not statistical               │
└──────────────────────┬──────────────────────────────┘
                       │ Skeleton with bound patterns
                       ▼
┌─────────────────────────────────────────────────────┐
│  3. Neural Realiser (local)                          │
│  - Fills details given skeleton + constraints        │
│  - Local, stylistic — no long-range memory needed   │
│  - Could be NN, constraint solver, or random walk   │
└─────────────────────────────────────────────────────┘
```

### 3.3 Grammar Formalism

Not context-free — need variables for repetition. Attribute grammar with back-references:

```
Piece → Intro Section[A] Section[B] Section[A'] Coda

Section[X] → Phrase[X.1] Phrase[X.2] Cadence[X.cad]
           | Phrase[X.1] Phrase[X.1'] Cadence[X.cad]    # parallel period

Section[A'] → Transform(Section[A], {key: I, variation: embellished})

Phrase[P] → Motif[P.m] Continuation Cadence[P.cad]
          | Motif[P.m] Sequence(Motif[P.m], -2) Cadence[P.cad]

Sequence(M, interval) → M Transform(M, {transpose: interval}) 
                          Transform(M, {transpose: 2*interval})
```

**Key features:**
- **Variables** [X], [A], [P.m] — bind to generated content
- **Back-references** — Section[A'] references Section[A]
- **Transforms** — transposition, embellishment as grammar operations
- **Hierarchical** — sections contain phrases contain motifs

### 3.4 What the Grammar Produces

Not notes — a **derivation tree** with bound variables:

```
Piece
├── Section[A] key=I
│   ├── Phrase[A.1] cadence=HC
│   │   ├── Motif[m1] = [0,+2,+2,-1,-2] rhythm=[.25,.25,.25,.25,.5]
│   │   └── Continuation
│   └── Phrase[A.2] cadence=PAC
│       ├── Motif[m1]  ← same variable, repeated
│       └── Cadence
├── Section[B] key=V
│   └── ...
└── Section[A'] key=I
    └── Transform(Section[A], variation=embellished)  ← reference
```

The tree specifies *what* repeats and *where*, but leaves surface details unspecified.

### 3.5 Where the NN Fits

The grammar gives skeleton + constraints. NN realises to notes:

| Grammar provides | NN decides |
|------------------|------------|
| Motif intervals/rhythm | Exact pitches (octave, register) |
| "Embellished variant" | Which embellishments, where |
| Harmonic targets | Voice leading, passing tones |
| Phrase length | Note-level timing |
| Cadence type | Specific cadence formula |

**NN architecture options:**

1. **Conditional sequence model**: Given (motif, transform, context), generate notes
   - Context = surrounding harmony, preceding phrase ending, style
   - Small, local — doesn't need to learn repetition

2. **Tree-to-sequence decoder**: Encode derivation tree, decode to notes
   - Tree-LSTM or similar for structure encoding
   - Attention over tree nodes during decoding

3. **Constraint-satisfaction + learned scoring**: Generate candidates, NN scores them

---

## Part 4: Implementation with SIATEC + Sequitur

### 4.1 The Pipeline

```
Notes → SIATEC → Pattern inventory (motifs, phrases)
                        ↓
              Symbolise: replace pattern occurrences with tokens
                        ↓
Symbols → Sequitur → Hierarchical grammar
                        ↓
              Grammar + bound variables (patterns as terminals)
```

**SIATEC**: Finds *what* repeats (pattern discovery in pitch-time space)
**Sequitur**: Finds *how* they nest (grammar induction from sequences)

### 4.2 The Bridge Problem

SIATEC outputs geometric patterns (point-set translations). Sequitur expects symbol sequences.

**Steps:**
1. Filter SIATEC output — not all patterns are structurally meaningful
2. Rank by coverage, compression gain, musical salience
3. Replace occurrences with pattern IDs → symbol sequence
4. Run Sequitur on symbols

### 4.3 What You'd Get

```
S → A A'
A → m1 X m1 C
A' → m1 X' m1 C'
X → m2 m2↓2 m2↓4    # sequence (transposed)
```

Where m1, m2 are SIATEC-discovered patterns, and the grammar rules are Sequitur-induced.

### 4.4 Existing Code to Reuse

From `source/composer/`:
- `sequitursynth.py`: Already does Sequitur on note sequences
- `fragmentlabels.py`: Fragment extraction and occurrence tracking
- `vocabulary.py`: Multi-field token encoding
- Attention/transformer infrastructure (for realiser stage)

From `source/analysis/`:
- SIATEC implementation
- Pattern filtering and ranking

---

## Part 5: Concrete Next Steps

### 5.1 Phase 1: Grammar Induction Pipeline

1. **Run SIATEC on corpus**, filter to musically significant patterns
   - Minimum length (4+ notes)
   - Minimum occurrences (2+)
   - High compression contribution

2. **Symbolise**: Replace pattern occurrences with tokens
   - Handle overlapping patterns (priority by compression gain)
   - Mark transpositions as transform annotations

3. **Run Sequitur** on symbolised sequences
   - Extract hierarchical grammar rules
   - Compute rule frequencies across corpus

4. **Validate**: Do induced grammars match music theory expectations?
   - ABA forms should emerge
   - Sequence patterns should appear
   - Phrase-level groupings should align with cadences

### 5.2 Phase 2: Grammar-Based Generation

1. **Sample derivation trees** from learned grammar
   - Probabilistic: P(rule | parent, context)
   - Controllable: condition on style, length, form type

2. **Instantiate patterns** at leaves
   - Generate new motifs or select from library
   - Apply transforms (transposition, inversion, embellishment)

3. **Realise to notes**
   - Start simple: deterministic realisation
   - Later: learned realiser for stylistic variation

### 5.3 Phase 3: Neural Realiser

1. **Training data**: (derivation_subtree, constraint, notes) triples
   - Parse corpus to get derivations
   - Extract local contexts with their realisations

2. **Model**: Small transformer or RNN
   - Input: motif pattern + transform + harmonic context + register hint
   - Output: actual notes

3. **Training objective**: Reconstruction of corpus passages
   - Given true structure, can we recover the notes?

---

## Part 6: Why This Should Work

### 6.1 Repetition Is Explicit

Grammar variables handle it — NN never needs to learn "copy from position X". The variable binding is structural, not statistical.

### 6.2 Hierarchy Is Explicit

Tree structure, not flat sequence — NN sees local context, not 1000-token history. Each generation decision is local.

### 6.3 Learning Is Focused

- Structure learning: grammar induction (symbolic, interpretable)
- Style learning: neural realiser (small, local task)
- Neither needs to do both

### 6.4 Interpretable and Controllable

- Inspect derivation tree to understand form
- Change grammar rules to change structure  
- Change realiser to change surface style
- Explicit knobs, not opaque weights

### 6.5 Matches Musical Practice

Composers *do* think hierarchically:
- "A section, then B, then A again"
- "This motif, then sequence down by thirds"
- "Same phrase, but embellished this time"

The grammar makes this explicit. GPT buries it in weights.

---

## Part 7: Relation to FIGARO

FIGARO (the rule-based system in `source/figaro/`) is a hand-written instance of this architecture:

| Component | FIGARO | Proposed |
|-----------|--------|----------|
| Structure | SkeletonGenerator (rules) | Learned grammar |
| Repetition | Explicit motif inventory | Grammar variables |
| Realiser | MelodyGenerator (constrained walk) | Trained NN |

**Upgrade path:**
1. Keep FIGARO's structure, learn grammar weights from corpus
2. Replace MelodyGenerator with trained NN for surface
3. Keep explicit motif/repetition handling

This preserves what works (explicit structure) while adding what's missing (learned style).

---

## Appendix: Key Files in source/composer/

| File | Purpose | Reusable? |
|------|---------|-----------|
| `sequitursynth.py` | Sequitur grammar induction | Yes |
| `fragmentlabels.py` | Fragment extraction, occurrence tracking | Yes |
| `fragmentloss.py` | Auxiliary loss (wrong approach) | No |
| `biasing.py` | Hierarchical attention | Maybe (for realiser) |
| `gpt.py` | Multi-field transformer | Maybe (for realiser) |
| `vocabulary.py` | Token encoding | Yes |

---

## Appendix: Architecture Comparison

| Approach | Structure | Repetition | Surface | Proven? |
|----------|-----------|------------|---------|---------|
| Vanilla GPT | Implicit | Implicit (fails) | Learned | No |
| composer/ GPT | Implicit | Auxiliary loss (fails) | Learned | No |
| FIGARO | Hand-coded rules | Explicit motifs | Constrained walk | Yes |
| Grammar + NN | Learned grammar | Grammar variables | Learned | Proposed |
| Hierarchical VAE | Learned latent tree | Implicit (weak) | Decoder | Partial |
| Compression-driven | MDL/SIATEC | *Is* the representation | Decode grammar | Theoretical |

---

## References

- SIATEC: Meredith, D., Lemström, K., & Wiggins, G. A. (2002). Algorithms for discovering repeated patterns in multidimensional representations of polyphonic music.
- Sequitur: Nevill-Manning, C. G., & Witten, I. H. (1997). Identifying hierarchical structure in sequences.
- COSIATEC: Meredith, D. (2013). COSIATEC and SIATECCompress: Pattern discovery by geometric compression.