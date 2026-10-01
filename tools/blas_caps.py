"""The BLAS thread caps' one home (L017): every tool that runs the engine caps each process's BLAS pool at one thread.

WHY. numpy's OpenBLAS sizes its thread pool to the core count when the library loads, and every thread takes its own
buffers. Uncapped, 32 compose workers each started a core-sized pool and exhausted this machine's 32 GB (no pagefile):
"OpenBLAS error: Memory allocation still failed", and all 90 seeds of a `--workers 32` batch died (2026-10-01). The
composes are not BLAS-bound, so one thread per process costs nothing.

WHEN. OpenBLAS reads its variable ONCE, as it loads, so a cap must be in a process's environment before that process
imports numpy. Two placements do that, and every caller uses one of them:

  * at import, before the tool's own engine imports -- the tool's process and every process it starts are capped;
  * in the parent, immediately before a process pool starts -- a spawned (Windows) worker inherits its parent's
    environment when the OS creates it, before its interpreter runs a line. A pool INITIALIZER would be too late:
    the worker runs it only after re-importing the parent's main module and unpickling its task, which loads numpy.

`cap_blas_threads` uses setdefault, so a value the operator's shell already set wins. A caller that must impose the
caps over the shell (a subprocess environment, a measuring pool) spreads `BLAS_THREAD_CAPS` over it instead.
"""
import os
from collections.abc import Mapping
from types import MappingProxyType

# One BLAS thread per process, for every BLAS / OpenMP runtime numpy or numexpr may load.
BLAS_THREAD_CAPS: Mapping[str, str] = MappingProxyType({
    "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "NUMEXPR_NUM_THREADS": "1"})


def cap_blas_threads() -> None:
    """Cap this process's environment -- and so every process it starts after this call -- at one BLAS thread per
    process. A variable the operator's shell already set is left as he set it (setdefault)."""
    for name, value in BLAS_THREAD_CAPS.items():
        os.environ.setdefault(name, value)
