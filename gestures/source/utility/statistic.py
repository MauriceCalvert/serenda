from typing import List, Optional, Union, Any, Tuple, Iterable, Dict
from collections import Counter
import math
import bisect
import numpy as np
from scipy import stats as spstats
from source.utility.constants import QUANTMIN

class Statistic:
    """
    Tracks and summarizes a stream of numerical values.
    Uses Welford updates for mean/variance over the stream,
    and caches distributional summaries over the full sample.
    Additionally decides a per-field transform ('identity' or 'log2')
    driven by the unique value lattice, and stores model-space
    mean/std computed over the sorted unique values with equal weights.
    """

    def __init__(self, label: str, canonical: Optional[float] = None) -> None:
        self.label: str = label
        self.count: int = 0
        self._mean: float = 0.0
        self._M2: float = 0.0
        self.values: list[float] = []
        self.cached: bool = False
        # Cached fields (built in _build_cache)
        self._min: float
        self._max: float
        self._median: float
        self._mode: float
        self._range: float
        self._skew: float
        self._variance: float
        self._unique: tuple[float, ...]
        self._unique_set: set[float]
        # Transform decision + model-space stats over unique lattice
        self._transform: str = "identity"  # or "log2"
        self._mean_t: float = 0.0
        self._std_t: float = 0.0

    def _build_cache(self) -> None:
        assert self.count >= 0
        if self.count == 0:
            self._min = 0.0
            self._max = 0.0
            self._median = 0.0
            self._mode = 0.0
            self._range = 0.0
            self._skew = 0.0
            self._variance = 0.0
            self._unique = tuple()
            self._unique_set = set()
            self._transform = "identity"
            self._mean_t = 0.0
            self._std_t = 0.0
            self.cached = True
            return
        self.values.sort()
        vals = [float(x) for x in self.values]
        vmin = vals[0]
        vmax = vals[-1]
        self._min = vmin
        self._max = vmax
        self._median = float(np.median(vals))
        try:
            kde = spstats.gaussian_kde(vals, bw_method=0.1)
            xs = np.linspace(vmin, vmax, 1000, dtype=np.float64)
            ys = kde(xs)
            kde_mode = float(xs[int(np.argmax(ys))])
        except Exception:
            kde_mode = None
        rounded = [round(x * QUANTMIN) / QUANTMIN for x in vals]
        hist_mode, _ = Counter(rounded).most_common(1)[0]
        self._mode = hist_mode if (kde_mode is None or abs(kde_mode - hist_mode) > 0.1) else kde_mode
        self._range = vmax - vmin
        try:
            self._skew = 0.0 if (vmax == vmin) else float(spstats.skew(vals))
        except Exception:
            self._skew = 0.0
        uniq_list: list[float] = []
        last: Optional[float] = None
        for x in vals:
            if last is None or x != last:
                uniq_list.append(x)
                last = x
        unique_sorted = tuple(uniq_list)
        self._unique = unique_sorted
        self._unique_set = set(unique_sorted)
        if self.count <= 1 or self._M2 == 0.0:
            self._variance = 0.0
        else:
            self._variance = self._M2 / (self.count - 1)
        self._transform = self._choose_transform(unique_sorted)
        uniq_t = [self._to_model_space(u) for u in unique_sorted]
        if len(uniq_t) == 0:
            self._mean_t = 0.0
            self._std_t = 0.0
        elif len(uniq_t) == 1:
            self._mean_t = float(uniq_t[0])
            self._std_t = 0.0
        else:
            self._mean_t = float(np.mean(uniq_t, dtype=np.float64))
            self._std_t = float(np.std(uniq_t, ddof=1, dtype=np.float64))
        self.cached = True

    def _choose_transform(self, unique_sorted: Tuple[float, ...]) -> str:
        if len(unique_sorted) < 2:
            return "identity"
        u = np.asarray(unique_sorted, dtype=np.float64)
        if not np.all(u > 0.0):
            return "identity"
        if (u.max() - u.min()) < (3.0 * np.finfo(np.float64).eps * max(1.0, abs(u.max()))):
            return "identity"
        # Compute spacing regularity in linear vs log2 space
        d_lin = np.diff(u)
        d_log = np.diff(np.log2(u))

        def cv(x: np.ndarray) -> float:
            m = float(np.mean(x)) if x.size else 0.0
            s = float(np.std(x, ddof=1)) if x.size > 1 else 0.0
            return float(s / m) if m != 0.0 else float("inf")
        cv_lin = cv(d_lin)
        cv_log = cv(d_log)
        spacing_better = (cv_log <= 0.5 * cv_lin)
        # Skew reduction using equal weights over unique lattice

        def safe_skew(a: np.ndarray) -> float:
            if a.size <= 2:
                return 0.0
            try:
                return float(spstats.skew(a, bias=False))
            except Exception:
                return 0.0
        skew_lin = abs(safe_skew(u))
        skew_log = abs(safe_skew(np.log2(u)))
        skew_better = (skew_log <= 0.7 * skew_lin) or (skew_lin > 0 and skew_log == 0.0)
        # Ratio regularity near powers of two
        r = u[1:] / u[:-1]
        rat_err = np.mean(np.abs(np.log2(r) - np.round(np.log2(r)))) if r.size else float("inf")
        ratio_better = bool(rat_err <= 0.15)
        passed = sum(int(x) for x in (spacing_better, skew_better, ratio_better))
        return "log2" if passed >= 2 else "identity"

    def _to_model_space(self, x: float) -> float:
        if self._transform == "log2":
            return float(math.log2(x))
        return float(x)

    def _from_model_space(self, x_t: float) -> float:
        if self._transform == "log2":
            return float(2.0 ** x_t)
        return float(x_t)

    def add(self, x: float) -> None:
        assert isinstance(x, (int, float)), f"Value must be numeric, got {type(x)}"
        assert math.isfinite(x), f"Invalid value: {x}"
        xf = float(x)
        self.values.append(xf)
        self.count += 1
        delta = xf - self._mean
        # Welford
        self._mean += delta / self.count
        self._M2 += delta * (xf - self._mean)
        self.cached = False

    def addrange(self, xs: Iterable[float]) -> None:
        import numpy as np
        try:
            if isinstance(xs, np.ndarray):
                arr = xs.astype(np.float64, copy=False)
            elif isinstance(xs, (list, tuple)):
                arr = np.asarray(xs, dtype=np.float64)
            else:
                arr = np.fromiter((float(x) for x in xs), dtype=np.float64, count=-1)
        except Exception as e:
            raise AssertionError(f"Values must be numeric; got error {e}")
        if arr.size == 0:
            return
        if not np.all(np.isfinite(arr)):
            raise AssertionError("Invalid (non-finite) values in batch")
        self.values.extend(arr.tolist())
        k: int = int(arr.size)
        n0: int = self.count
        self.count += k
        batch_mean: float = float(arr.mean())
        delta: float = batch_mean - self._mean
        if k == 1:
            batch_M2: float = 0.0
        else:
            diffs = arr - batch_mean
            batch_M2 = float(np.dot(diffs, diffs))
        self._mean += delta * (k / self.count)
        self._M2 += batch_M2 + (delta * delta) * n0 * k / self.count
        self.cached = False

    def clear(self) -> None:
        self.count = 0
        self._mean = 0.0
        self._M2 = 0.0
        self.values.clear()
        self.cached = False

    @property
    def csv(self) -> str:
        if not self.values:
            return ",".join([self.label] + [""] * (len(self.headers.split(",")) - 1))
        return ",".join([
            self.label,
            str(self.count),
            f"{self.range:.6g}",
            f"{len(self._unique_set)}",
            f"{self.min:.6g}",
            f"{self.max:.6g}",
            f"{self.mean:.6g}",
            f"{self.std:.6g}",
            f"{self.median:.6g}",
            f"{self.mode:.6g}",
            f"{self.skew:.6g}",
            f"{self.variance:.6g}",
            self.transform,
            f"{self.mean_t:.6g}",
            f"{self.std_t:.6g}",
            self.type_name
        ])

    @property
    def headers(self) -> str:
        return ",".join([
            "name",
            "count",
            "range",
            "unique",
            "min",
            "max",
            "mean",
            "std",
            "median",
            "mode",
            "skew",
            "variance",
            "transform",
            "mean_t",
            "std_t",
            "type"
        ])

    def index(self, val: float) -> int:
        """
        Return the index of val in the unique sorted values.
        Returns -1 if val is not present.
        """
        if not self.cached:
            self._build_cache()
        pos = bisect.bisect_left(self._unique, val)
        if pos != len(self._unique) and self._unique[pos] == val:
            return pos
        return -1

    @property
    def max(self) -> float:
        assert self.count > 0, f"{self.label} has no values"
        if not self.cached:
            self._build_cache()
        return self._max

    @property
    def mean(self) -> float:
        assert self.count > 0, f"{self.label} has no values"
        return self._mean

    @property
    def mean_t(self) -> float:
        if not self.cached:
            self._build_cache()
        return self._mean_t

    @property
    def median(self) -> float:
        assert self.count > 0, f"{self.label} has no values"
        if not self.cached:
            self._build_cache()
        return self._median

    @property
    def min(self) -> float:
        assert self.count > 0, f"{self.label} has no values"
        if not self.cached:
            self._build_cache()
        return self._min

    @property
    def mode(self) -> float:
        assert self.count > 0, f"{self.label} has no values"
        if not self.cached:
            self._build_cache()
        return self._mode

    @property
    def range(self) -> float:
        assert self.count > 0, f"{self.label} has no values"
        if not self.cached:
            self._build_cache()
        return self._range

    @property
    def result(self) -> str:
        if not self.values:
            return f"{self.label} has no values"
        if self.count == 1:
            return f"{self.label} value {self.values[0]:.4f}"
        return (f"{self.label} count {self.count} range {self.range:.4f} unique {len(self.unique)} "
                f"min {min(self.values):.4f} max {max(self.values):.4f} mean {self.mean:.4f} "
                f"std {self.std:.4f} skew {self.skew:.4f} variance {self.variance:.4f}"
        )

    @property
    def result_full(self) -> str:
        if not self.values:
            return f"{self.label} has no values"
        if self.count == 1:
            return f"{self.label} value {self.values[0]:.4f}"
        return (f"{self.label} count {self.count} range {self.range:.4f} unique {len(self.unique)} "
                f"min {min(self.values):.4f} max {max(self.values):.4f} mean {self.mean:.4f} "
                f"std {self.std:.4f} median {self.median:.4f} mode {self.mode:.4f} skew {self.skew:.4f} "
                f"variance {self.variance:.4f} transform {self.transform} mean_t {self.mean:.4f} std_t "
                f"{self.std_t:.4f} type {self.type_name}")

    @property
    def results(self) -> dict[str, Union[str, int, float]]:
        if not self.values:
            return {"label": self.label, "count": 0}
        d: dict[str, Union[str, int, float]] = {
            "name": self.label,
            "count": self.count,
            "range": self.range,
            "unique": len(self.unique),
            "min": self.min,
            "max": self.max,
            "mean": self.mean,
            "std": self.std,
            "median": self.median,
            "mode": self.mode,
            "skew": self.skew,
            "variance": self.variance,
            "transform": self.transform,
            "mean_t": self.mean_t,
            "std_t": self.std_t,
            "type": self.type_name
        }
        return d

    @property
    def skew(self) -> float:
        if not self.cached:
            self._build_cache()
        return self._skew

    @property
    def std(self) -> float:
        return float(math.sqrt(self.variance))

    @property
    def std_t(self) -> float:
        if not self.cached:
            self._build_cache()
        return self._std_t

    @property
    def transform(self) -> str:
        if not self.cached:
            self._build_cache()
        return self._transform

    @property
    def type(self) -> type:
        return type(self.values[0]) if self.values else float

    @property
    def type_name(self) -> str:
        return self.type.__name__

    @property
    def unique(self) -> tuple[float, ...]:
        if not self.cached:
            self._build_cache()
        return self._unique

    @property
    def unique_set(self) -> set[float]:
        if not self.cached:
            self._build_cache()
        return self._unique_set

    @property
    def variance(self) -> float:
        if not self.cached:
            self._build_cache()
        return self._variance
    # Convenience helpers for external callers (optional)

    def to_model_space(self, x: float) -> float:
        if not self.cached:
            self._build_cache()
        return self._to_model_space(x)

    def from_model_space(self, x_t: float) -> float:
        if not self.cached:
            self._build_cache()
        return self._from_model_space(x_t)
