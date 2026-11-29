## 2026-11-29 (14:27) — Compound metres compose, devices in the trace, Composer subject list by metre

Compound metres (6/8, 12/8) compose; the trace lists devices; the Composer subject list follows the Brief's metre (operator 2026-11-29: sweep refused every 6/8 and 12/8 subject).

Cadence: comma_corrente / cantizans / puntata declare 6/8 and 12/8 (a 6/8 bar lasts a 3/4 bar, a 12/8 bar a 3/2 bar; the dominant keeps its half, the tonic the same release).
Countersubject rhythm: the mine records the dotted-crotchet beat (six 16th slots) on its own, 45 beats against 244 crotchet: compound_* tables in countersubject_figures.yaml (crotchet tables byte-identical; only the corpus stamp moved). cs_build_table.figure_table_for(metre) picks the table; draw_rhythm, walk and rhythm_answer read the table's beat_slots; the top attack bucket may strike more slots than its count. A THIN table, read as it stands.
Measured: F#m 6/8 (A550637NHEX4O) 52 bars, 0 errors, 14 warnings; Am 12/8 (A540027J3YURD) 52 bars, 0 errors, 25 warnings; Gm 3/4 and Em 4/4 unchanged.
Trace: a `Devices: N placed` block with one `Device: <name>, entry|episode, part(s), bar(s)` line per placement, after the ornament lines (tracer_device_lines).
Composer: the subject list shows only the Brief's time signature; a pinned subject locks the time signature.
