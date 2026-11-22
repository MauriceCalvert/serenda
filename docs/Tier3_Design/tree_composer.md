# Tree composer implementation design

## 1. Goal and boundary

Build an experimental composer alongside the existing compose pipeline. A genre
selects a data file containing authored productions, their musical conditions, and
seeded choices. The composer builds a tree of sections, phases and devices. It binds
the plan as a whole, then emits a piece deterministically. The acceptance question is
whether experts recognize the intended movement genre in the rendered pieces.

The corpus experiments provide witnesses and distributions. They expose several
prelude families and show that local devices occur in multiple genres. A corpus
classifier can help identify a missing relation. An implementation still needs
authored rules for how the relations form a movement and an independent listening
comparison. The first grammar should cover a small family of recognizable preludes.

This is a new file format and a new executable. The examples below are normative
for this proposed interface. Existing `data/genres/prelude.yaml` uses
`device_schedule` and exposes `standard` and `arch`. The experimental grammar
belongs in `data/tree_genres/prelude.yaml`. `figuration` and `chordal` are
proposed alternatives. A future `arch` branch can be callable by explicit name
during audition and can enter automatic selection after it earns approval.

The implementation follows the [causal layers](../Tier1_Normative/ontology.md),
the [composition hierarchy](../Tier1_Normative/vocabulary.md),
[planner authority](planner_authority.md), and the [plan/execute contract](plan_execute.md).
The [Bach prelude study](bach_prelude_grammar.md) supplies hypotheses about
figuration, role allocation, harmonic motion and closure. The
[corpus run](grammar_audit/genre_corpus_run.md) and
[catalogue reassessment](grammar_audit/genre_catalogue_reassessment.md) give
evidence and limitations. Bach's named movements and source attacks are available
to mining and validation. The composing process reads authored rules and
population summaries. It generates its own material.

## 2. Entry point and artifacts

The public entry point in `tools/compose_tree.py` calls this library function.

```python
def compose_tree(request: TreeRequest, grammar: GenreGrammar,
                 resources: ResourceStore) -> TreeComposition: ...
```

`TreeRequest` requires a genre, a seed, a home key, a formation and a consort.
It optionally carries a variant, a metre restriction, a tempo restriction and duration or bar bounds.
A named variant selects that production. A request for the genre alone lets the
seed select an automatic production. Every constraint supplied by the caller
intersects the corresponding authored domain before drawing. An empty intersection
is a diagnostic with the request field and the production's domain.

The proposed CLI invocation is shown below.

```powershell
.venv\Scripts\python.exe tools\compose_tree.py --genre prelude --variant figuration --seed 27 --key C --consort harpsichord --out output\tree-prelude-27
```

Resolve the formation through the consort adapter, or require it in library
callers that already have a formation. Use the same home-key syntax and part
indices as the existing compose entry point. Resolve the consort's known
instrument mappings to stable part identifiers. The new engine has its own
grammar loader and plan builder. The existing formation, spelling, note writing,
MIDI, engraving and piece checking are boundary adapters. The compiler and executor dispatch on validated operators. The genre name resolves a YAML file.

Write the requested artifacts atomically after their gates pass.

| Artifact | Contents |
| --- | --- |
| `plan.json` | Grammar version and hash, resource hashes, request, chosen production, expanded addresses, bound frames, harmonic map, material, references, planned supports and closure |
| `notes.note` and normal score or MIDI outputs | Exact symbolic realization, passed to the existing writers |
| `check.json` | The final checker report and diagnostics with plan addresses |

Plan inspection can stop before execution and write only the plan. Use a stable
encoding for exact times in JSON, as reduced strings such as `"3/8"`. Keys and
arrays with a defined order retain that order. Digest input resources before
compiling. Comparing plans by address should reveal the candidate sets and why a
choice was exposed or excluded.

## 3. Tree and references

The intermediate tree follows this ownership structure.

```text
Piece
  Section *
    Phase (exordium, body, conclusion)
      Device *
        Bar *
          Note *
```

A node names an owned interval and a musical function. A section is a rhetorical
unit. A phase names the exordium, body or conclusion of that section. A device
owns musical activity in a particular interval and part set. Its bars give time
anchors. Its notes come from the executor. A generated note has one attack owner.
The notation writer may represent continuation across a barline with ties.

The unbound tree includes schedule expressions inside a phase. They specify
placement of devices. `seq` and `par` denote ordering and concurrency. `choose`
and `repeat` introduce finite plan choices. They are expanded during binding and
leave trace records. The eventual ownership tree contains the musical nodes,
with separate edges recording parallel placement, material identity and
read-only context. A later device can refer to a material export of an earlier
device without owning it.

A repeated occurrence has a stable address made of the variant, section, phase,
schedule IDs, and repeat indices. Local IDs are unique across the variant before
expansion. Repetition appends an index to each copied node's address. Every
reference is resolved to a concrete producer address and a named output port
after expansion. A material reference must start after its source's first
statement starts. The source need only be available as planned material. This
permits imitation while the source is still sounding. A return that requires
the first statement to have finished declares that temporal relation explicitly.
Transform dependencies form a directed acyclic graph. Shares of a harmonic or
metric constraint are solved together as relations, so they can constrain an
earlier variable without creating a cycle of material computation.

### Time and ownership

Use exact whole-note fractions, with piece time starting at zero. A metrical
segment starts at a barline and gives a positive bar length from its numerator
and denominator. An interval is half-open. At the same time, an ending interval
therefore releases before the next one starts. A bar is one-based when shown to
a reader. An authored number of bars is converted through the bound metre map
at a barline. A fractional duration such as `"3/8"` is a literal time quantity.
A rhythm rule derives times from a subdivision or a table of durations with
time units. The compiler refuses time divided by note count, form timing by
percentage, or durations cast from dimensionless values.

Every selected logical part has either a device or explicit silence in each
elementary interval. A device names all parts it writes. Two overlapping writes
to one part are invalid. Simultaneous attacks in a polyphonic part belong to
one device. A note's lifetime normally ends within its owning device. A
continuation over a device seam requires an explicit hold-to or tie relation.
The binder assigns one attack ID to that event. Both devices record any interval
they occupy in the part ledger, and the executor emits the attack once. Encode silent intervals in the ledger before execution.

A `seq` has contiguous child intervals. A `par` has a required total length and
explicit branch offsets. Each child must fit. Earlier, later and interrupted
activity is expressed by a branch offset, a finite child duration or an explicit
rest. The union of the child intervals and declared rest branches must cover
the parent interval for each part owned by the `par`. Empty parallel branches
or negative offsets are errors. Notes carry onset, duration, pitch, part,
actuator, attack ID, owner address and optional tie anchor.

## 4. YAML grammar, version 1

The following mapping grammar gives the input schema. A name matches
`[a-z][a-z0-9_]*`. The real parser rejects duplicate map keys, unknown keys, YAML
tags and alias cycles. Indexes are zero-based. Exact time is an integer or a
quoted rational. A role is a name defined in the variant's formation map.
A caller can select a supported formation by its existing ID. A weight is a
positive integer. Maps marked `...` allow entries of the declared type only.

```text
GenreFile = {version: 1, genre: Name, limits: Limits,
             resources: Map[Name, Resource], variants: Map[Name, Variant]}
Limits    = {max_nodes: PositiveInt, max_steps: PositiveInt,
             max_domain: PositiveInt, max_states: PositiveInt,
             max_denominator: PositiveInt}
Resource  = {kind: ResourceKind, file: RelativePath, sha256: Hex64}
ResourceKind = motif_rules | harmonic_rules | role_rules | cadence_rules
Variant   = {automatic: Bool, weight: Weight,
             formations: Map[FormationId, Map[Role, PartId]],
             metres: [Weighted[Metre], ...], tempi: [Weighted[PositiveInt], ...],
             vars: Map[Name, Domain],
             sections: [Section, ...], constraints: [Predicate, ...]}
Weighted[T] = {value: T, weight: Weight}
Metre     = [Numerator, Denominator]
Domain    = {type: ScalarType, values: [Weighted[Scalar], ...]}
ScalarType = time | bar_count | count | ratio | semitones | degrees | key_area
Section   = {id: Name, phases: [Phase, Phase, Phase]}
Phase     = {id: Name, role: exordium | body | conclusion, schedule: Node}
Node      = Seq | Par | Choose | Repeat | Device | Rest
Seq       = {id: Name, seq: [Node, ...]}
Par       = {id: Name, par: {span: Expr, voices: [Role, ...],
                             branches: [Branch, ...]}}
Branch    = {at: Expr, node: Node}
Choose    = {id: Name, choose: {ports: Map[Name, Type],
                               options: [Option, ...]}}
Option    = {id: Name, weight: Weight, node: Node, export: Map[Name, Expr]}
Repeat    = {id: Name, repeat: {count: Expr, node: Node}}
Device    = {id: Name, device: {op: Operator, span: Expr,
                               voices: [Role, ...], args: Map[Name, Expr]}}
Rest      = {id: Name, rest: {span: Expr, voices: [Role, ...]}}
Expr      = Literal | {var: Name} | {resource: Name}
          | {ref: {node: Name, port: Name, index: [Index, ...]}}
          | {bars: Expr}
          | {add: [Expr, Expr]} | {sub: [Expr, Expr]}
          | {mul: [Expr, Expr]}
Index     = NonNegativeInt | last
Predicate = {eq: [Expr, Expr]} | {le: [Expr, Expr]}
          | {before: [NodeRef, NodeRef]} | {overlaps: [NodeRef, NodeRef]}
          | {same_anchor: [NodeRef, NodeRef]} | {continue: [NodeRef, NodeRef]}
NodeRef   = {node: Name, index: [Index, ...]}
```

The three phases of a section appear in the stated order. Every section and phase
has nonzero duration. A version 1 piece has one metre selected from `metres` and a quarter-note tempo selected from `tempi`.
A request can narrow either domain. Duration bounds constrain total minutes or
seconds through the bound tempo and score length. They do not place a device.
The
time API still stores a segment map. A later format can admit multiple declared
segments, and `bars` walks those segments from a barline. `span` is a time
expression. `{bars: n}` converts an authored or bound `bar_count`. `start`,
`end` and `span` are reserved output ports on every node. A device also has the
ports shown below. `before` requires `end(a) <= start(b)`. `overlaps` requires
positive intersection. `same_anchor` equates start times. `continue: [a,b]` requires a `hold` and its immediately
following `rest` on the same single part. It extends the hold's one attack through
the rest span and certifies its pitch against the additional harmonic slots.
This first version allows one such continuation per hold. `eq` and `le` take
two expressions of the same type. `add` and `sub` preserve a unit. `mul` admits a
dimensionless ratio and one typed value. Catastrophic arithmetic such as a
negative span is invalid. A ratio cannot place a rhetorical event proportionally
within an entire piece.

`{var: home}`, `{var: metre}` and `{var: tempo}` are reserved environment bindings.
Other variable names refer to authored scalar domains. Operator signatures
define the types of their literal arguments, lists and records. `{resource: ...}`
binds an immutable resource of the declared kind. Path resolution matches the
grammar directory, rejects absolute paths and parent traversal, checks the
digest, and validates the resource type before expansion.

For a reference, `index: []` is valid when the target has no unshared enclosing
repeat. A reference within the same repeat occurrence inherits that occurrence's
indices. Remaining repeat ancestors are indexed outermost first. `last` means
the selected count minus one, and requires an existing occurrence. A reference
outside a `choose` can use only that choice's declared exports. All options
must export exactly the same named ports and types. This lets a conclusion
request material from an opening even when the opening production differs.
A reference introducing a cycle, an inactive occurrence or a closed option is
a validation error with both addresses.

Every automated variant has an explicit weight, metre and tempo palettes,
a formation map and resource references. An explicit variant may have `automatic: false`.
Each variant supplies its own duration, density, cadence and texture policies. Shared resources require explicit references. The seed has
authority only over the finite alternatives that the data and musical constraints
admit.

## 5. Musical types and operator vocabulary

These are the first-version contracts. Each operator compiles a symbolic device,
attaches constraints, and registers a realization relation for its declared
parts. The compiler can instantiate the contracts with existing musical
primitives or a fresh implementation of the same definitions.

| Type | Representation |
| --- | --- |
| `Frame` | Piece time start and end, metre segment, allocated parts, local key, harmonic slots |
| `Motif` | An ordered immutable sequence of relative attacks. Each has offset, duration, diatonic displacement from an anchor, an explicit chromatic alteration, and attack ID within the sequence |
| `Statement` | A motif reference, source slice, chosen transform, destination anchor, destination key, part and position. The anchor carries relative degree and a finite register domain |
| `Harmony` | Ordered half-open slots with key, Roman numeral, function and allowed chord pitches. Bound before realization |
| `Parts` | A role-to-part mapping and each part's range, actuator and articulation capacity. Ranks are stable identities |
| `Continuation` | Source attack ID, same part and pitch, start and end of a planned continuation |
| `CadencePlan` | Target key and kind, preparatory harmony, anchor times, outer-part motion, permitted arrival and terminal release |
| `CheckState` | The musical and physical boundary facts needed between frames, such as occupied parts, any active holds, prior chosen pitch and required arrivals |

### Resource schemas

All resource files have `version: 1` and `kind` from `ResourceKind`. The remaining
keys in each kind are shown here. Domain lists are nonempty and each value has
a positive integer weight. Duplicate alternatives are invalid unless the
producer has consolidated them into one weight. Derived data files may record
their population provenance separately from the musical choices. A composing
resource contains permitted relations and distributions.

| Resource kind | Required fields |
| --- | --- |
| `motif_rules` | `rhythms`, weighted lists of positive durations in attack order. `first_degrees`, weighted local scale degrees. `steps`, weighted signed diatonic steps. `accents`, allowed relation of attack ordinal to metric strength. `lengths`, weighted time spans the rhythms can fill |
| `harmonic_rules` | `entrances` and `exits`, nonempty allowed Roman numerals. `transitions`, map from numeral to weighted next numerals. `slot_lengths`, weighted local time lengths. `key_edges`, permitted scale relations. `pivots`, permitted exit/entrance pairs across key edges |
| `role_rules` | `registers`, finite pitch or octave windows per role. `relations`, allowed relative motion and intervals over local harmony. `anchor_kinds`, permitted known rhythmic slots for handoffs. `weights`, named soft cost weights from the checker-owned vocabulary |
| `cadence_rules` | `kind_name`, a cadence name. `lead_in`, weighted permitted chord paths with one duration per chord. `arrival`, target numeral, exact outer-part degree relations and their attack times relative to the arrival. `tail`, a finite domain of terminal note and release lengths |

The motif step sequence is generated by successive finite choices. A rhythm
pattern is a time rule. Its durations determine the realized attack count.
Every rhythm must fit its authored span exactly. In the initial implementation,
restrict motif feasibility to summed rhythm, allowed accent placement, anchor
bounds and playable intervals. For projecting the motif onto a new harmony,
the case below specifies which quantities remain invariant. Material signatures
and return shapes are traced so continuation of an idea can be tested.

| Operator | Required inputs | Outputs and binding obligation |
| --- | --- | --- |
| `make_figure` | `rules: motif_rules`, `style: literal / harmonic`, `harmony: Harmony`, `role: Role`, `register: [Low, High]` | ``material: Motif`` and ``statement: Statement``. Choose a rhythm and finite interval contour under the frame's duration and anchor constraints. In literal style, retain the contour in degree space. In harmonic style, fixed accents must realize permitted chord tones and each nonaccented slot takes a permitted connecting step. Retain the rhythmic identity. |
| `state` | `source: Motif`, `transform: Transform`, `role: Role`, `anchor: Anchor`, `harmony: Harmony` | ``material: Motif`` after the transform and ``statement: Statement``. Post equality between its frame length and transformed material length. Constrain destination anchors and allowable pitches. |
| `carry_figure` | `source: Motif`, `projection: Transform`, `harmony: Harmony`, `role: Role`, `anchor: Anchor` | ``material: Motif`` and ``statement: Statement``. Continue the same rhythmic cell over one or more harmonic slots. A projected cell fits each slot exactly, or an explicitly sliced final cell is supplied. Bind role and anchor per slot. |
| `chordal` | `harmony: Harmony`, `roles: [Role]`, `rule: role_rules` | ``support: Harmony`` and ``attacks: RhythmPlan``. Rhythm of chord changes follows the authored harmonic slots. Each event can sound the chord through its slot. Bind chord voicing feasibility for the specified formation. |
| `hold` | `harmony: Harmony`, `role: Role`, `anchor: Anchor` | ``held: Continuation``. A single attack spans its declared interval. Bind the consonant or explicitly controlled treatment of the held pitch throughout the overlap. |
| `walk` | `rules: harmonic_rules`, `from: KeyArea`, `via: [KeyArea]`, `to: KeyArea`, `entry: ChordGoal`, `exit: ChordGoal` | ``harmony: Harmony``. This is a plan-only device. It writes no part. Model a finite walk of authored timed chord slots. Entry and exit keys and chords are hard constraints. |
| `cadence` | `rules: cadence_rules`, `tail_harmony: Harmony`, `target: KeyArea`, `roles: [Role]` | ``close: CadencePlan``. The cadence kernel reads the body tail and determines the lead-in length, arrival and terminal release. It verifies reach and allowed boundary voice leading. |
| `rest` | span and parts | A silence frame with no attacks. Its availability for overlapping held sound is controlled by the continuation relation. |

``material`` exports describe reusable material as a single invocation or cell.
Context supplies the realization frame. Consequently a cell can be reused
without referring to the destination's eventual MIDI events. `walk` can share
its frame with devices that write notes, while those devices each retain
their own part ownership. ``attacks`` is a finite rhythm plan rather than an
already engraved part. Chord slots have a single harmonic writer. `cadence`
owns its extension's harmony and rhythmic obligations.

A `KeyArea` literal is `home` or a signed diatonic displacement plus mode.
The existing key spelling functions reduce it in the home context.
An `Anchor` literal is `{kind: diatonic | chord, degree: Degree, register: [Low, High]}`.
The diatonic kind indexes local scale degrees. The chord kind indexes the active
chord's ordered members from its root, so degree 1 is the chord root. Register
bounds are inclusive MIDI pitches and apply after any transformation. A `ChordGoal` literal is an allowed
Roman numeral. If the voice or pitch domain is empty, the plan is infeasible.

A `Transform` is an ordered list of pure steps.

| Step | Input → output | Semantics |
| --- | --- | --- |
| `{slice: [first, count]}` | Motif → Motif | Retain the given consecutive attacks and subtract the first retained onset. Duration ends at the maximum retained release. Post the index bounds. |
| `{transpose_steps: n}` | Motif → Motif | Shift the supplied destination anchor by `n` diatonic steps. A zero-step transform keeps the specified anchor. Preserve relative time and interval contour. Interpret accidentals under the destination key policy. |
| `{invert_about: n}` | Motif → Motif | Reflect every diatonic displacement around degree offset `n` and negate chromatic offsets relative to the pivot. Recheck destination spelling and step feasibility. |
| `{scale_time: "u/v"}` | Motif → Motif | Multiply each relative onset and duration by the same positive exact ratio. |
| `{adjust_attack: {index: i, degree_delta: d, time_delta: t}}` | Motif → Motif | Change exactly the specified attack's degree and time. This admits a tonal answer or varied re-entry. Preserve ordered onsets and positive durations. |
| `{project_on_harmony: literal / chord_tones}` | Motif → projected statement | Literal preserves interval requirements. Chord tones preserves rhythm and uses the bound destination chord and authorized interval/contour domain to choose candidate pitches. |

The empty transform list preserves the source material identity.
Allow `project_on_harmony` as the final step of `carry_figure` only. That
device exports the transformed motif before harmonic projection and a
statement with its projected pitch domains. A `make_figure` in harmonic
style exports its motif template and the harmonic statement that realizes
it. A note-exact return uses a literal motif at the source and a literal
statement at the destination. A harmonic return keeps the declared rhythmic
or contour identity while pitches can adapt to the new harmony. A
role transfer comes from binding the destination to another part. Imposition
of a rhythmic or pitch change starts a transform trace with the source
statement's address. When the same motive is heard over continuing support,
`par` expresses concurrency and `state` expresses material identity. Each is
testable independently.

## 6. Build, bind and execute

The phases below state the inputs and output at each boundary. The music
depends on the seed, the grammar and versioned resources. Process order,
mapping insertion order and elapsed time leave that result unchanged.

### 6.1 Load and validate

1. Parse the request and load the requested grammar and its resource closure.
   Verify hashes and freeze typed values.
2. Resolve a formation and consort. Each named role maps to one of the
   formation's parts. Two roles may refer to the same part only for disjoint
   written spans. A part name or index is bound before any pitch reasoning.
3. Type-check every variant and branch, including explicit-only variants.
   Resolve IDs, lexical scopes and output port declarations. Validate a
   nonempty finite domain for every choice and a positive repeat count.
4. Build a dependency graph. Context and material producer dependencies
   must be acyclic. Temporal equations, mutual anchors and proof
   obligations are compiled as constraints on finite domains. Check the
   budget for authored expansion before allocating it.

Failure at this boundary is a grammar or resource diagnostic. A single
entry in a domain is an explicit rule. A missing domain is an error.

### 6.2 Expand top down

Create a piece node and symbolic start, end and span fields. The root
owns the ordered list of selected sections. Traverse the rules in stated
child order. Use typed variables for variant, metre, scalar choices,
repeat counts and branch selections. Add the guarded expansion of each
possible branch and bounded repeat occurrence. An inactive branch contributes
no events, references or constraints. Under a selected repeat count `n`, the
occurrences with indices `0..n-1` are active and chained contiguously.
Retain an address for every choice and variable.

Allocate symbolic frame start and end variables for every active node.
The root starts at zero. The following equations bind sequence children `c[0..k]`.

```text
start(c[0]) = start(parent)
start(c[i]) = end(c[i-1])       for i > 0
end(parent) = end(c[k])
end(node)   = start(node) + span(node)
```

For each parallel child, `start(child) = start(parent) + at(child)`,
`end(child) <= end(parent)`, and the declared parent end is fixed by its
own span. A rest constrains the part ledger exactly as a note writer
does for its owned interval. A harmonic `walk` may overlap a rest or a
note writer because it owns the harmonic map. On each elementary interval
between any two boundaries, compute the number of active owners by part
and by harmonic slot. It is exactly one per required lane. Permission
to sound an existing hold through a silence frame is represented by its
continuation edge and extends the occupancy state.

Use separate physical and rhetorical checks. Format expansion can say
that a frame follows another frame. The permitted cadence or local key
still has to make the relation musical. For example, a `walk` can only
change key at a stated pivot. Within each supplied key area the timed
chord walk has to follow allowed transitions and fill the frame exactly.

### 6.3 Post the musical constraints

For each selected section, add its rhetorical duration and endpoint
conditions. Then bind in causal order through the tonal, schematic,
metric, thematic and textural requirements. An implementation can
represent this with one constraint model or ordered typed submodels
linked by shared variables. A downstream candidate can remove values
from an upstream variable's domain. The trace names the relation that
removed them.

- A `walk` partitions its exact frame by allowed slot lengths and chooses
  numerals from the resource. The first and final slots satisfy their
  chord goals. Adjacent slots either use a declared same-key transition or
  a declared pivot at a key-area boundary. A requested `via` key area must
  be visited in order. Seal the resulting ``Harmony`` before the executor
  has access to it.
- A motif creates one rhythm and a symbolic degree contour. Its rhythm
  determines all attack offsets and durations. A later reference to its
  material uses that same identity. A slice constrains the source's
  minimum attack count. Time scaling and an exact destination span can
  reduce the source's time domain. A destination anchor and register
  can restrict the source contour before either statement is sounded.
- `carry_figure` fills each planned slot by repeating a whole rhythmic
  cell. A caller can post a slice in its projection if a shorter cell
  is intended. Rhythm fits by exact divisibility of span and cell.
  The plan permits the appropriate part and local pitch sets at all
  accents, then materializes the attack schedule. No partial tail is
  generated without a rule.
- `chordal` derives one simultaneous attack group per slot and designates
  the bass role and any required degrees. The rule kernel queries legal
  chord-tone combinations in the ranges of the named parts, using the
  approved voicing and playability constraints. It posts its incoming
  and outgoing boundary domains.
- `hold` binds one anchor to one attack. The kernel posts its
  occupancy and license against each overlapping harmony slot. A
  continuation across a writer boundary requires an explicit transfer
  of occupancy to that boundary. The identity and pitch stay fixed.
- `cadence` reads the body's realised harmonic destination and its
  planned outgoing boundary. The cadence kernel selects an authored
  lead-in and occurrence of the final arrival. It provides its own
  harmonic and rhythmic map and joins the outer-voice motion to the
  body's boundary. This is an explicit closing device selected with
  the other structural decisions. The route has to complete before
  the close can take ownership. Its duration is bound using the
  selected cadence recipe.

Operator signatures compile relations over frames and materials for exact feasibility. The reference implementation can use exact finite tables,
integer time ticks computed from the LCM of active fractions, and
an exact constraint solver for the finite plan. Preserve fractions
at the public boundary. A resource or constraint expression whose
necessary common denominator exceeds `limits.max_denominator` is rejected
with its address. Exact rational arithmetic is mandatory.

### 6.4 Make the seeded choices

Decide which structural alternatives are legal using hard conditions.
The subset of declared choices addressed by the request receives a
stable seeded priority independent of which alternative is cheapest
to solve.

Define the random stream for a choice as the sequence of SHA-256 digests of
the UTF-8 canonical JSON array `[1, seed, address, decision, counter]`.
Use JSON without optional whitespace. `seed` and `counter` are unsigned
integers. Counter starts at zero and increments for each draw or
rejection. Interpret each digest as an unsigned big-endian integer. Seed range is `0..2^64-1` and the
sum of weights for a draw must be at most `2^256`.
To draw an integer uniformly below `sum(weights)`, discard values
outside the largest multiple of the sum below `2^256` and take modulo
the sum. The chosen alternative's positive weight occupies an interval
of this integer range. Build a full weighted permutation by removing
that alternative and repeating. Sort IDs by their UTF-8 bytes before
partitioning rank intervals. For scalar options with no name, derive the
ID from the typed canonical value. Style data keys and counters are
stable across process or traversal implementation.

Use the following order for lexicographic feasibility.

1. Choose the explicit variant or the first feasible variant in the
   seed-ranked set of automatic variants.
2. Within it, preserve the order of structural decision variables from
   section and child traversal, with metre, tempo and variant-level
   scalars ahead of expansion choices. For each fixed variable in that
   order, take the first value for which an exact completion of the plan
   constraints exists.
3. Among solutions preserving that structural choice vector, apply only
   authored ranking criteria to abstract material and harmony choices.
   Use the same per-address seed sampler for remaining finite planner
   decisions. Use stable sorted domain order for canonical ties.

An infeasible alternative is excluded by a named proof or exact solver
result. If the solver budget is exhausted before it settles the next
alternative, stop with a diagnostic for that decision. A lexicographic objective solver or sequential feasibility
queries against the same constraint model gives the prescribed result.
Cap expansion nodes, scalar domain size, rhythmic steps and boundary
states using the authored limits. Report the first exceeded limit.

### 6.5 Reify the complete plan and prove execution can finish

Reification converts the symbolic tree to an immutable value. An active
device receives a concrete address, interval, part ownership,
rhythmic attacks and rests, chosen material or transforms, and
completed tonal decisions. The executor owns the local voicing choices. Each local choice set and its
consequences have known finite bounds. If a thematic pick is already
an abstract motif, its interval and rhythm identity is fixed.

Split the global score timeline at onset, release, harmony change,
seam and required cadence anchor coordinates. A frame with several
parts attacking together is one realization step. Cross-seam
conditions include ties, pending dissonance resolutions, legally
reachable register, required entrances and what the closing
device can accept. Each step adapter supplies the four operations below.

```text
inputs(step)                 -> finite canonical boundary states
options(step, state)         -> finite candidate events and next states
hard_legal(step, state, opt) -> decision with reason
cost(step, state, opt)       -> authored soft-cost vector
```

The relevant boundary facts are the minimal state needed by the laws
the operator applies. Include pitches and part occupancy when a later
legality check depends on them. Reuse the existing playability and
checker-owned hard predicates. Warning predicates can enter an
authored cost, according to the project severity rules. Step relations
can come from precomputed kernels. In a fresh implementation they can
be built by enumerating finite degree/voicing assignments in the
specified ranges and using interval, harmony, hand-reach and rhythmic
relations as predicates. Enumeration builds the relation. It commits
no notes. A gate that gives a state a reachable successor must carry
the actual successor identifier.

Compute feasible suffixes by backward dynamic programming over each
connected timeline component. Include known start/end states at the
edges. For steps `0..n-1`, set `V[n]` to the authorized terminal
states. Compute each earlier set from the next one.

```text
V[i] = {s in inputs(i) |
        exists option in options(i, s)
         such that hard_legal(i, s, option)
          and next(option) in V[i+1]}
```

Perform this preflight proof over finite kernel relations before invoking the executor. Reference constraints
that affect distant positions are already bound through immutable
motif, key, rhythm and anchor plans. A local uncertainty that spans
several steps carries its unresolved obligation in the state
until it closes. An implementation that factors this certificate is
valid if it yields the same viable choices at the interface. If
the initial state is absent from `V[0]`, the structural candidate
is infeasible. Record the first unsatisfied condition returned by
the planner's exact proof. All viable successors go into the plan
certificate or a lossless compact representation.

The promotion to `BoundPlan` asserts that each active node has a
concrete interval, each footprint has proved coverage, harmonic
slots and rhythm are fixed, all reference and transform lookups
resolve, and the terminal condition is reachable. This is also
where cadence ownership and the reference back to the closing
theme become checkable facts.

### 6.6 Execute left to right

Iterate realization steps in nondecreasing time, with all simultaneous
choices at a time evaluated together. At step `i`, consider the
hard-legal options from the current state whose successor lies in
`V[i+1]`. Score them by the device's authored local costs and choose
the lowest vector, breaking ties by stable part ID and complete note
tuple. Append or continue the notes, advance the state, and discard
the old state. A note ID and exact time distinguish real attacks
from ties. Within a simultaneously attacked group, sort output events
by part order, MIDI pitch, duration and attack ID. The executor uses
no random draws and never revisits a step.

At the end, check the realized piece once with the normal checker.
An empty viable option set or a checker error after passing the plan
is an implementation or data-contract bug. Return the plan coordinate,
input state, option diagnostics and violated law. The pipeline writes a diagnostic plan and report for failure and publishes a
piece only after a passing check.


### Bound data contract

Use immutable values at the planner/executor boundary. Reference targets in these
records are expanded addresses, so the executor needs no search through the source YAML.

```text
BoundPlan
  request, grammar_digest, resource_digests, selected_variant
  tempo, metre_map, piece_span, formation, consort
  tree: [SectionPlan]
  devices: Map[Address, DevicePlan]
  material: Map[MaterialId, Motif]
  references: [ResolvedEdge]
  harmony: [HarmonicSlot]
  timeline: [StepPlan]
  proof: [ViableBoundaryStates]
  choices: [DecisionTrace]

DevicePlan
  address, operator, start, end, parts
  argument_values, output_ports
  rhythm: ordered (local_offset, written_duration, part, attack_id)
  obligations: [addressed hard constraint]

StepPlan
  time, devices, active_holds, attacks, releases, local_harmony
  ordered hard relations and local preference resources

ResolvedEdge
  producer_address, port, consumer_address, argument
  relationship, optional transform and time constraints
```

A `DecisionTrace` records the ID, weighted seed order, selected value, and a
short constraint witness for eliminated earlier candidates. Each obligation
links to the YAML line that introduced it or to the shared law the adapter
applies. When a field cannot be bound, report the stage, source address,
constraint and incompatible values. Distinguish input validation, infeasible
plan, solver limit, executor failure and checker failure. A zero-exit compose
returns notes and a checker result for that exact plan digest.

The library can implement the boundary as a loader, compiler, binder,
operator registry, executor and output adapters. The compiler registers both
the typed constraints and the step relations from the vocabulary. A genre
contributes data to those components. Precompute only immutable kernel tables
keyed by format version, formation, resource digest and the kernel input values.
A repeat call with the same keys yields an identical table. Cache miss and hit
leave the choice trace unchanged.

## 7. Concrete prelude fixture

This fixture shows the structure of a first `figuration` production.
It is an authored form hypothesis with data-driven choices. Codex's
genre predictions are evidence for design review and never enter
composition inputs. The four resources below are named explicitly by this production.

The example manifest pins the resources below as UTF-8 files with LF
line endings and a final newline. Include the opening comment in each
resource file. Omit the `---` separators, which only divide the four
files in this listing. Source file hashes are computed on the raw bytes.

```yaml
version: 1
genre: prelude
limits: {max_nodes: 96, max_steps: 2048, max_domain: 256, max_states: 12000, max_denominator: 65536}
resources:
  figure: {kind: motif_rules, file: prelude/figure.yaml, sha256: f902e45c049e58aa94214c5acdc8e141b8ce75efefb8ffbda4e553f0d9047c57}
  tonal: {kind: harmonic_rules, file: prelude/tonal.yaml, sha256: 5f44cf4334947a5d5766c1fc00d38e0f6adf9cd3c2a280515b553e8c0dc4a0b1}
  voices: {kind: role_rules, file: prelude/voices.yaml, sha256: 971beefffe2113d47cbead4fdd49f0acf8bd3a45ebf69e2fde897d329469d16e}
  close: {kind: cadence_rules, file: prelude/close.yaml, sha256: e315fb4df0ec062cda874561c3926093140f77e5f5dd33b756bd2e6aedcc6716}
variants:
  figuration:
    automatic: true
    weight: 1
    formations:
      keyboard_2: {lead: 0, bass: 1}
    metres:
      - {value: [4, 4], weight: 1}
    tempi:
      - {value: 72, weight: 2}
      - {value: 84, weight: 1}
    vars:
      body_bars:
        type: bar_count
        values: [{value: 4, weight: 2}, {value: 7, weight: 1}]
    sections:
      - id: argument
        phases:
          - id: opening
            role: exordium
            schedule:
              id: opening_texture
              par:
                span: {bars: 1}
                voices: [lead, bass]
                branches:
                  - at: 0
                    node:
                      id: opening_harmony
                      device:
                        op: walk
                        span: {bars: 1}
                        voices: []
                        args: {rules: {resource: tonal}, from: home, via: [], to: home, entry: I, exit: I}
                  - at: 0
                    node:
                      id: opening_figure
                      device:
                        op: make_figure
                        span: {bars: 1}
                        voices: [lead]
                        args:
                          rules: {resource: figure}
                          style: harmonic
                          role: lead
                          register: [60, 76]
                          harmony: {ref: {node: opening_harmony, port: harmony, index: []}}
                  - at: 0
                    node:
                      id: opening_bass
                      device:
                        op: hold
                        span: {bars: 1}
                        voices: [bass]
                        args:
                          role: bass
                          anchor: {kind: diatonic, degree: 1, register: [43, 59]}
                          harmony: {ref: {node: opening_harmony, port: harmony, index: []}}
          - id: journey
            role: body
            schedule:
              id: body_texture
              par:
                span: {bars: {var: body_bars}}
                voices: [lead, bass]
                branches:
                  - at: 0
                    node:
                      id: body_harmony
                      device:
                        op: walk
                        span: {bars: {var: body_bars}}
                        voices: []
                        args: {rules: {resource: tonal}, from: home, via: [], to: home, entry: I, exit: I}
                  - at: 0
                    node:
                      id: body_figure
                      device:
                        op: carry_figure
                        span: {bars: {var: body_bars}}
                        voices: [lead]
                        args:
                          role: lead
                          anchor: {kind: chord, degree: 1, register: [60, 76]}
                          source: {ref: {node: opening_figure, port: material, index: []}}
                          projection: [{project_on_harmony: chord_tones}]
                          harmony: {ref: {node: body_harmony, port: harmony, index: []}}
                  - at: 0
                    node:
                      id: body_bass
                      device:
                        op: chordal
                        span: {bars: {var: body_bars}}
                        voices: [bass]
                        args:
                          roles: [bass]
                          rule: {resource: voices}
                          harmony: {ref: {node: body_harmony, port: harmony, index: []}}
          - id: closing
            role: conclusion
            schedule:
              id: close_piece
              device:
                op: cadence
                span: {bars: 2}
                voices: [lead, bass]
                args:
                  rules: {resource: close}
                  tail_harmony: {ref: {node: body_harmony, port: harmony, index: []}}
                  target: home
                  roles: [lead, bass]
    constraints:
      - before: [{node: opening_figure, index: []}, {node: body_figure, index: []}]
      - before: [{node: body_figure, index: []}, {node: close_piece, index: []}]
```

For this example, the tonic departure and return happen by local
harmonic stages. A richer ruleset can require a separate named key
area with a pivot and cadence. The seed already gets a choice of
journey length, tempo, a rhythmic identity and a realized contour.
The frame keeps a continuing figure over a changing bass and
harmony and closes with a planned shift in texture. The figures
are generated from rules and can differ between seeds. The short durations
are test fixtures for timing and binding. A `chordal`
variant would write both parts in the same vertical attacks in its
opening, then bind a separate contrasting subsection and cadence
through a different production. The two choices describe different
audible relationships between parts.

### Minimal resource fixtures and literal conventions

For this minimal example the resource bodies are below. The value
`home` resolves to the request key. A displaced key area is a mapping
`{steps: n, mode: major | minor}`.
Signed `steps` count diatonic degrees from the home tonic. The
formation adapter resolves zero-based part IDs such as `0` and `1` through
the existing formation data. ``degree`` is one-based
relative to a labelled tonal context. A Roman numeral specifies all
allowed chord degrees through the project's existing numeral rules.
A `key_edges` row is `{from: KeyArea, to: KeyArea, weight: Weight}`.
A `pivots` row is `{from: KeyArea, to: KeyArea, exit: ChordGoal, entry: ChordGoal}`.
A key change requires an edge and at least one matching pivot row.

```yaml
# prelude/figure.yaml
version: 1
kind: motif_rules
rhythms:
  - {value: ["1/8", "1/8", "1/8", "1/8", "1/8", "1/8", "1/8", "1/8"], weight: 2}
  - {value: ["1/8", "1/16", "1/16", "1/8", "1/8", "1/8", "1/8", "1/4"], weight: 1}
first_degrees: [{value: 1, weight: 2}, {value: 3, weight: 1}, {value: 5, weight: 1}]
steps: [{value: -2, weight: 1}, {value: -1, weight: 3}, {value: 1, weight: 3}, {value: 2, weight: 1}]
accents: {required_phase: ["0", "1/2"], require_chord_tone: true}
lengths: [{value: "1", weight: 1}]
---
# prelude/tonal.yaml
version: 1
kind: harmonic_rules
entrances: [I]
exits: [I]
transitions:
  I: [{value: ii, weight: 1}]
  ii: [{value: V, weight: 1}]
  V: [{value: I, weight: 1}]
slot_lengths: [{value: "1", weight: 1}]
key_edges: []
pivots: []
---
# prelude/voices.yaml
version: 1
kind: role_rules
registers:
  lead: [60, 76]
  bass: [43, 59]
relations:
  bass_degree: chord_root
  maximize_shared_tone: false
anchor_kinds: [harmonic_slot_start]
weights: {leap_semitones: 1}
---
# prelude/close.yaml
version: 1
kind: cadence_rules
kind_name: authentic
lead_in:
  - {value: [{chord: V, duration: "1"}, {chord: I, duration: "1"}], weight: 1}
arrival:
  chord: I
  bass: {role: bass, from: 5, to: 1}
  upper: {role: lead, from: 7, to: 1}
tail: [{value: "1", weight: 1}]
```

Store these as four separate YAML files. `accents.required_phase`
contains metrically anchored offsets within each cell. Assert that
every supplied rhythm attacks at each required phase. When
`require_chord_tone` is true, those attacks select chord tones.
The `tonal` fixture's permitted return I after V makes four and
seven slots feasible. The `role_rules` fixture's `bass_degree`
chooses the root of each chord for the bass part in range.
`maximize_shared_tone` can add a cost of 1 for each part that
could retain its pitch on a common chord tone but moves it.
`weights.leap_semitones` multiplies the sum of absolute changes
of pitch for the named parts in the local choice. These are
explicit policies. The adapter can extend the role relationship
schema with versioned constraints.

`kind_name` is the cadence kind inside the resource. `lead_in` is
the full chord path through arrival, including that arrival's time.
The entry before the final slot must contain the declared source
degrees. The final slot contains the destination degrees.
The chosen `tail` is how long the final notes sound after that
arrival, bounded by the final slot. The remaining time, if any,
is an explicit terminal rest. A two-part cadence has each voice
realize its written degree motion in a playable register, using
the established cadence and counterpoint rules. A recognized
cadence label is a hard contract on the selected closing recipe.

## 8. Worked binding trace

This trace exercises a later constraint on earlier material. The
numbers are statements of one small test plan. An implementation
should reproduce the arithmetic and the constraints given these
domains.

The unbound plan has this shape.

```text
piece
  opening
    a: make_figure
       span in {1/2, 1}
       contour in {anchor + [0,1,2,3], anchor + [0,1,2,4]}
       material export = H
  body
    b: hold bass for 1/2, starting at a.end
  conclusion
    parallel:
      r: state(source=a.material, transform=[scale_time(1/2)])
         starts at b.end, exactly 1/4 long
         destination anchor G4, highest admissible pitch C5
      s: rest bass with the same span as r
    c: close after the parallel frame
  constraint: continue(b, s)
```

The fixed destination span and the scale-time transform post
`span(a.material) / 2 = 1/4`. Therefore the only remaining value of
`span(a.material)` is `1/2`. The destination register removes the
contour ending at diatonic displacement 4 because transposing it
from G4 would end on D5. The remaining contour ends on C5. This
is a backwards restriction on an earlier choice. It does not
relocate or redo any already written note. The planner has yet
to run the executor.

Suppose the opening anchor binds to C4 and the permitted rhythm
uses four eighth notes. A passing or accented treatment must
still satisfy the material and harmony rule. The proof for the
chosen context grants that treatment and grants support during the
overlap. The two bound statements are shown below.

| Statement | Part | Onsets in whole notes | Durations | Pitch sequence |
| --- | --- | --- | --- | --- |
| `a` | opening carrier | `0, 1/8, 1/4, 3/8` | four × `1/8` | C4, D4, E4, F4 |
| `r` | returning carrier | `1, 17/16, 9/8, 19/16` | four × `1/16` | G4, A4, B4, C5 |

The section and phase labels in the trace abbreviate the full ownership tree.
The earlier hold sustains through `s` with the same attack identity. `r` starts
at `1/2 + 1/2 = 1` and ends at `5/4`, so a following serial
closing device can start there. Pending support and the required
cadence approach enter the state proof at that transition.
The executor reads both placements on the same onset grid and
emits any simultaneous attacks as one decision. No source MIDI
or literal score fragment is part of the grammar.

## 9. Enriching authoring data

Separate catalogue descriptions by level. Concerto or cantata can
identify the work used to find evidence. A documented fugue,
siciliano, or other form identifies a movement or bounded span.
If the encoding combines forms, preserve the measured boundaries
as witnesses for the corresponding sections. Do not count one
report about a compound file as a complete example of either
form by itself.

Use an annotated movement digest with:

1. Ordered rhetorical spans and boundary evidence, with the
   distinction between an inferred cadence and a witnessed anchor.
2. Local metre, harmonic areas, recurrence of rhythmic figures,
   part activity and relative dominance.
3. A list of cross-span material relations with source, destination,
   exact or varied relationship, and supporting note coordinates.
4. Population totals, denominators, unresolved examples and the
   work-level split used for holdout tests.

Aggregate by witnessed subfamily and constraint context. For instance,
compute which devices continue a figure when its carrier changes
and the harmony continues. Keep substantial departures from continuous
figuration as distinct structural hypotheses. Export distributions of
lengths, transitions, roles and transformations. Record the source
population, the extraction method and the corpus version in a provenance
file. The genre YAML explicitly chooses the resource versions it accepts.
Mining can produce a candidate resource. Human authoring decides
whether to use it and which structural role the resource serves.
Hold out whole works when measuring the resulting rules.

## 10. Implementation sequence and conformance

| Step | Deliverable | Verification |
| --- | --- | --- |
| 1 | Typed YAML loader, resource checks, reference resolver and expanded tree dump | Duplicate keys, out-of-scope references, dangling exports, type mismatches and nonfinite recursion are rejected with source locations |
| 2 | Exact time, part and harmony ledger compiler | Sequence and parallel arithmetic is reproducible. Tests reject overlapping writers, absent required silence and incomplete harmony. Duration and onset use whole notes end to end |
| 3 | Structural solver and the four resource readers | The same seed and input digests bind the same plan. The trace demonstrates that the scale-time return constrains its source. A failed proof or an exhausted limit returns a typed diagnostic |
| 4 | First vocab implementations and viability certificate | Cover the minimum figuration fixture. Construct a seam where the cheapest local option cannot reach closure and verify that only its viable alternative is exposed |
| 5 | Deterministic executor, standard checker, score/MIDI adapters | Realized events are in stable order, with exact attacks, holds and ties. Verify the plan's event counts and timing against the outputs. A failed checker gate reports the responsible device |
| 6 | Honest genre comparison | Write a plausible chordal production from reviewed examples. Use matched render settings and a blinded evaluation spanning multiple seeds and unfamiliar real controls |

For preparation use fail-fast unit checks on rules, addresses, time conversions
and obligations. At the verification gate include three required counterexamples:

- A motif slice asks for an attack that the source cannot contain.
- A later return would force the first statement out of the other part's
  available register. The planner rejects that option before execution.
- Thirty-two exact matching attacks occur in an imitative invention.
  Recognition evidence has to include how the passage continues. A movement
  cannot earn a design pass solely from that local relation.

Exercise at least one generation path through the ordinary CLI and poll
only the checker and artifacts in that first technical pass. Follow
the project's limit on confirming composes. Synthetic unit fixtures
verify abstract identities and output invariants. Previously composed
music is evidence for study and audition, never a golden output file.

For genre recognition, randomly interleave generated movements, held-out
Bach examples and plausible neighboring forms. Conceal provenance and
intended labels from the musicians. Ask for a free genre answer or supply
a predeclared menu with an abstention and record the choice consistently
for each group. Record an expert's stated musical reason separately.
Report exact agreement by piece and variant and as a proportion of
expert judgments, with the denominators and abstentions. An optional
family measure can be scored with groups declared before the trial.
Include multiple seeds per production and count seeds equally. Verify that the
seed alters the author's intended choices and that listeners hear the diversity. A reference pipeline and the Bach controls
give the score a useful scale. Decide a required recognition level before
gathering responses. A model's reverse classification accuracy on
numeric summaries provides diagnostic evidence for features. The listening
result measures the requested generative outcome directly.

The first milestone deliberately gives the new engine a small expressive
range. A well-typed reusable grammar gives a stable substrate for a
variant even if that variant is musically unsuccessful. Record a failed
audition as a failure of the relevant authored production or realization
rule, with enough evidence to reproduce it. Add operators when a reviewed
part of a credible production requires them. Expand the repertoire after
the initial comparison shows that the rules support recognizable and
varied music.
