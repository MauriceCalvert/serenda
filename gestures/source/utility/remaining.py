import math
import warnings
import numpy as np
from scipy.optimize import fsolve # pip install scipy --break-system-packages
from datetime import timedelta
from typing import Tuple, Callable, List
import matplotlib.pyplot as plt #  pip install matplotlib
test_times = [48.5, 118.5, 188.5, 258.5, 328.5, 398.5, 468.5, 538.5, 608.5]
test_losses = [0.8672, 0.4198, 0.2257, 0.1397, 0.0991, 0.0779, 0.0670, 0.0594, 0.0541]

def remaining(
    test_times: list[float],
    test_losses: list[float]
) -> Tuple[Callable[[np.ndarray], np.ndarray], Tuple[float, float, float]]:
    if len(test_times) != len(test_losses):
        raise ValueError("test_times and test_losses must have same length")
    if len(test_times) < 3:
        raise ValueError("Need at least 3 data points for exponential fitting")
    x: np.ndarray = np.array(test_times)
    y: np.ndarray = np.array(test_losses)
    mid_idx: int = len(x) // 2
    x0, x1, x2 = x[0], x[mid_idx], x[-1]
    y0, y1, y2 = y[0], y[mid_idx], y[-1]
    if abs(x2 - x0) < 1e-10:
        raise ValueError("Time range too small for fitting")

    def equations(p: np.ndarray) -> list[float]:
        a, b, c = p
        return [
            a * np.exp(-b * x0) + c - y0,
            a * np.exp(-b * x1) + c - y1,
            a * np.exp(-b * x2) + c - y2
        ]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        initial_guess: list[float] = [y0 - y2, 1.0 / (x2 - x0), y2]
        try:
            solution: np.ndarray = fsolve(equations, x0=initial_guess)
            a, b, c = solution
        except:
            return lambda x_input: np.zeros_like(x_input), (0.0, 0.0, 0.0)

    def fitted_curve(x_input: np.ndarray) -> np.ndarray:
        return a * np.exp(-b * x_input) + c
    return fitted_curve, (a, b, c)

def time_remaining(
    test_times: list[float],
    test_losses: list[float],
    slope: float
) -> Tuple[int, float]:
    assert slope < 0, f"Slope {slope} must be negative"
    try:
        fitted_func, (a, b, c) = remaining(test_times, test_losses)
    except ValueError:
        return 0, -99
    if not math.isfinite(b) or b <= 0:
        return 0, -99
    if a * b <= 0:
        return 0, -99
    t_est: float = -np.log(-slope / (a * b)) / b
    t_est_minutes: float = max(0, t_est)
    eta: timedelta = timedelta(minutes=t_est_minutes)
    if len(test_times) > 50:
        window_size: int = 50
        recent_times = test_times[-window_size:]
        recent_losses = test_losses[-window_size:]
        # Use relative times from the first point in window
        t0: float = recent_times[0]
        rel_times: list[float] = [t - t0 for t in recent_times]
        # Linear regression over the window
        n: int = len(rel_times)
        sum_t: float = sum(rel_times)
        sum_loss: float = sum(recent_losses)
        sum_t2: float = sum(t * t for t in rel_times)
        sum_t_loss: float = sum(t * loss for t, loss in zip(rel_times, recent_losses))
        denominator: float = n * sum_t2 - sum_t * sum_t
        if abs(denominator) > 1e-10:
            current_slope: float = (n * sum_t_loss - sum_t * sum_loss) / denominator
        else:
            current_slope: float = -99
    else:
        current_slope: float = -99
    return int(eta.total_seconds()), current_slope

def main() -> None:
    fitted_func, (a, b, c) = remaining(test_times, test_losses)
    print(f"Fitted parameters: a={a:.6g}, b={b:.6g}, c={c:.6g}")
    print(f"Exponential model: loss(t) = {a:.6g} * exp(-{b:.6g} * t) + {c:.6g}")
    print()
    # Test predictions on sample points
    print("Comparison of actual vs predicted losses:")
    print("Time(min)  Actual    Predicted  Error")
    print("-" * 40)
    for i, (time, actual_loss) in enumerate(zip(test_times, test_losses)):
        predicted_loss = fitted_func(np.array([time]))[0]
        error = abs(actual_loss - predicted_loss)
        print(f"{time:8.1f}  {actual_loss:.4f}    {predicted_loss:.4f}     {error:.4f}")
    print()
    # Test time remaining predictions for different slopes
    test_slopes = [-0.1, -0.01, -0.001]
    print("Time remaining estimates:")
    print("Target Slope    ETA (seconds)    ETA (hours)")
    print("-" * 50)
    for slope in test_slopes:
        eta_seconds, actual_slope = time_remaining(test_times, test_losses, slope)
        eta_hours = eta_seconds / 3600
        print(f"{slope:11.5f}    {eta_seconds:11d}    {eta_hours:9.2f}")
    print()
    # Plot the results
    plt.figure(figsize=(12, 5))
    # Plot 1: Loss curve fitting
    plt.subplot(1, 2, 1)
    t_plot = np.linspace(0, max(test_times) * 1.2, 100)
    loss_plot = fitted_func(t_plot)
    plt.plot(test_times, test_losses, 'ro', label='Actual data', markersize=8)
    plt.plot(t_plot, loss_plot, 'b-', label=f'Fitted: {a:.3f}*exp(-{b:.4f}*t)+{c:.3f}')
    plt.xlabel('Time (minutes)')
    plt.ylabel('Loss')
    plt.title('Exponential Loss Curve Fitting')
    plt.legend()
    plt.grid(True, alpha=0.3)
    # Plot 2: Derivative (slope) over time
    plt.subplot(1, 2, 2)
    derivative = -a * b * np.exp(-b * t_plot)
    plt.plot(t_plot, derivative, 'g-', label='Loss derivative')
    plt.axhline(y=-0.001, color='r', linestyle='--', alpha=0.7, label='Slope = -0.001')
    plt.axhline(y=-0.0001, color='orange', linestyle='--', alpha=0.7, label='Slope = -0.0001')
    plt.xlabel('Time (minutes)')
    plt.ylabel('Loss Derivative (slope)')
    plt.title('Rate of Loss Change Over Time')
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    main()
