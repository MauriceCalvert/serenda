# cadence

**Cadence policy and cadence rendering** — deciding which close a piece gets, and stamping it
into notes. Policy is data: the templates live in `data/cadences/templates.yaml`, not in code.

**Policy**

- `cadence_policy.py` — the canonical policy facade.
- `cadence_policy_model.py` — the policy data model; `cadence_policy_load.py` its defensive
  loader and validation; `cadence_policy_select.py` the actual decisions.

**Rendering**

- `cadence_template.py` — the template model and loader.
- `cadence_renderer.py` — formulaic cadence stamps from those templates, on the two parts the planner
  seated octaves for (the formation's first part and its foundation, K6).
- `cadence_render_pipeline.py` — `render_cadence` and its private stage helpers.
- `cadence_voice_geometry.py` — the pure positional and pitch internals of the renderer.

**The retrieved Bach final** (a running piece's close, `docs/Tier3_Design/cadence_redesign.md` §11)

- `cadence_retrieval.py` — `draw_retrieved_final` and the two-voice walk (`outer_frame_finals`):
  the appropriateness, stampability, fit, landing and running filters over
  `data/cadences/bach_finals.json` -- and, where a slice's natives cannot vary its close, the re-barred
  compound closes beside it (`bach_finals_rebarred.json`, his ruling (a1)).
- `cadence_retrieval_voices.py` — the three-or-more-voice walk (`voice_finals`), reducing Bach's
  richer closes to the piece's voice count; a reduced line silent until the last downbeat is refused
  (`cadence_retrieval._sounds_through`).
- `cadence_line_sources.py` — the close's LINE-SOURCE rows (`data/cadences/line_sources.yaml`, S1.0 C15):
  which row draws a close of N lines (the landing frame at two, the actuator voices at three and four)
  and the seat convention and body-floor walk its consumers read; `row_source` reads a drawn final's row
  (`RetrievedFinal.line_source`, S1.0 C16). It imports no walk, so the seat can read it below them.
- `cadence_line_walks.py` — the walk each row names (the landing frame's `draw_outer_frame` over
  `outer_frame_finals`, the actuator voices' `draw_voices` over `voice_finals`), each stamping its row on
  the finals it yields; and `widens`, whether a request's walk reads the widened vocabulary (its natives admit
  fewer than `CADENCE_NATIVE_VARIETY_MIN` seatable finals, his ruling (a1)).
- `close_homes.py` — which drawn part home each line of a per-line close centres on (O.1c): two parts on one
  instrument share one band (the organ's manuals), so the band's middle would seat both on middle C. Refuses the
  renderer's empty default on a formation that draws homes.
- `final_seat.py` — WHERE a gesture may be seated: the whole-octave shifts that put every line
  inside its own voice's compass (#0481). The draw filters on it (an unseatable final is passed
  over) and the renderer clamps into it, so the final a piece draws and the seat it is given
  cannot disagree. Both hand it the compasses in the CLOSE ORDER (`common/close_order.py`, the parts
  core's K6: line k to the k-th part, the foundation last), and `floored_compasses` floors the last
  one, the foundation's, at the body floor (#0417).
- `finals_geometry.py` — the voice lines, landing pair and strata a stored window is read as.
- `finals_clausula.py` — whether a landing pair is a CADENCE in its own two lines: the tonic triad the
  walks close on, `states_authentic_bass`, the bass stepping from the dominant root to the tonic, and
  `states_leading_tone`, the pair sounding the leading tone (a bare-fifth dominant is heard modal), and
  `arrives_together`, the bass on the tonic when the top arrives. The
  landing-frame walk asks it where the Form does (`CompositionModel.final_frame_authentic`, the imitative
  Form's, operator ruling 2026-09-29): BWV 604's reduction, a chorale tune over a pedal climbing onto the
  tonic, closed duetto D/37 with no V-I at all.
- `finals_surface.py` — the surface filter: the source body's currency and the stamped lines'
  running motion.
- `final_coverage.py` — `final_drawable`, whether a (mode, metre, surface, voice count) request has
  any final; the brief resolver filters its metre draw through it, so the draw is never asked for a
  final that does not exist.

## Outputs

A selected cadence type and its rendered notes at the planned arrival. Standing operator
rulings apply: no interior cadences — only the final close — and that close may be any
audible cadence type, decorations included, not only a perfect authentic one.
