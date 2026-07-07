import numpy as np
from typing import Callable, Tuple

IterFunc = Callable[[complex, float, float, float, Callable], complex]

ROOTS = np.exp(1j * np.arange(6) * np.pi / 3.0)


def W(u: complex) -> complex:
    return u ** 6 - 1

def W_prime(u: complex) -> complex:
    return 6 * u ** 5

def Y(u: complex) -> complex:
    wp = W_prime(u)
    if wp == 0 or u == 0:
        return np.nan
    val = u - W(u) / wp
    return val if np.isfinite(val) else np.nan


def picard_step(un, rho, psi, eta, Y_op):
    return Y_op(un)

def mann_step(un, rho, psi, eta, Y_op):
    return (1 - rho) * un + rho * Y_op(un)

def ishikawa_step(un, rho, psi, eta, Y_op):
    yn = (1 - psi) * un + psi * Y_op(un)
    return (1 - rho) * un + rho * Y_op(yn)

def noor_step(un, rho, psi, eta, Y_op):
    wn = (1 - eta) * un + eta * Y_op(un)
    yn = (1 - psi) * un + psi * Y_op(wn)
    return (1 - rho) * un + rho * Y_op(yn)

def agarwal_step(un, rho, psi, eta, Y_op):
    Yun = Y_op(un)
    yn = (1 - psi) * un + psi * Yun
    return (1 - rho) * Yun + rho * Y_op(yn)

def abbas_step(un, rho, psi, eta, Y_op):
    Yun = Y_op(un)
    wn = (1 - eta) * un + eta * Yun
    Ywn = Y_op(wn)
    yn = (1 - psi) * Yun + psi * Ywn
    return (1 - rho) * Y_op(yn) + rho * Ywn

def thakur_step(un, rho, psi, eta, Y_op):
    wn = (1 - eta) * un + eta * Y_op(un)
    yn = (1 - psi) * wn + psi * Y_op(wn)
    return (1 - rho) * Y_op(un) + rho * Y_op(yn)

def sahu_step(un, rho, psi, eta, Y_op):
    wn = (1 - eta) * un + eta * Y_op(un)
    Ywn = Y_op(wn)
    yn = (1 - psi) * wn + psi * Ywn
    return (1 - rho) * Ywn + rho * Y_op(yn)

def picard_mann_step(un, rho, psi, eta, Y_op):
    yn = (1 - psi) * un + psi * Y_op(un)
    return Y_op(yn)

def picard_noor_step(un, rho, psi, eta, Y_op):
    wn = (1 - eta) * un + eta * Y_op(un)
    yn = (1 - psi) * un + psi * Y_op(wn)
    zn = (1 - rho) * un + rho * Y_op(yn)
    return Y_op(zn)

def picard_ishikawa_step(un, rho, psi, eta, Y_op):
    yn = (1 - psi) * un + psi * Y_op(un)
    zn = (1 - rho) * un + rho * Y_op(yn)
    return Y_op(zn)

def picard_s_step(un, rho, psi, eta, Y_op):
    Yun = Y_op(un)
    wn = (1 - eta) * un + eta * Yun
    yn = (1 - psi) * Yun + psi * Y_op(wn)
    return Y_op(yn)

def m_iteration_step(un, rho, psi, eta, Y_op):
    Yun = Y_op(un)
    wn = (1 - eta) * un + eta * Yun
    yn = (1 - psi) * Y_op(wn) + psi * un
    return (1 - rho) * Y_op(yn) + rho * Yun

def picard_abbas_step(un, rho, psi, eta, Y_op):
    Yun = Y_op(un)
    wn = (1 - eta) * un + eta * Yun
    Ywn = Y_op(wn)
    yn = (1 - psi) * Yun + psi * Ywn
    zn = (1 - rho) * Y_op(yn) + rho * Ywn
    return Y_op(zn)

def cr_step(un, rho, psi, eta, Y_op):
    Yun = Y_op(un)
    yn = Y_op((1 - psi) * un + psi * Yun)
    zn = Y_op((1 - eta) * un + eta * yn)
    return Y_op((1 - rho) * zn + rho * yn)

def general_hybrid_step(un, rho, psi, eta, Y_op):
    pn = (1 - psi) * un + psi * Y_op(un)
    qn = (1 - eta) * un + eta * Y_op(pn)
    return (1 - rho) * Y_op(qn) + rho * Y_op(pn)

def viscosity_step(un, rho, psi, eta, Y_op):
    Yun = Y_op(un)
    anchor = (1 - eta) * Yun + eta * un
    yn = (1 - psi) * anchor + psi * Yun
    return (1 - rho) * Y_op(yn) + rho * anchor

def hk_step(un, rho, psi, eta, Y_op):
    ui = (1 - rho) * un + rho * Y_op(un)
    vi = (1 - psi) * ui + psi * Y_op(Y_op(ui))
    return Y_op(vi)


def solve_for_root(
    u0: complex,
    roots: np.ndarray,
    iter_func: IterFunc,
    params: dict,
    max_iters: int,
    tol: float,
) -> Tuple[int, int]:
    rho, psi, eta = params["rho"], params["psi"], params["eta"]
    un = u0

    for n in range(max_iters):
        try:
            un_next = iter_func(un, rho, psi, eta, Y)
        except Exception:
            return -1, max_iters

        try:
            if un_next is None or np.isnan(un_next) or np.isinf(un_next) or abs(un_next) > 1e10:
                return -1, max_iters
        except Exception:
            return -1, max_iters

        if abs(W(un_next)) < tol:
            return int(np.argmin(np.abs(un_next - roots))), n + 1

        un = un_next

    return -1, max_iters


def generate_image(
    iter_func: IterFunc,
    params: dict,
    size: int = 500,
    K: int = 45,
    epsilon: float = 0.001,
    randomize_colors: bool = False,
    apply_speed_variation: bool = True,
    background_rgb: Tuple[float, float, float] = (0.08, 0.08, 0.12),
    progress_callback: Callable[[int], None] = None,
    cancel_flag: "list[bool] | None" = None,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    from matplotlib.colors import hsv_to_rgb

    rho, psi, eta = params["rho"], params["psi"], params["eta"]
    real_vals = np.linspace(-2.0, 2.0, size)
    imag_vals = np.linspace(-2.0, 2.0, size)

    root_map = np.full((size, size), -1, dtype=np.int32)
    iter_map = np.full((size, size), K, dtype=np.int32)

    for row_idx, imag_part in enumerate(imag_vals):
        if cancel_flag is not None and cancel_flag[0]:
            break

        for col_idx, real_part in enumerate(real_vals):
            un = real_part + imag_part * 1j
            for n in range(K):
                try:
                    un_next = iter_func(un, rho, psi, eta, Y)
                except Exception:
                    un_next = np.nan

                try:
                    bad = (
                        un_next is None
                        or np.isnan(un_next)
                        or np.isinf(un_next)
                        or abs(un_next) > 1e10
                    )
                except Exception:
                    bad = True

                if bad:
                    break

                if abs(W(un_next)) < epsilon:
                    root_map[row_idx, col_idx] = int(np.argmin(np.abs(un_next - ROOTS)))
                    iter_map[row_idx, col_idx] = n + 1
                    break

                un = un_next

        if progress_callback and row_idx % 10 == 0:
            progress_callback(int(row_idx / size * 100))

    if randomize_colors:
        import random
        hues = np.array(random.sample(np.linspace(0.0, 1.0, 360, endpoint=False).tolist(), 6))
    else:
        hues = np.array([0.0, 0.12, 0.25, 0.45, 0.65, 0.85])

    image = np.full((size, size, 3), background_rgb, dtype=np.float32)

    converged_mask = root_map >= 0
    normalized_speed = np.zeros((size, size), dtype=np.float32)
    if np.any(converged_mask):
        normalized_speed[converged_mask] = (
            np.log(K + 1 - iter_map[converged_mask]) / np.log(K + 1)
        )

    hsv_buf = np.zeros((size, size, 3), dtype=np.float32)
    for root_idx in range(6):
        mask = root_map == root_idx
        if not np.any(mask):
            continue
        hsv_buf[:, :, :] = 0.0
        hsv_buf[mask, 0] = hues[root_idx]
        hsv_buf[mask, 1] = 1.0
        hsv_buf[mask, 2] = normalized_speed[mask] if apply_speed_variation else 0.95
        image[mask] = hsv_to_rgb(hsv_buf)[mask]

    if progress_callback:
        progress_callback(100)

    return image, root_map, iter_map


METHODS = {
    "Picard":          picard_step,
    "Mann":            mann_step,
    "Ishikawa":        ishikawa_step,
    "Noor":            noor_step,
    "Agarwal":         agarwal_step,
    "Abbas–Nazir":     abbas_step,
    "Thakur":          thakur_step,
    "S-Iteration":     sahu_step,
    "Picard–Mann":     picard_mann_step,
    "Picard–Noor":     picard_noor_step,
    "Picard–Ishikawa": picard_ishikawa_step,
    "Picard–S":        picard_s_step,
    "M-Iteration":     m_iteration_step,
    "Picard–Abbas":    picard_abbas_step,
    "CR":              cr_step,
    "General Hybrid":  general_hybrid_step,
    "Viscosity":       viscosity_step,
    "HK-Method":       hk_step,
}

PARAM_SETS = {
    "Default  (ρ=0.03 / ψ=0.06 / η=0.06)":    {"rho": 0.03, "psi": 0.06, "eta": 0.06},
    "Balanced (ρ=0.60 / ψ=0.60 / η=0.60)":    {"rho": 0.60, "psi": 0.60, "eta": 0.60},
    "Aggressive (ρ=0.90 / ψ=0.90 / η=0.90)":  {"rho": 0.90, "psi": 0.90, "eta": 0.90},
}

