# `data/canon/presets/` — canon rows (A003)

Each file is one **row** of the general canon model (`docs/Tier3_Design/canon_engine.md`
§10.2), not a module: a `canon:` block that `canon.canon_spec.spec_from_block` parses into
a `CanonSpec`. A genre selects one with `canon: {preset: <stem>}` (and may overlay
individual keys); `--canon-preset <stem>` overlays at the brief. Grammar: `docs/Tier1_Normative/grammar.md` §10.1.

A preset names a **derivation**, never a treatment: generators (composed subject lines or
given cantus firmi), image voices (each an affine `TransportMap` of a generator), free and
cantus voices, a time structure (open / periodic / spiral) and a key plan. Every named
canon type — at the unison … ninth, contrary motion, crab, augmentation, mensuration,
per tonos, double, enigma — is a row here; the engine branches on no type name (M009/M010).

Presets are added **as they are auditioned**, stage by stage (design §11):

| stem | what |
|---|---|
| `octave_below` | the shipped 2-voice octave canon (finding #0136) in v2 form — the same `CanonSpec` the genre's v1 block translates to (delay 4 bars) |
| `octave_accompanied` | that octave pair (at a 2-bar lag) **plus a composed free bass** (voice 2, `kind: free`) — the accompanied canon (R-5, §11.1): the bass carries the planned harmonic journey the octave pair cannot, alternating motivic subject statements with free running passagework (`canon.canon_bass`). The `canon_engine` genre's audition preset; operator-approved 2026-09-02 |
| `third_above` | a canon at the THIRD, the follower a third above the leader (Stage 3, §11.2): the interval makes the pair harmonic on its own — no accompanying voice. Tonal; a structural crossing, so a genre using it needs a distinct-body consort (the `canon_third` genre uses `violin_cello`) |
| `contrary` | a canon in CONTRARY MOTION (Stage 3, §11.2): the follower a diatonic inversion (about the tonic) of the leader — the two lines draw opposite contours. Tonal; structural crossing (needs a distinct-body consort — the `canon_contrary` genre uses `violin_cello`) |
| `fifth_inverted` | a canon at the FIFTH BY INVERSION (Stage 3 gate example / Goldberg 15's type, §11.2): the follower a fifth away AND inverted — both transforms at once (level 4 + inversion). Tonal; structural crossing (the `canon_fifth` genre uses `violin_cello`) |
| `contrary_accompanied` | the `contrary` pair **plus a composed free bass** (voice 2, `kind: free`) — the accompanied contrary canon (R-5, §11.1) applied to the non-octave pair. A strict pair cannot modulate cleanly (the lagging follower carries the old key across a seam — the parked journey, §11.3), so a self-similar subject would loop (`literal_repeat`, #0349); the free bass carries the variety instead, alternating subject statements with running passagework (`canon.canon_bass`). Structural crossing, so a distinct-body trio — the `canon_contrary_accompanied` genre uses `sinfonia_trio` (flute follower / bass-recorder leader / bassoon bass); operator-approved by ear 2026-09-04 |
| `third_accompanied` | the `third_above` pair **plus a composed free bass** (voice 2, `kind: free`) — the accompanied canon at the third (R-5, §11.6). `crossing_exempt: true`: a canon's images cross by construction (invertible), so declaring the PLANNED crossing lets the pair ride a SHARED KEYBOARD body — the `canon_third_accompanied` genre scores it on `harpsichord3` (the Goldberg accompanied-canon texture, two hands / one keyboard), auditioned solely on harpsichord. The free bass seeds an octave below the lower strict voice (`canon_bass._bass_anchor`) and the solver's spacing cost keeps it clear — no register cage (#0349 update b) |
| `fifth_accompanied` | the `fifth_inverted` pair **plus a composed free bass** (voice 2, `kind: free`) — the accompanied canon at the fifth by inversion (R-5, §11.6). Same shape as `third_accompanied`: `crossing_exempt: true`, scored on `harpsichord3` by the `canon_fifth_accompanied` genre |

Fill defaults, refuse loudly: an unknown key, a real canon at an unattested interval, a
structural crossing on a shared body, a section split outside an open body — each is a
load refusal naming the fix (`canon_spec_refuse`, L021).
