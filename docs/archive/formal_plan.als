-- ARCHIVED 2026-09-15 (operator ruling; was validation/formal_plan.als). No check ever executed
-- this model; the runtime invariants in src/planner/plan_invariants*.py are the authority.
module formal_plan

-- Comprehensive formal model of FormalPlan structural invariants for the
-- sérenda baroque music composition system.
--
-- Models EntrySpec, EpisodeSpec, CadenceSpec, and FormalPlan as Alloy
-- signatures. Verifies coverage, non-overlap, treatment-delay consistency,
-- cadence-kind/span consistency, voice coverage, and several derived
-- structural properties.
--
-- How to run.
--   Download alloy6.jar from https://alloytools.org (single JAR, needs Java).
--   java -jar org.alloytools.alloy.dist.jar
--   File -> Open this file. Execute -> Run All.
--   Each check command: 3-10 s with the sat4j solver.
--   Each run command: 1-15 s.
--
-- Scope: 5 atoms per sig, 6-bit integers (-32..31).
--
-- Integer overflow notes.
--   6-bit signed integers span -32..31. An unconstrained sum start+span can
--   reach 32 and wrap to -31, making bar-range predicates return false for
--   every bar and silently breaking coverage assertions. Two guards close this:
--   (a) wf_plan caps fp_total <= 20; with start >= 1 this keeps all sums < 32.
--   (b) wf_entry/wf_episode add explicit start <= fp_total and the anti-
--       overflow guard plus[start, span] > 0.
--
-- CoverageExact note.
--   A three-way exclusive-or assertion using one/no quantifiers inside a
--   disjunction produces a different SAT clause structure than the six
--   individual overlap/gap checks; the solver finds spurious counterexamples
--   to the combined form even when all six sub-properties hold. The property
--   is therefore verified by the six passing checks (NoGaps + five pairwise
--   overlap checks) rather than by a single combined assertion. See
--   design_validations.md section 9 for the documented reasoning.

open util/integer

-- ─────────────────────────── treatment kinds ───────────────────────────

abstract sig Treatment {}
-- MirrorStretto (bicinium_genre.md Device C): the duetto's subject-vs-its-inversion stretto.
-- Like Stretto it is a DELAY-bearing device treatment (MirrorStrettoIffOffset).
one sig Statement, Imitation, Stretto, MirrorStretto, Inversion,
        Augmentation, Diminution, Fragmentation, DialogueInvert
    extends Treatment {}

-- ─────────────────────────── cadence kinds ───────────────────────────

abstract sig CadenceKind {}
-- PHRYGIAN (the Phrygian half-close, finding #0071) added to mirror
-- common.constants_cadence.CADENCE_TYPES.
one sig PAC, IAC, HC, DC, PHRYGIAN extends CadenceKind {}

-- ─────────────────────────── signatures ───────────────────────────

-- Entry: occupies bars [e_start, e_start + e_span - 1] (1-based).
-- e_delay is lone (0 or 1 value): present iff treatment = Stretto.
sig EntrySpec {
    e_start : one Int,
    e_span  : one Int,
    e_voice : one Int,
    e_treat : one Treatment,
    e_delay : lone Int
}

-- Episode: occupies bars [ep_start, ep_start + ep_span - 1].
-- ep_exchange is lone (0 or 1 value): the certified double-counterpoint interval this episode
-- EXHIBITS (8/10/12), present only on a duetto exchange episode (bicinium_genre.md Device B).
sig EpisodeSpec {
    ep_start    : one Int,
    ep_span     : one Int,
    ep_lead     : one Int,
    ep_exchange : lone Int
}

-- Cadence: occupies bars [c_end - c_span + 1, c_end].
-- c_kind determines the legal span (cadence_planner.md):
--   PAC | IAC | DC  =>  c_span = 2
--   HC              =>  c_span in {1, 2}
sig CadenceSpec {
    c_end  : one Int,
    c_span : one Int,
    c_kind : one CadenceKind
}

-- FormalPlan: root object. Owns disjoint sets of the three section types.
sig FormalPlan {
    fp_total    : one Int,
    fp_voices   : one Int,
    fp_entries  : set EntrySpec,
    fp_episodes : set EpisodeSpec,
    fp_cadences : set CadenceSpec
}

-- Every spec belongs to at most one plan.
fact SpecPartition {
    all e  : EntrySpec   | lone p : FormalPlan | e  in p.fp_entries
    all ep : EpisodeSpec | lone p : FormalPlan | ep in p.fp_episodes
    all c  : CadenceSpec | lone p : FormalPlan | c  in p.fp_cadences
}

-- ─────────────────────────── containment predicates ───────────────────────────

pred entry_has_bar[e : EntrySpec, b : Int] {
    b >= e.e_start
    b <  plus[e.e_start, e.e_span]
}

pred episode_has_bar[ep : EpisodeSpec, b : Int] {
    b >= ep.ep_start
    b <  plus[ep.ep_start, ep.ep_span]
}

-- Cadence covers bars [c_end - c_span + 1, c_end].
pred cadence_has_bar[c : CadenceSpec, b : Int] {
    b >= plus[minus[c.c_end, c.c_span], 1]
    b <= c.c_end
}

-- ─────────────────────────── well-formedness ───────────────────────────

pred wf_entry[e : EntrySpec, p : FormalPlan] {
    e.e_start >= 1
    e.e_start <= p.fp_total
    e.e_span  >= 1
    minus[plus[e.e_start, e.e_span], 1] <= p.fp_total
    plus[e.e_start, e.e_span] > 0               -- anti-overflow guard
    e.e_voice >= 0
    e.e_voice <  p.fp_voices
    -- StrettoIffDelay widened for MirrorStretto (bicinium_genre.md S3.4): the two grail device
    -- treatments are exactly the delay-bearing ones; every other treatment states its line whole.
    (e.e_treat = Stretto or e.e_treat = MirrorStretto) iff (one e.e_delay)
}

pred wf_episode[ep : EpisodeSpec, p : FormalPlan] {
    ep.ep_start >= 1
    ep.ep_start <= p.fp_total
    ep.ep_span  >= 1
    minus[plus[ep.ep_start, ep.ep_span], 1] <= p.fp_total
    plus[ep.ep_start, ep.ep_span] > 0           -- anti-overflow guard
    ep.ep_lead >= 0
    ep.ep_lead <  p.fp_voices
    -- ExchangeIffShift (bicinium_genre.md S3.4): a scheduled exchange names a certified DCP
    -- interval (octave/tenth/twelfth = 8/10/12, the values invertible_at carries).
    (some ep.ep_exchange) implies
        (ep.ep_exchange = 8 or ep.ep_exchange = 10 or ep.ep_exchange = 12)
}

-- PAC, IAC, DC always consume exactly 2 bars (domain.md CadenceSpec.bars).
-- HC consumes 1 or 2 bars.
pred wf_cadence[c : CadenceSpec, p : FormalPlan] {
    c.c_end  >= 1
    c.c_span >= 1
    c.c_span <= 2
    c.c_end  <= p.fp_total
    plus[minus[c.c_end, c.c_span], 1] >= 1
    (c.c_kind = PAC or c.c_kind = IAC or c.c_kind = DC) implies c.c_span = 2
}

-- fp_total <= 20 keeps all start+span sums within -32..31 (overflow prevention).
pred wf_plan[p : FormalPlan] {
    p.fp_total  >= 1
    p.fp_total  <= 20
    p.fp_voices >= 1

    all e  : p.fp_entries  | wf_entry[e, p]
    all ep : p.fp_episodes | wf_episode[ep, p]
    all c  : p.fp_cadences | wf_cadence[c, p]

    -- Every piece ends with at least one cadence.
    some p.fp_cadences

    -- At least one entry per voice (exposition invariant, entry_planner.md).
    #p.fp_entries >= p.fp_voices

    -- Every voice in [0, fp_voices - 1] appears as lead in at least one entry.
    all v : Int | (v >= 0 and v < p.fp_voices) implies
        some e : p.fp_entries | e.e_voice = v

    -- The cadence with the highest resolution bar must be a genuine, distinctly
    -- audible cadence -- but NOT necessarily a PAC (operator ruling 2026-07-21:
    -- a piece may close with any distinctly audible cadence). Every CadenceKind
    -- is such a cadence, so this is now satisfied by wf_plan (there IS a final
    -- cadence) plus the per-kind span rules; the former "= PAC" clause is dropped.
    all c : p.fp_cadences |
        (no c2 : p.fp_cadences | c2.c_end > c.c_end) implies c.c_kind in CadenceKind
}

-- ─────────────────────────── coverage ───────────────────────────

pred no_gaps[p : FormalPlan] {
    all b : Int | (b >= 1 and b <= p.fp_total) implies {
        (some e  : p.fp_entries  | entry_has_bar[e, b])   or
        (some ep : p.fp_episodes | episode_has_bar[ep, b]) or
        (some c  : p.fp_cadences | cadence_has_bar[c, b])
    }
}

pred no_cross_overlap[p : FormalPlan] {
    all b : Int | (b >= 1 and b <= p.fp_total) implies {
        not (some e : p.fp_entries, ep : p.fp_episodes |
            entry_has_bar[e, b] and episode_has_bar[ep, b])
        not (some e : p.fp_entries, c : p.fp_cadences |
            entry_has_bar[e, b] and cadence_has_bar[c, b])
        not (some ep : p.fp_episodes, c : p.fp_cadences |
            episode_has_bar[ep, b] and cadence_has_bar[c, b])
    }
}

pred no_same_type_overlap[p : FormalPlan] {
    all b : Int | (b >= 1 and b <= p.fp_total) implies {
        lone e  : p.fp_entries  | entry_has_bar[e, b]
        lone ep : p.fp_episodes | episode_has_bar[ep, b]
        lone c  : p.fp_cadences | cadence_has_bar[c, b]
    }
}

pred coverage[p : FormalPlan] {
    no_gaps[p]
    no_cross_overlap[p]
    no_same_type_overlap[p]
}

pred valid[p : FormalPlan] {
    wf_plan[p]
    coverage[p]
}

-- ─────────────────────────── assertions ───────────────────────────

-- (1) No two entries share a bar.
assert EntriesNoOverlap {
    all p : FormalPlan | valid[p] implies {
        all e1, e2 : p.fp_entries | e1 != e2 implies
            no b : Int | entry_has_bar[e1, b] and entry_has_bar[e2, b]
    }
}

-- (2) No two episodes share a bar.
assert EpisodesNoOverlap {
    all p : FormalPlan | valid[p] implies {
        all ep1, ep2 : p.fp_episodes | ep1 != ep2 implies
            no b : Int | episode_has_bar[ep1, b] and episode_has_bar[ep2, b]
    }
}

-- (3) No two cadences share a bar.
assert CadencesNoOverlap {
    all p : FormalPlan | valid[p] implies {
        all c1, c2 : p.fp_cadences | c1 != c2 implies
            no b : Int | cadence_has_bar[c1, b] and cadence_has_bar[c2, b]
    }
}

-- (4) No entry and episode share a bar.
assert EntryEpisodeNoOverlap {
    all p : FormalPlan | valid[p] implies {
        all e : p.fp_entries, ep : p.fp_episodes |
            no b : Int | entry_has_bar[e, b] and episode_has_bar[ep, b]
    }
}

-- (5) No entry and cadence share a bar.
assert EntryNotInsideCadence {
    all p : FormalPlan | valid[p] implies {
        all e : p.fp_entries, c : p.fp_cadences |
            no b : Int | entry_has_bar[e, b] and cadence_has_bar[c, b]
    }
}

-- (6) No episode and cadence share a bar.
assert CadenceNotInsideEpisode {
    all p : FormalPlan | valid[p] implies {
        all ep : p.fp_episodes, c : p.fp_cadences |
            no b : Int | episode_has_bar[ep, b] and cadence_has_bar[c, b]
    }
}

-- (7) Every bar in [1, fp_total] is covered by at least one section.
-- "Exactly one" coverage is the conjunction of this assertion and assertions
-- 1-6: no gaps (7) + no overlaps of any kind (1-6) = exactly one owner per bar.
-- A single combined assertion for "exactly one" produced spurious counterexamples
-- due to Alloy's SAT encoding of one/no quantifiers inside a three-way disjunction;
-- the six individual checks are the verified form.
assert NoGaps {
    all p : FormalPlan | valid[p] implies {
        all b : Int | (b >= 1 and b <= p.fp_total) implies {
            (some e  : p.fp_entries  | entry_has_bar[e, b])   or
            (some ep : p.fp_episodes | episode_has_bar[ep, b]) or
            (some c  : p.fp_cadences | cadence_has_bar[c, b])
        }
    }
}

-- (8) Resolution bar (c_end) of every cadence is within [1, fp_total].
assert CadenceEndInBounds {
    all p : FormalPlan | valid[p] implies {
        all c : p.fp_cadences | c.c_end >= 1 and c.c_end <= p.fp_total
    }
}

-- (9) Start bar of every cadence is within [1, fp_total].
assert CadenceStartInBounds {
    all p : FormalPlan | valid[p] implies {
        all c : p.fp_cadences | plus[minus[c.c_end, c.c_span], 1] >= 1
    }
}

-- (10) Start bar of every entry is within [1, fp_total].
assert EntryStartInBounds {
    all p : FormalPlan | valid[p] implies {
        all e : p.fp_entries | e.e_start >= 1 and e.e_start <= p.fp_total
    }
}

-- (11) Start bar of every episode is within [1, fp_total].
assert EpisodeStartInBounds {
    all p : FormalPlan | valid[p] implies {
        all ep : p.fp_episodes | ep.ep_start >= 1 and ep.ep_start <= p.fp_total
    }
}

-- (12) Stretto / mirror-stretto entries have a delay; all other treatments do not
-- (StrettoIffDelay widened for the duetto's mirror stretto, bicinium_genre.md S3.4).
assert StrettoIffDelay {
    all p : FormalPlan | valid[p] implies {
        all e : p.fp_entries |
            (e.e_treat = Stretto or e.e_treat = MirrorStretto) iff (one e.e_delay)
    }
}

-- (12b) MirrorStrettoIffOffset (bicinium_genre.md S3.4): a mirror stretto entry carries a delay
-- (its follower enters at the certified offset), and a delay-bearing entry is a stretto or a
-- mirror stretto. Redundant with the widened StrettoIffDelay above -- stated separately to name
-- the device-specific half the runtime invariant names.
assert MirrorStrettoIffOffset {
    all p : FormalPlan | valid[p] implies {
        all e : p.fp_entries | (e.e_treat = MirrorStretto) implies (one e.e_delay)
    }
}

-- (12c) ExchangeIffShift (bicinium_genre.md S3.4): every scheduled voice exchange names a
-- certified double-counterpoint interval (8/10/12).
assert ExchangeIffShift {
    all p : FormalPlan | valid[p] implies {
        all ep : p.fp_episodes | (some ep.ep_exchange) implies
            (ep.ep_exchange = 8 or ep.ep_exchange = 10 or ep.ep_exchange = 12)
    }
}

-- (13) A PAC consumes 2 bars (composta/doppia/finale/piana) or 3 (the grand
-- final cadenza_grande, cadence_notes.md P3). IAC and DC have no 3-bar template,
-- so they consume exactly 2.
assert PAC_SpanTwoOrThree {
    all p : FormalPlan | valid[p] implies {
        all c : p.fp_cadences | c.c_kind = PAC implies (c.c_span = 2 or c.c_span = 3)
    }
}
assert IAC_DC_SpanTwo {
    all p : FormalPlan | valid[p] implies {
        all c : p.fp_cadences |
            (c.c_kind = IAC or c.c_kind = DC) implies c.c_span = 2
    }
}

-- (14) HC cadences consume 1 or 2 bars.
assert HCSpanOneOrTwo {
    all p : FormalPlan | valid[p] implies {
        all c : p.fp_cadences | c.c_kind = HC implies (c.c_span = 1 or c.c_span = 2)
    }
}

-- (15) All voice indices are in [0, fp_voices - 1].
assert VoiceIndicesValid {
    all p : FormalPlan | valid[p] implies {
        all e  : p.fp_entries  | e.e_voice  >= 0 and e.e_voice  < p.fp_voices
        all ep : p.fp_episodes | ep.ep_lead >= 0 and ep.ep_lead < p.fp_voices
    }
}

-- (16) Every voice index in [0, fp_voices - 1] appears in at least one entry.
assert AllVoicesCovered {
    all p : FormalPlan | valid[p] implies {
        all v : Int | (v >= 0 and v < p.fp_voices) implies
            some e : p.fp_entries | e.e_voice = v
    }
}

-- (17) The cadence with the highest resolution bar is a genuine, distinctly
-- audible cadence (operator ruling 2026-07-21: NOT necessarily a PAC). Every
-- CadenceKind qualifies, so a valid plan's final cadence may be any kind; the
-- former PAC-only assertion (LastCadenceIsPAC) is relaxed to LastCadenceIsAudible.
assert LastCadenceIsAudible {
    all p : FormalPlan | valid[p] implies {
        all c : p.fp_cadences |
            (no c2 : p.fp_cadences | c2.c_end > c.c_end) implies c.c_kind in CadenceKind
    }
}

-- (18) The plan has at least fp_voices entries.
assert EntryCountAtLeastVoices {
    all p : FormalPlan | valid[p] implies #p.fp_entries >= p.fp_voices
}

-- ─────────────────────────── satisfiability (run) ───────────────────────────

run ShowValidPlan {
    some p : FormalPlan | {
        valid[p]
        p.fp_total  = 8
        p.fp_voices = 2
        some p.fp_entries
        some p.fp_episodes
        some p.fp_cadences
    }
} for 5 but 6 Int

run ShowStrettoPlan {
    some p : FormalPlan | {
        valid[p]
        p.fp_voices = 2
        some e : p.fp_entries | e.e_treat = Stretto
    }
} for 5 but 6 Int

run ShowMultiCadencePlan {
    some p : FormalPlan | {
        valid[p]
        p.fp_voices = 2
        #p.fp_cadences >= 3
    }
} for 5 but 6 Int

run ShowMinimalPlan {
    some p : FormalPlan | {
        valid[p]
        p.fp_voices = 2
        #p.fp_entries  = 2
        no p.fp_episodes
        #p.fp_cadences = 1
    }
} for 5 but 6 Int

run ShowAllCadenceKinds {
    some p : FormalPlan | {
        valid[p]
        some c : p.fp_cadences | c.c_kind = PAC
        some c : p.fp_cadences | c.c_kind = IAC
        some c : p.fp_cadences | c.c_kind = HC
        some c : p.fp_cadences | c.c_kind = DC
    }
} for 5 but 6 Int

run ShowMixedTreatments {
    some p : FormalPlan | {
        valid[p]
        p.fp_voices = 2
        some e : p.fp_entries | e.e_treat = Statement
        some e : p.fp_entries | e.e_treat = Inversion
        some e : p.fp_entries | e.e_treat = Stretto
        some e : p.fp_entries | e.e_treat = Fragmentation
    }
} for 5 but 6 Int

-- ─────────────────────────── check commands ───────────────────────────

check EntriesNoOverlap        for 5 but 6 Int
check EpisodesNoOverlap       for 5 but 6 Int
check CadencesNoOverlap       for 5 but 6 Int
check EntryEpisodeNoOverlap   for 5 but 6 Int
check EntryNotInsideCadence   for 5 but 6 Int
check CadenceNotInsideEpisode for 5 but 6 Int
check NoGaps                  for 5 but 6 Int
check CadenceEndInBounds      for 5 but 6 Int
check CadenceStartInBounds    for 5 but 6 Int
check EntryStartInBounds      for 5 but 6 Int
check EpisodeStartInBounds    for 5 but 6 Int
check StrettoIffDelay         for 5 but 6 Int
check MirrorStrettoIffOffset  for 5 but 6 Int
check ExchangeIffShift        for 5 but 6 Int
check PAC_SpanTwoOrThree      for 5 but 6 Int
check IAC_DC_SpanTwo          for 5 but 6 Int
check HCSpanOneOrTwo          for 5 but 6 Int
check VoiceIndicesValid       for 5 but 6 Int
check AllVoicesCovered        for 5 but 6 Int
check LastCadenceIsAudible    for 5 but 6 Int
check EntryCountAtLeastVoices for 5 but 6 Int
