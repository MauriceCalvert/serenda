## 2026-07-20 (14:52) — Auto-texture: both descending-fifths idioms, parallel-6ths default upgrading to suspension on V/V spans

Follow-up to the elaboration continuation (operator: "i want both idioms, automatically choosing the
appropriate one"). Branch s/elab-continuation.

BOTH descending-fifths idioms now coexist, selected PER SPAN by harmonic necessity
(device_schedule_model._auto_texture_sequences, run after the grid is built):
  * DEFAULT = spun_parallel -- the descending parallel-sixth idiom (the corpus highlight, the operator's
    tuned texture, parallel-clean by construction), restored as D.sequence.down's authored default;
  * a sequence span that CARRIES an applied-dominant V/V auto-UPGRADES to spun_suspension -- the locked
    parallel-sixth shadow cannot spin the raised leading tone without a false relation, and the held
    support also lands the corpus 4-3/7-6 chain exactly where the V/V's 7th wants it.
The applied-dominant pass now also SKIPS dialogue spans (_APPLIED_DOMINANT_SKIP_FAMILIES): the moving
peer cannot keep off the leading tone either, so a V/V never lands there.

RESULT: 1007/C trace shows four auto-selected textures -- dialogue (b2-5,11-14), suspension on the V/V
spans (b6-8, b19-21), PARALLEL 6THS on the V/V-free sequence tails (b9-10, b22-23), gesture at the
modulation (b15-18). harm_q 0.633 -> 0.675. And keeping most sequences on the parallel-clean idiom
REMOVED the develop-heavy carrier-seam parallel: ALL four seeds (1007/C, 3331/Em, 1005/Am, 1007/Am) now
compose CHECKER-CLEAN (was 3/4; 3331/Em's #0177 repro is gone -> #0177 downgraded to low/latent).

Tests: +check_sequence_texture_auto_selects_by_applied_dominant (both idioms appear; every V/V span is a
held support, never the locked shadow / peer); mapping test back to the parallel-sixth default; 55
affected pass. lawcheck + validate clean. Re-rendered + re-delivered to d:\downloads\prelude_fortspinnung
_C_1007\. NOT committed/merged -- awaiting operator commit approval.
