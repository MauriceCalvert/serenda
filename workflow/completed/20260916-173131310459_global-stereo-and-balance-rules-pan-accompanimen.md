## 2026-09-16 (17:31) — Global stereo and balance rules: pan, accompaniment mix/level/duck derived for every consort

Operator rulings 2026-09-16 ("consorts should always be well spread stereo", single keyboards "Spread by register", "make these as global rules, applied everywhere", "also do Global stereo/balance rules") built as two loader-time rules.

- src/mix/consort_stereo.py: a body = one instrument stem; register order = the canonical seat (common.voice_layout). One multi-actuator body spreads treble +0.35 .. bass -0.35; one single-actuator body centred; 2 bodies -0.5/+0.5 (upper left); 3 bodies -0.5/+0.5/0.0 (bass centre); 4+ refused; a body split by another instrument refused.
- src/mix/consort_accompaniment.py: one keyboard beside solo bodies -> the keyboard's mix `accompanying_registration` (harpsichord -> harpsichord_lute, declared in data/humanisation/mix/harpsichord.yaml), keyboard voices authored seat -6 dB, solo voices never duck; two keyboards refused; no registration chains.
- The loader refuses an authored `pan` or `duck`; flute_harpsichord now authors mix harpsichord, left -3.0 and derives lute / -6 / -9 / flute duck false.

Confirming run (seed 1000; invention C harpsichord and violin_cello, canon_third_accompanied C harpsichord3, sinfonia C prize_C_1010_13 --target vpo sinfonia_trio and flute_harpsichord): .note/.mid/.human.mid byte-identical to master; reaper_render --no-render projects differ only in VOLPAN pan, flute_harpsichord identical. Temperament certificate keys identical for all 17 consorts. Checker errors 0 on all five.

Unresolved for the operator: harp declares one actuator so it stays centred; violin_solo's solo violin now sits at -0.5; harpsichord4's -3 dB seat is on voice 1, an inner right-hand voice (keyboard_scoring puts the left hand on voice 3); the left-hand -3 seat is the same kind of global rule but left authored.
