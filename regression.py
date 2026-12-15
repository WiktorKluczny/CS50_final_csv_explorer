# TO RUN: .venv\Scripts\python app.py
import warnings

import numpy as np
from scipy.optimize import curve_fit


def linear(x, a, b):
    return a * x + b

def quadratic(x, a, b, c):
    return a * x**2 + b * x + c

def exponential(x, a, b):
    return a * np.exp(b * x)

def logistic(x, L, k, x0):
    return L / (1 + np.exp(-k * (x - x0)))

def sine(x, a, w, p, d):
    return a * np.sin(w * x + p) + d


def sine_guess(t, y):
    """Estimate frequency (FFT), then amplitude, phase and offset."""
    order = np.argsort(t)
    even_t = np.linspace(t.min(), t.max(), len(t))
    even_y = np.interp(even_t, t[order], y[order])
    size = 8 * len(t)                      
    power = np.abs(np.fft.rfft(even_y - even_y.mean(), size))
    freq = np.fft.rfftfreq(size, even_t[1] - even_t[0])
    w = 2 * np.pi * freq[1:][np.argmax(power[1:])]
    basis = np.column_stack([np.sin(w * t), np.cos(w * t), np.ones_like(t)])
    s, c, d = np.linalg.lstsq(basis, y, rcond=None)[0]
    return [np.hypot(s, c), w, np.arctan2(c, s), d]


def fit_regression(x, y):
    """Return the best model (values at every x), or None if nothing fits."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 6 or np.ptp(x[ok]) == 0 or np.ptp(y[ok]) == 0:
        return None

    center, scale = x[ok].mean(), x[ok].std()
    t_all = (x - center) / scale
    t, yy = t_all[ok], y[ok]
    n = len(t)
    ss_tot = np.sum((yy - yy.mean()) ** 2)

    candidates = [
        ("linear", linear, [0, yy.mean()]),
        ("quadratic", quadratic, [0, 0, yy.mean()]),
        ("exponential", exponential, [yy.mean(), 0.1]),
        ("logistic", logistic, [yy.max(), 1, 0]),
        ("sine", sine, sine_guess(t, yy)),
    ]

    best = None
    for name, func, p0 in candidates:
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                params, _ = curve_fit(func, t, yy, p0=p0, maxfev=5000)
                ss_res = np.sum((yy - func(t, *params)) ** 2)
        except (RuntimeError, ValueError):
            continue
        # a sine with under one period only imitates other curves
        if name == "sine" and abs(params[1]) * np.ptp(t) < 2 * np.pi:
            continue
        if not np.isfinite(ss_res):
            continue
        # BIC penalises extra parameters; lower is better
        k = len(params)
        bic = n * np.log(max(ss_res, 1e-12 * ss_tot) / n) + k * np.log(n)
        if best is None or bic < best["bic"]:
            best = {"name": name, "bic": bic, "r2": float(1 - ss_res / ss_tot),
                    "params": params, "center": center, "scale": scale,
                    "y": func(t_all, *params)}
    return best


def num(value):
    """Number with 4 significant digits, no 'e' notation for normal sizes."""
    return f"{value:.4g}"


def signed(value):
    """' + 3.2' or ' - 3.2' for the inside of a formula."""
    return f" - {num(abs(value))}" if value < 0 else f" + {num(value)}"


def describe(fit, var="x"):
    """The fitted function written in the original x (not the scaled t)."""
    p, c, s = fit["params"], fit["center"], fit["scale"]
    name = fit["name"]
    if name == "linear":
        a, b = p
        m = a / s
        return f"f({var}) = {num(m)}·{var}{signed(b - m * c)}"
    if name == "quadratic":
        a, b, d = p
        a2, b2 = a / s**2, b / s
        return (f"f({var}) = {num(a2)}·{var}²{signed(b2 - 2 * a2 * c)}·{var}"
                f"{signed(a2 * c**2 - b2 * c + d)}")
    if name == "exponential":
        a, b = p
        k = b / s
        return f"f({var}) = {num(a * np.exp(-k * c))}·e^({num(k)}·{var})"
    if name == "logistic":
        L, k, x0 = p
        return (f"f({var}) = {num(L)} / (1 + e^(-{num(k / s)}·({var}"
                f"{signed(-(c + x0 * s))})))")
    # sine
    a, w, phase, d = p
    if a < 0:                       # keep the amplitude positive
        a, phase = -a, phase + np.pi
    w2 = w / s
    phase = (phase - w * c / s + np.pi) % (2 * np.pi) - np.pi
    return f"f({var}) = {num(a)}·sin({num(w2)}·{var}{signed(phase)}){signed(d)}"