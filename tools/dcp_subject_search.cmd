@echo off
REM The DCP subject sweep, one frame per line -- tools\dcp_subject_search.py; comment a frame out with rem.
.venv\Scripts\python.exe tools\dcp_subject_search.py --length-bars 1 --harmonic-rhythm bar --metre 4/4 --mode both --seeds 100 --seed-base 0 --workers 32 --out output\subjects_dcp\4-4_1bar_bar_2v --log-file output\dcp_4-4_1bar.log
.venv\Scripts\python.exe tools\dcp_subject_search.py --length-bars 2 --harmonic-rhythm bar --metre 4/4 --mode both --seeds 100 --seed-base 0 --workers 32 --out output\subjects_dcp\4-4_2bar_bar_2v --log-file output\dcp_4-4_2bar.log
rem .venv\Scripts\python.exe tools\dcp_subject_search.py --length-bars 1 --harmonic-rhythm bar --metre 3/4 --mode both --seeds 100 --seed-base 0 --workers 32 --out output\subjects_dcp\3-4_1bar_bar_2v --log-file output\dcp_3-4_1bar.log
rem .venv\Scripts\python.exe tools\dcp_subject_search.py --length-bars 2 --harmonic-rhythm bar --metre 3/4 --mode both --seeds 100 --seed-base 0 --workers 32 --out output\subjects_dcp\3-4_2bar_bar_2v --log-file output\dcp_3-4_2bar.log
