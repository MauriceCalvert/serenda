## 2026-09-05 (22:46) — #0359 the solo carrier is drawn; its stated root was half the chain

#0359 said seam 3b's `n.voice == 0` makes every D.solo a soprano solo, and proposed drawing the
surviving voice there. Verified against the code first: the literal is real but it is the SECOND
one. `D.solo`'s recipe has no `swap_period_bars` and `develop: state`, so `device_isa._spin` falls
past the trade and rosalia branches into `_spun_spec(role="soprano")` -- the span is soprano-led at
the SPEC level too. The two literals agreed, so keeping voice 0 happened to keep the FIGURE.
Changing seam 3b alone, as the finding asked, would have kept `walk_voice` on a still-soprano-led
span: the slow support line sounding alone with the figure deleted, #0344's collapse in a new place.

The finding's stated "real cost" -- that the register frame assumes the upper voice carries the
figure -- is FALSE. `span_frame.span_roles` resolves fig_voice to the layout bass on
`lead_role == "bass"`, and `register_script_costs._figuration_bars` already applies
BASS_LED_SUPPORT_LIFT for it. The bass-led path is live on every D.trade; the repro seed's own
trace runs it at bars 3/6/10/13. No register work, nothing to measure.

Its measurement is also not reproducible. It reports 51 two-voice prelude movements; the named
slice holds 96, of which 35 have two actuators and 36 never exceed two concurrent streams. Worse,
the per-BAR share it draws from is unstable -- 12.8% under one selection, 30.1% under the other,
because ONE movement contributes 37 lower single-line bars. The per-MOVEMENT share is stable
(19.0% / 22.7%) because the behaviour is bimodal: 0/37, 0/9, 1/8, and seventeen movements that
never do it once. So the draw is per PIECE at the movement rate, not per bar at the pooled rate --
the failure constants_two_voice_texture.py already records for the "equal" class and the register
seat. The corpus overruled the finding's number.

Built: `device_schedule_solo.py` (new module -- the model sits exactly on the M008 cap at 80 and
geometry at 79) with `solo_lead_role` (one draw per piece, own salt) and `solo_figure_voice`
(resolves through span_roles). `realise_device`/`_spin` take lead_role on the plain-state-spin
branch only; a swap and a pedal REFUSE a drawn role by assert rather than dropping it -- the
accidental-agreement mode made loud. Seam 3b reads the figure's voice. Trace fixed twice (D003):
the op line named "bass tacet" unconditionally, and the block claimed an `accomp` counter-line it
then drops.

Verified: 11 seeds byte-identical where the draw says soprano; seeds 1023/1077/1094 (bass-drawing,
carrying a solo) give `0 v0 / 24 v1` with the figure at midi 41-62, continuous with the bass and
lifted above where the walk sat; E010 clean on all four; 118 targeted tests green; M008 re-measured
by hand (the model back to its base 80 after the split). 7 new checks, 4 of them reject fixtures.

Bob (isolated, on 1023 B) REJECTED the piece -- but the A/B differs only inside the two solo bars,
proven note by note, so every fault he named (F-sharps at 14/16/19, no turn-taking 11-22, the
close, no suspensions) is pre-existing and byte-identical on base. The one thing that is mine he
heard as the treble "abandoning" -- coloured by a close he separately calls a missing limb. Filed
#0360 for the verified half of his read: the raised seventh sounds over the submediant in a minor
local key and the checker passes it.

Ear gate NOT passed: A/B in d:\downloads\serenda\solo_carrier_ab. Seed 1023 is a poor vehicle
given its own close; the operator decides whether the bass solo is worth stating at all.
