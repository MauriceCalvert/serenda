## 2026-09-21 (17:40) — Corpus gate drain: #0473 input fingerprint, #0390 genre re-derivation, #0471 refuted

Branch `s/f0473-corpus2`, three commits, `aad6c260` / `bd52c5c6` / `5065bb46`. Worktree
`D:\projects\serenda-wt\f0473-corpus2`. Not integrated; awaiting approval.

**#0473 IMPLEMENTED.** The smart build now records what it READ, beside `tDerivation`'s record
of what code read it. Measured the hashing cost FIRST, as the finding required: the whole Bach
roster -- 1,935 `.mid`, 33.4 MB -- hashes in **121 ms** with sha256 (blake2b 141 ms; a bare stat
42 ms), so the fingerprint hashes everything and takes no size/mtime shortcut.

Departed from the fix sketch in one place, deliberately: the ROSTER is NOT fingerprinted into a
table. `tFile.sha256` and `tFileReject.sha256` already record it file by file, so a stamp table
would be a second source of truth; `canonical_inputs` reads those columns back and compares them
by full PATH and by content. Verified read-only against the live corpus: 1,927 offered sources
against 1,823 loaded + 104 refused, zero differences. The new `tBuildInput` table holds only what
leaves no other trace -- the catalogue and the seven rule YAMLs -- under an `inputs`/`1.0.0`
derivation stamp. Certify gains invariant 17; `build_plan` answers REBUILD on the same evidence.

The 2026-09-21 forward-slash near-miss is fixed at source as well: `canonical_inputs.source_path`
is now the one spelling of a source path, so `tFile.path` cannot depend on how `--sources` was
spelled. Recorded in the finding as evidence, with the independently measured second instance of
the same class -- `git rebase` runs no pre-commit hook and `git update-ref` runs no hooks at all,
so a commit carrying a live M008 breach reached master that way on the same day.

**Consequence to sequence: the first `build_canonical.cmd` run after this lands plans REBUILD
once**, because the corpus rebuilt on 2026-09-21 carries no `tBuildInput` and therefore cannot say
what it read. There is no honest way to stamp it after the fact.

**#0390 IMPLEMENTED, and its open question dissolved rather than being answered.** The finding
says the session must decide whether the new invariant guards a fresh build or audits an existing
DB, presuming the live corpus still held #0383's 21 out-of-band `toccata` genres. It does not --
the rebuild was in band. Invariant 18 measures **GREEN on the live corpus: 0 gained, 0 lost, 0
changed over 1,351 preferred movements**, corroborated by `catalogue_agreement.cmd`'s own 0/0/0.
**No operator ruling is owed.** The invariant re-derives each movement's genre with
`catalogue_coverage.project`, which `catalogue_coverage_test` already holds equal to
`file_plan._catalogue_genre` over every combination of their gates. New `catalogue_read.py` gives
the authoring tool and the gate ONE reader, so they cannot be gated against different rosters.
Scoped to genre: title, key and metre each carry an authority column recording which source won,
so the same projection would report every MIDI-derived metre as a disagreement.

It earned its keep immediately, on the fixtures. `canonical_fixture.load_into` inserted a `tWork`
row carrying a genre and then called `plan_file` WITHOUT `work_genre`, which the real load pass
always passes -- so every fixture corpus held a work with a genre and a movement without one, a
state #0252 rule 2 makes unreachable for the real loader. Six certify tests went red the moment
the invariant ran. Fixed at source in the same commit.

**#0471 WONTFIX -- premise refuted by reading the loader and measuring the four sources.** The fix
sketch asks for the rule that attributes a coincident note. There is none: `NotePairer` holds
pairing state PER CHUNK keyed on `(channel, pitch)` and never alters a note's chunk index, and
`plan_actuators` groups strictly by each note's own `(track, channel)`. Measured with the loader's
own reader: BWV 788, 789 and 792 hold **zero** coincident same-pitch notes across streams, so
there was never a unison to resolve; BWV 801 holds four and keeps every one on its own stream;
zero `overlap_truncated` anywhere. BWV 789's two named notes are ticks 2640 and 3120, pitches 76
and 74, on the stream whose median pitch is 74, each held a half note while the middle stream
states the subject in eighths -- a sustaining upper voice, not a mis-filed note. What remains is
voice separation, which is REFUSED work. Nothing needs a rebuild to prove it.

The reachable half IS built. The behaviour alleged broken had no fixture: SPEC section 8 clause 4
stated it in prose while only the cross-CHANNEL unison was pinned, and the cross-TRACK,
same-channel case is the sinfonia shape exactly (789 and 801 write all three voices on channel 0).
Two fixtures added, both of which fail against the implementation the finding inferred.

**Left for the owner of `data/mined/`:** `data/mined/_corpus/_readme.md` carries a section headed
"Known corpus defect: a note stored on another voice's actuator" repeating the refuted claim and
saying the defect is fixed at source. It is not a corpus defect. That tree is held by another
session, so it is named rather than edited.

Gates: `tests/corpus` 641 passed; `validate.py` OK 489; lawcheck run WITH explicit file paths and
plain (not `--new-only`) over all 17 changed `.py` files -- the only report is the PRE-EXISTING
M008 on `canonical_certify.py`, proved pre-existing in a throwaway git worktree at master, where
it measures 122 statements against 116 now. Both invariants were added without growing it: 17
joins the existing check tuple and 18 rides `check_genre`'s existing call site, and `_excluded`
moved out to `canonical_inputs.excluded_names`. Splitting a 116-statement mandatory gate is its
own change, not this one.
