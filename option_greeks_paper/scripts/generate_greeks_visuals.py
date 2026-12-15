"""
Black-Scholes-Merton Greeks Engine & Publication-Grade Chart Generator
Author: Dr. Tanuj Kumar Yadav, Ph.D. (Commerce)
Market Reference: NSE Nifty 50 (Dec 2026) | Spot ~25,930 | Lot Size = 65 | r = 6.50%, q = 1.20%

Generates:
  1. Exact analytical first- and second-order Greeks (Delta, Gamma, Theta, Vega, Rho, Vanna, Charm, Vomma)
     verified against central finite differences.
  2. Computed scenario metrics saved to ../data/computed_greeks_scenarios.json.
  3. Six 300-DPI publication charts saved to ../charts/.
"""

import json
from pathlib import Path
import numpy as np
from scipy.stats import norm
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

# ---------------------------------------------------------------------------
# Directories & Style Setup
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
CHARTS_DIR = BASE_DIR / "charts"
DATA_DIR = BASE_DIR / "data"
CHARTS_DIR.mkdir(parents=True, exist_ok=True)
DATA_DIR.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.titlesize": 12.5,
    "axes.titleweight": "bold",
    "axes.labelsize": 10.5,
    "axes.labelweight": "bold",
    "axes.edgecolor": "#1E293B",
    "axes.linewidth": 1.0,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
    "figure.facecolor": "#FFFFFF",
    "axes.facecolor": "#FAFAF8",
    "legend.framealpha": 0.92,
    "legend.edgecolor": "#CBD5E1",
})

INK = "#0F172A"
GREEN = "#15803D"
AMBER = "#B45309"
RED = "#B91C1C"
BLUE = "#1D4ED8"
SLATE = "#475569"

SPOT_REF = 25930.0
LOT_SIZE = 65
R = 0.065
Q = 0.012
VIX_NORMAL = 0.15


# ---------------------------------------------------------------------------
# Analytical Black-Scholes-Merton Engine
# ---------------------------------------------------------------------------
def bsm_greeks(S: float, K: float, T: float, r: float, q: float, sigma: float, opt_type: str = "put"):
    """
    Compute exact BSM price and first-/second-order Greeks for European index options.
    Units:
      - price: INR per unit of Nifty
      - delta: dV/dS (dimensionless)
      - gamma: d2V/dS2 (per 1-point index move)
      - theta_day: dV/dt per calendar day (1/365 year)
      - vega_1pct: dV/d(sigma in %) per 1 percentage point (0.01) IV change
      - rho_1pct: dV/d(r in %) per 1 percentage point (0.01) rate change
      - vanna_1pct: d(Delta)/d(sigma in %) per 1 percentage point (0.01) IV change
      - charm_day: d(Delta)/dt per calendar day (delta change as 1 day passes)
      - vomma_1pct: d(vega_1pct)/d(sigma in %) per 1 percentage point IV change
    """
    T = max(float(T), 1e-6)
    sqrtT = np.sqrt(T)
    d1 = (np.log(S / K) + (r - q + 0.5 * sigma ** 2) * T) / (sigma * sqrtT)
    d2 = d1 - sigma * sqrtT

    disc_q = np.exp(-q * T)
    disc_r = np.exp(-r * T)
    pdf_d1 = norm.pdf(d1)

    if opt_type.lower() == "call":
        price = S * disc_q * norm.cdf(d1) - K * disc_r * norm.cdf(d2)
        delta = disc_q * norm.cdf(d1)
        theta_ann = (
            -(S * disc_q * pdf_d1 * sigma) / (2.0 * sqrtT)
            - r * K * disc_r * norm.cdf(d2)
            + q * S * disc_q * norm.cdf(d1)
        )
        rho_raw = K * T * disc_r * norm.cdf(d2)
        charm_ann = q * disc_q * norm.cdf(d1) - disc_q * pdf_d1 * (
            (2.0 * (r - q) * T - d2 * sigma * sqrtT) / (2.0 * T * sigma * sqrtT)
        )
    else:
        price = K * disc_r * norm.cdf(-d2) - S * disc_q * norm.cdf(-d1)
        delta = disc_q * (norm.cdf(d1) - 1.0)
        theta_ann = (
            -(S * disc_q * pdf_d1 * sigma) / (2.0 * sqrtT)
            + r * K * disc_r * norm.cdf(-d2)
            - q * S * disc_q * norm.cdf(-d1)
        )
        rho_raw = -K * T * disc_r * norm.cdf(-d2)
        charm_ann = -q * disc_q * norm.cdf(-d1) - disc_q * pdf_d1 * (
            (2.0 * (r - q) * T - d2 * sigma * sqrtT) / (2.0 * T * sigma * sqrtT)
        )

    gamma = (disc_q * pdf_d1) / (S * sigma * sqrtT)
    vega_raw = S * disc_q * pdf_d1 * sqrtT
    vanna_raw = -disc_q * pdf_d1 * (d2 / sigma)
    vomma_raw = vega_raw * (d1 * d2 / sigma)

    return {
        "price": float(price),
        "d1": float(d1),
        "d2": float(d2),
        "nd2_prob": float(norm.cdf(d2) if opt_type.lower() == "call" else norm.cdf(-d2)),
        "delta": float(delta),
        "gamma": float(gamma),
        "theta_day": float(theta_ann / 365.0),
        "vega_1pct": float(vega_raw * 0.01),
        "rho_1pct": float(rho_raw * 0.01),
        "vanna_1pct": float(vanna_raw * 0.01),
        "charm_day": float(charm_ann / 365.0),
        "vomma_1pct": float(vomma_raw * 0.0001),
    }


def verify_greeks_numerically():
    """Verify all 8 analytical Greeks against central finite differences."""
    S, K, T, sig = 25930.0, 25500.0, 30.0 / 365.0, 0.15
    for otype in ("call", "put"):
        g = bsm_greeks(S, K, T, R, Q, sig, otype)
        dS, dT, dSig, dR = 1.0, 1e-5, 1e-4, 1e-4

        p_up = bsm_greeks(S + dS, K, T, R, Q, sig, otype)["price"]
        p_dn = bsm_greeks(S - dS, K, T, R, Q, sig, otype)["price"]
        p_0 = g["price"]
        fd_delta = (p_up - p_dn) / (2 * dS)
        fd_gamma = (p_up - 2 * p_0 + p_dn) / (dS ** 2)

        fd_theta = (
            bsm_greeks(S, K, T - dT, R, Q, sig, otype)["price"]
            - bsm_greeks(S, K, T + dT, R, Q, sig, otype)["price"]
        ) / (2 * dT) / 365.0

        fd_vega = (
            bsm_greeks(S, K, T, R, Q, sig + dSig, otype)["price"]
            - bsm_greeks(S, K, T, R, Q, sig - dSig, otype)["price"]
        ) / (2 * dSig) * 0.01

        fd_rho = (
            bsm_greeks(S, K, T, R + dR, Q, sig, otype)["price"]
            - bsm_greeks(S, K, T, R - dR, Q, sig, otype)["price"]
        ) / (2 * dR) * 0.01

        fd_vanna = (
            bsm_greeks(S, K, T, R, Q, sig + dSig, otype)["delta"]
            - bsm_greeks(S, K, T, R, Q, sig - dSig, otype)["delta"]
        ) / (2 * dSig) * 0.01

        fd_charm = (
            bsm_greeks(S, K, T - dT, R, Q, sig, otype)["delta"]
            - bsm_greeks(S, K, T + dT, R, Q, sig, otype)["delta"]
        ) / (2 * dT) / 365.0

        fd_vomma = (
            bsm_greeks(S, K, T, R, Q, sig + dSig, otype)["vega_1pct"]
            - bsm_greeks(S, K, T, R, Q, sig - dSig, otype)["vega_1pct"]
        ) / (2 * dSig) * 0.01

        assert np.isclose(g["delta"], fd_delta, atol=1e-5), f"{otype} delta mismatch"
        assert np.isclose(g["gamma"], fd_gamma, atol=1e-7), f"{otype} gamma mismatch"
        assert np.isclose(g["theta_day"], fd_theta, atol=1e-4), f"{otype} theta mismatch"
        assert np.isclose(g["vega_1pct"], fd_vega, atol=1e-4), f"{otype} vega mismatch"
        assert np.isclose(g["rho_1pct"], fd_rho, atol=1e-4), f"{otype} rho mismatch"
        assert np.isclose(g["vanna_1pct"], fd_vanna, atol=1e-6), f"{otype} vanna mismatch"
        assert np.isclose(g["charm_day"], fd_charm, atol=1e-6), f"{otype} charm mismatch"
        assert np.isclose(g["vomma_1pct"], fd_vomma, atol=1e-4), f"{otype} vomma mismatch"
    print("All 8 analytical BSM Greeks verified against finite differences (Call & Put).")


# ---------------------------------------------------------------------------
# Strategy Calculations & Worked Scenarios
# ---------------------------------------------------------------------------
def compute_all_scenarios():
    """Compute exact figures for worked examples and Strategy Lab case studies."""
    # 1) Strike Comparison Table at S = 25,930, VIX = 15.0%, 30 DTE
    strikes_30dte = []
    for k in [24800, 25000, 25300, 25600, 25950, 26300, 26600, 27000]:
        c = bsm_greeks(SPOT_REF, k, 30 / 365, R, Q, VIX_NORMAL, "call")
        p = bsm_greeks(SPOT_REF, k, 30 / 365, R, Q, VIX_NORMAL, "put")
        strikes_30dte.append({"strike": k, "call": c, "put": p})

    # 2) First-order Greek benchmarks across DTE (7, 30, 90) at ATM 25,950 & 20-delta Put
    dte_comparison = {}
    for dte in [7, 30, 90]:
        atm_call = bsm_greeks(SPOT_REF, 25950, dte / 365, R, Q, VIX_NORMAL, "call")
        atm_put = bsm_greeks(SPOT_REF, 25950, dte / 365, R, Q, VIX_NORMAL, "put")
        # Find nearest 50-pt strike for ~20-delta put
        best_k = min(
            range(23000, 26000, 50),
            key=lambda k: abs(abs(bsm_greeks(SPOT_REF, k, dte / 365, R, Q, VIX_NORMAL, "put")["delta"]) - 0.20),
        )
        p20 = bsm_greeks(SPOT_REF, best_k, dte / 365, R, Q, VIX_NORMAL, "put")
        dte_comparison[str(dte)] = {
            "atm_25950_call": atm_call,
            "atm_25950_put": atm_put,
            "put_20delta_strike": best_k,
            "put_20delta": p20,
        }

    # 3) Scenario 1: Positional 90-Day Bull Put Spread (65 Qty)
    # Entry: Spot = 25,930, IV = 14.5%, DTE = 90
    # Short 25,000 PE / Long 24,200 PE (800-pt wide)
    s1_iv_entry = 0.145
    s1_dte_entry = 90
    sp_entry = bsm_greeks(SPOT_REF, 25000, s1_dte_entry / 365, R, Q, s1_iv_entry, "put")
    lp_entry = bsm_greeks(SPOT_REF, 24200, s1_dte_entry / 365, R, Q, s1_iv_entry, "put")

    net_entry_per_unit = {
        "price": sp_entry["price"] - lp_entry["price"],
        "delta": -sp_entry["delta"] + lp_entry["delta"],  # short put = positive delta
        "gamma": -sp_entry["gamma"] + lp_entry["gamma"],
        "theta_day": -sp_entry["theta_day"] + lp_entry["theta_day"],
        "vega_1pct": -sp_entry["vega_1pct"] + lp_entry["vega_1pct"],
        "rho_1pct": -sp_entry["rho_1pct"] + lp_entry["rho_1pct"],
        "vanna_1pct": -sp_entry["vanna_1pct"] + lp_entry["vanna_1pct"],
        "charm_day": -sp_entry["charm_day"] + lp_entry["charm_day"],
    }
    net_entry_lot = {k: v * LOT_SIZE for k, v in net_entry_per_unit.items()}
    s1_credit_lot = net_entry_per_unit["price"] * LOT_SIZE
    s1_max_loss_lot = (800.0 - net_entry_per_unit["price"]) * LOT_SIZE
    s1_breakeven = 25000.0 - net_entry_per_unit["price"]

    # Mid-trade stress test (Day 15 -> 75 DTE remaining): Nifty drops 800 pts to 25,130, VIX jumps 14.5% -> 21.5%
    s1_spot_stress = SPOT_REF - 800.0  # 25,130
    s1_iv_stress = 0.215
    s1_dte_stress = 75
    sp_stress = bsm_greeks(s1_spot_stress, 25000, s1_dte_stress / 365, R, Q, s1_iv_stress, "put")
    lp_stress = bsm_greeks(s1_spot_stress, 24200, s1_dte_stress / 365, R, Q, s1_iv_stress, "put")
    net_stress_per_unit = {
        "price": sp_stress["price"] - lp_stress["price"],
        "delta": -sp_stress["delta"] + lp_stress["delta"],
        "gamma": -sp_stress["gamma"] + lp_stress["gamma"],
        "theta_day": -sp_stress["theta_day"] + lp_stress["theta_day"],
        "vega_1pct": -sp_stress["vega_1pct"] + lp_stress["vega_1pct"],
        "vanna_1pct": -sp_stress["vanna_1pct"] + lp_stress["vanna_1pct"],
    }
    net_stress_lot = {k: v * LOT_SIZE for k, v in net_stress_per_unit.items()}
    s1_mtm_pnl_lot = (net_entry_per_unit["price"] - net_stress_per_unit["price"]) * LOT_SIZE

    # Adjustment: Convert to Iron Condor by selling 26,100 CE / buying 26,900 CE at 75 DTE, 21.5% IV, Spot 25,130
    sc_adj = bsm_greeks(s1_spot_stress, 26100, s1_dte_stress / 365, R, Q, s1_iv_stress, "call")
    lc_adj = bsm_greeks(s1_spot_stress, 26900, s1_dte_stress / 365, R, Q, s1_iv_stress, "call")
    call_credit_unit = sc_adj["price"] - lc_adj["price"]
    call_credit_lot = call_credit_unit * LOT_SIZE
    adj_net_delta_lot = net_stress_lot["delta"] + (-sc_adj["delta"] + lc_adj["delta"]) * LOT_SIZE
    adj_net_theta_lot = net_stress_lot["theta_day"] + (-sc_adj["theta_day"] + lc_adj["theta_day"]) * LOT_SIZE
    adj_net_vega_lot = net_stress_lot["vega_1pct"] + (-sc_adj["vega_1pct"] + lc_adj["vega_1pct"]) * LOT_SIZE

    scenario1 = {
        "entry": {
            "spot": SPOT_REF,
            "iv_pct": 14.5,
            "dte": s1_dte_entry,
            "short_put": sp_entry,
            "long_put": lp_entry,
            "net_per_unit": net_entry_per_unit,
            "net_per_lot": net_entry_lot,
            "credit_lot_inr": s1_credit_lot,
            "max_loss_lot_inr": s1_max_loss_lot,
            "breakeven": s1_breakeven,
        },
        "stress": {
            "spot": s1_spot_stress,
            "iv_pct": 21.5,
            "dte": s1_dte_stress,
            "short_put": sp_stress,
            "long_put": lp_stress,
            "net_per_unit": net_stress_per_unit,
            "net_per_lot": net_stress_lot,
            "mtm_pnl_lot_inr": s1_mtm_pnl_lot,
        },
        "adjustment_iron_condor": {
            "short_call_strike": 26100,
            "long_call_strike": 26900,
            "call_credit_per_unit": call_credit_unit,
            "call_credit_lot_inr": call_credit_lot,
            "combined_delta_lot": adj_net_delta_lot,
            "combined_theta_day_lot_inr": adj_net_theta_lot,
            "combined_vega_1pct_lot_inr": adj_net_vega_lot,
        },
    }

    # 4) Scenario 2: RBI Policy / Union Budget IV Crush Trap (ATM Call Buyer)
    # Pre-event (Monday close before Tuesday weekly expiry or 3-DTE before event):
    # Spot = 25,930 -> Buyer buys 1 lot (65 qty) ATM 25,950 CE at 3 DTE with elevated Event IV = 22.5%
    # Next morning (1 day passes -> 2 DTE remaining): Spot rallies +150 pts to 26,080,
    # BUT post-announcement IV crushes from 22.5% to 14.0% (-8.5 vol pts)!
    s2_dte_pre, s2_iv_pre = 3, 0.225
    s2_dte_post, s2_iv_post = 2, 0.140
    s2_spot_post = SPOT_REF + 150.0  # 26,080
    c_pre = bsm_greeks(SPOT_REF, 25950, s2_dte_pre / 365, R, Q, s2_iv_pre, "call")
    c_post = bsm_greeks(s2_spot_post, 25950, s2_dte_post / 365, R, Q, s2_iv_post, "call")

    # Step-by-step exact P&L attribution:
    # 1. Spot move only (keeping DTE=3, IV=22.5%) -> Delta + Gamma effect
    c_spot_only = bsm_greeks(s2_spot_post, 25950, s2_dte_pre / 365, R, Q, s2_iv_pre, "call")
    delta_est = c_pre["delta"] * 150.0
    gamma_est = 0.5 * c_pre["gamma"] * (150.0 ** 2)
    spot_exact = c_spot_only["price"] - c_pre["price"]
    # 2. Time decay (3 DTE -> 2 DTE at new spot, old IV)
    c_spot_time = bsm_greeks(s2_spot_post, 25950, s2_dte_post / 365, R, Q, s2_iv_pre, "call")
    theta_exact = c_spot_time["price"] - c_spot_only["price"]
    # 3. IV crush (22.5% -> 14.0% at new spot, new DTE)
    vega_crush_exact = c_post["price"] - c_spot_time["price"]
    total_pnl_unit = c_post["price"] - c_pre["price"]

    scenario2 = {
        "pre_event": {
            "spot": SPOT_REF,
            "strike": 25950,
            "dte": s2_dte_pre,
            "iv_pct": 22.5,
            "call": c_pre,
            "premium_paid_lot_inr": c_pre["price"] * LOT_SIZE,
        },
        "post_event": {
            "spot": s2_spot_post,
            "dte": s2_dte_post,
            "iv_pct": 14.0,
            "call": c_post,
            "exit_value_lot_inr": c_post["price"] * LOT_SIZE,
        },
        "attribution_per_unit": {
            "delta_first_order": delta_est,
            "gamma_second_order": gamma_est,
            "spot_move_total": spot_exact,
            "theta_1day_erosion": theta_exact,
            "vega_iv_crush": vega_crush_exact,
            "net_pnl_unit": total_pnl_unit,
        },
        "attribution_per_lot_inr": {
            "delta_first_order": delta_est * LOT_SIZE,
            "gamma_second_order": gamma_est * LOT_SIZE,
            "spot_move_total": spot_exact * LOT_SIZE,
            "theta_1day_erosion": theta_exact * LOT_SIZE,
            "vega_iv_crush": vega_crush_exact * LOT_SIZE,
            "net_pnl_lot": total_pnl_unit * LOT_SIZE,
            "pct_return_on_premium": (total_pnl_unit / c_pre["price"]) * 100.0,
        },
    }

    # 5) Scenario 3: ₹10,00,000 Portfolio Greek Budgeting (4 lots Nifty Iron Condors / Spreads)
    # 4 lots (260 qty) 60-DTE Nifty Iron Condor:
    # Short 25,000 PE / Long 24,300 PE & Short 26,900 CE / Long 27,600 CE at Spot 25,930, IV 15.0%
    dte_p = 60 / 365
    p_s = bsm_greeks(SPOT_REF, 25000, dte_p, R, Q, VIX_NORMAL, "put")
    p_l = bsm_greeks(SPOT_REF, 24300, dte_p, R, Q, VIX_NORMAL, "put")
    c_s = bsm_greeks(SPOT_REF, 26900, dte_p, R, Q, VIX_NORMAL, "call")
    c_l = bsm_greeks(SPOT_REF, 27600, dte_p, R, Q, VIX_NORMAL, "call")
    qty = 4 * LOT_SIZE  # 260 units
    ic_credit_unit = (p_s["price"] - p_l["price"]) + (c_s["price"] - c_l["price"])
    ic_delta_260 = ((-p_s["delta"] + p_l["delta"]) + (-c_s["delta"] + c_l["delta"])) * qty
    ic_gamma_260 = ((-p_s["gamma"] + p_l["gamma"]) + (-c_s["gamma"] + c_l["gamma"])) * qty
    ic_theta_260 = ((-p_s["theta_day"] + p_l["theta_day"]) + (-c_s["theta_day"] + c_l["theta_day"])) * qty
    ic_vega_260 = ((-p_s["vega_1pct"] + p_l["vega_1pct"]) + (-c_s["vega_1pct"] + c_l["vega_1pct"])) * qty

    scenario3 = {
        "capital_inr": 1000000,
        "lots": 4,
        "qty": qty,
        "dte": 60,
        "iv_pct": 15.0,
        "strikes": {"long_put": 24300, "short_put": 25000, "short_call": 26900, "long_call": 27600},
        "net_credit_per_unit": ic_credit_unit,
        "total_credit_4lots_inr": ic_credit_unit * qty,
        "portfolio_delta_shares": ic_delta_260,
        "portfolio_gamma_per_pt": ic_gamma_260,
        "portfolio_theta_day_inr": ic_theta_260,
        "portfolio_vega_1pct_inr": ic_vega_260,
        "theta_pct_of_capital_day": (ic_theta_260 / 1000000.0) * 100.0,
        "vega_pct_of_capital_per_1pt": (ic_vega_260 / 1000000.0) * 100.0,
    }

    # 6) Daily P&L attribution for Fig 5 (Monthly 30-DTE Nifty 25,300/24,700 Bull Put Spread, 1 lot = 65 qty)
    # Hypothetical turbulent trading day: Nifty drops 200 pts (25,930 -> 25,730), 1 day passes (30 -> 29 DTE), IV spikes +2.5% (15.0% -> 17.5%)
    f5_sp0 = bsm_greeks(SPOT_REF, 25300, 30 / 365, R, Q, 0.15, "put")
    f5_lp0 = bsm_greeks(SPOT_REF, 24700, 30 / 365, R, Q, 0.15, "put")
    f5_sp1 = bsm_greeks(SPOT_REF - 200, 25300, 29 / 365, R, Q, 0.175, "put")
    f5_lp1 = bsm_greeks(SPOT_REF - 200, 24700, 29 / 365, R, Q, 0.175, "put")

    # Spread entry credit & Greeks (short 25,300 PE - long 24,700 PE)
    d0 = (-f5_sp0["delta"] + f5_lp0["delta"]) * LOT_SIZE
    g0 = (-f5_sp0["gamma"] + f5_lp0["gamma"]) * LOT_SIZE
    th0 = (-f5_sp0["theta_day"] + f5_lp0["theta_day"]) * LOT_SIZE
    vg0 = (-f5_sp0["vega_1pct"] + f5_lp0["vega_1pct"]) * LOT_SIZE
    vn0 = (-f5_sp0["vanna_1pct"] + f5_lp0["vanna_1pct"]) * LOT_SIZE

    dS_f5, dV_f5 = -200.0, 2.5
    pnl_delta = d0 * dS_f5
    pnl_gamma = 0.5 * g0 * (dS_f5 ** 2)
    pnl_theta = th0 * 1.0
    pnl_vega = vg0 * dV_f5
    pnl_vanna_residual = ((f5_sp0["price"] - f5_lp0["price"]) - (f5_sp1["price"] - f5_lp1["price"])) * LOT_SIZE - (
        pnl_delta + pnl_gamma + pnl_theta + pnl_vega
    )
    pnl_total = ((f5_sp0["price"] - f5_lp0["price"]) - (f5_sp1["price"] - f5_lp1["price"])) * LOT_SIZE

    fig5_data = {
        "spread": "30-DTE Nifty 25,300/24,700 Bull Put Spread (1 Lot = 65 Qty)",
        "shock": "Spot -200 pts (25,930 -> 25,730), 1 Day Elapsed, IV +2.5% (15.0% -> 17.5%)",
        "delta_pnl": pnl_delta,
        "gamma_pnl": pnl_gamma,
        "theta_pnl": pnl_theta,
        "vega_pnl": pnl_vega,
        "vanna_higher_order": pnl_vanna_residual,
        "net_mtm_pnl": pnl_total,
    }

    summary = {
        "spot_ref": SPOT_REF,
        "lot_size": LOT_SIZE,
        "r": R,
        "q": Q,
        "vix_normal_pct": 15.0,
        "dte_comparison": dte_comparison,
        "strikes_30dte": strikes_30dte,
        "scenario1_90dte_bps": scenario1,
        "scenario2_iv_crush": scenario2,
        "scenario3_portfolio_budget": scenario3,
        "fig5_waterfall": fig5_data,
    }

    out_json = DATA_DIR / "computed_greeks_scenarios.json"
    out_json.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Saved computed Greeks scenarios -> {out_json}")
    return summary


# ---------------------------------------------------------------------------
# 6 High-Resolution Charts (300 DPI)
# ---------------------------------------------------------------------------
def make_fig1_delta_gamma(summary):
    strikes = np.linspace(24000, 28000, 161)
    dtes = [(7, "7-DTE (Weekly)", RED, "-"), (30, "30-DTE (Monthly)", BLUE, "--"), (90, "90-DTE (Quarterly)", GREEN, "-.")]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.6), dpi=300)
    fig.suptitle(
        "NIFTY 50 Call Delta & Gamma Strike Profiles Across Maturities (Spot = 25,930 | IV = 15.0%)",
        fontsize=13, fontweight="bold", color=INK, y=0.98
    )

    for dte, lbl, col, ls in dtes:
        deltas = [bsm_greeks(SPOT_REF, k, dte / 365, R, Q, VIX_NORMAL, "call")["delta"] for k in strikes]
        gammas = [bsm_greeks(SPOT_REF, k, dte / 365, R, Q, VIX_NORMAL, "call")["gamma"] * 10000 for k in strikes]
        ax1.plot(strikes, deltas, label=lbl, color=col, linestyle=ls, linewidth=2.2)
        ax2.plot(strikes, gammas, label=lbl, color=col, linestyle=ls, linewidth=2.2)

    ax1.axvline(SPOT_REF, color=INK, linestyle=":", linewidth=1.3, label="Spot (25,930)")
    ax1.axhline(0.50, color=SLATE, linestyle=":", linewidth=1.0, alpha=0.7)
    ax1.axhline(0.20, color=AMBER, linestyle=":", linewidth=1.1, alpha=0.8)
    ax1.annotate("20-Delta Zone\n(Credit Spread Target)", xy=(26650, 0.20), xytext=(26850, 0.34),
                 arrowprops=dict(arrowstyle="->", color=AMBER, lw=1.2), fontsize=8.5, color=AMBER, fontweight="bold")
    ax1.set_title("Panel A: Call Delta (Δ) vs. Strike Price", pad=10)
    ax1.set_xlabel("NIFTY Strike Price (₹)")
    ax1.set_ylabel("Call Delta (Δ)")
    ax1.set_ylim(-0.04, 1.04)
    ax1.xaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    ax1.legend(loc="upper right", fontsize=8.8)

    ax2.axvline(SPOT_REF, color=INK, linestyle=":", linewidth=1.3, label="Spot (25,930)")
    peak_7 = max(bsm_greeks(SPOT_REF, k, 7 / 365, R, Q, VIX_NORMAL, "call")["gamma"] * 10000 for k in strikes)
    ax2.annotate(
        f"7-DTE ATM Gamma Spike\n({peak_7:.2f} × 10⁻⁴ / pt)",
        xy=(SPOT_REF, peak_7), xytext=(24100, peak_7 * 0.82),
        arrowprops=dict(arrowstyle="->", color=RED, lw=1.2), fontsize=8.8, color=RED, fontweight="bold"
    )
    ax2.set_title("Panel B: Gamma (Γ × 10⁴) vs. Strike Price", pad=10)
    ax2.set_xlabel("NIFTY Strike Price (₹)")
    ax2.set_ylabel("Gamma (× 10⁻⁴ per Nifty Point)")
    ax2.xaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    ax2.legend(loc="upper right", fontsize=8.8)

    fig.text(
        0.5, 0.01,
        "Source: Author's BSM calculations (r = 6.50%, q = 1.20%, σ = 15.0%, NSE Lot Size = 65). Dr. Tanuj Kumar Yadav (2026).",
        ha="center", fontsize=8.5, color=SLATE, style="italic"
    )
    plt.tight_layout(rect=[0, 0.04, 1, 0.93])
    fig.savefig(CHARTS_DIR / "fig1_delta_gamma_strike_profiles.png", dpi=300)
    plt.close(fig)


def make_fig2_theta_decay():
    # Track ATM (25,950) & 20-Delta OTM Put (25,000) daily theta & remaining time value from 90 DTE down to 0.25 DTE (Tuesday afternoon)
    dtes = np.concatenate([np.linspace(90, 7, 84), np.linspace(6.5, 0.25, 26)])
    atm_theta_lot = [abs(bsm_greeks(SPOT_REF, 25950, d / 365, R, Q, VIX_NORMAL, "put")["theta_day"]) * LOT_SIZE for d in dtes]
    otm_theta_lot = [abs(bsm_greeks(SPOT_REF, 25000, d / 365, R, Q, VIX_NORMAL, "put")["theta_day"]) * LOT_SIZE for d in dtes]
    atm_prem_lot = [bsm_greeks(SPOT_REF, 25950, d / 365, R, Q, VIX_NORMAL, "put")["price"] * LOT_SIZE for d in dtes]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.6), dpi=300)
    fig.suptitle(
        "Non-Linear Theta Erosion & Tuesday Expiry Acceleration (1 Lot = 65 Units, Spot = 25,930)",
        fontsize=13, fontweight="bold", color=INK, y=0.98
    )

    ax1.plot(dtes, atm_theta_lot, color=RED, linewidth=2.4, label="ATM 25,950 PE |Θ| (₹/day/lot)")
    ax1.plot(dtes, otm_theta_lot, color=GREEN, linewidth=2.4, linestyle="--", label="OTM 25,000 PE |Θ| (₹/day/lot)")
    ax1.axvspan(0, 7, color="#FEE2E2", alpha=0.55, label="Final Weekly Zone (≤7 DTE)")
    ax1.axvspan(21, 45, color="#DCFCE7", alpha=0.45, label="Monthly Sweet Spot (45–21 DTE)")
    ax1.invert_xaxis()
    ax1.set_title("Panel A: Daily Theta Burn (₹ per Lot) vs. DTE", pad=10)
    ax1.set_xlabel("Days to Expiry (DTE → Tuesday Close)")
    ax1.set_ylabel("Daily Theta Decay (₹ / Lot / Day)")
    ax1.yaxis.set_major_formatter(mticker.StrMethodFormatter("₹{x:,.0f}"))
    ax1.annotate("Tuesday Expiry Cliff\nATM Burn > ₹5,000/day", xy=(0.5, atm_theta_lot[-2]), xytext=(26, atm_theta_lot[-2] * 0.78),
                 arrowprops=dict(arrowstyle="->", color=RED, lw=1.3), fontsize=8.8, color=RED, fontweight="bold")
    ax1.legend(loc="upper left", fontsize=8.5)

    # Panel B: % of Initial 90-Day Time Value Remaining
    pct_rem = np.array(atm_prem_lot) / atm_prem_lot[0] * 100.0
    ax2.plot(dtes, pct_rem, color=BLUE, linewidth=2.6, label="ATM 25,950 PE Value Remaining (%)")
    ax2.fill_between(dtes, pct_rem, 0, color=BLUE, alpha=0.10)
    for mark_d in [60, 30, 7]:
        idx = int(np.argmin(np.abs(dtes - mark_d)))
        ax2.scatter([dtes[idx]], [pct_rem[idx]], color=INK, zorder=5, s=42)
        ax2.annotate(f"{mark_d} DTE: {pct_rem[idx]:.1f}%", xy=(dtes[idx], pct_rem[idx]),
                     xytext=(dtes[idx] + 9, pct_rem[idx] + 5), fontsize=8.8, fontweight="bold", color=INK)
    ax2.invert_xaxis()
    ax2.set_title("Panel B: Non-Linear Time Value Erosion (1/√T Curve)", pad=10)
    ax2.set_xlabel("Days to Expiry (DTE → Tuesday Close)")
    ax2.set_ylabel("% of 90-DTE Option Value Remaining")
    ax2.set_ylim(0, 108)
    ax2.legend(loc="upper right", fontsize=8.8)

    fig.text(
        0.5, 0.01,
        "Source: Author's BSM time-decay model (NIFTY Spot 25,930, IV = 15.0%, Tuesday NSE expiry cycle). Dr. Tanuj Kumar Yadav (2026).",
        ha="center", fontsize=8.5, color=SLATE, style="italic"
    )
    plt.tight_layout(rect=[0, 0.04, 1, 0.93])
    fig.savefig(CHARTS_DIR / "fig2_theta_decay_tuesday_expiry.png", dpi=300)
    plt.close(fig)


def make_fig3_vega_iv_crush(summary):
    dtes = np.linspace(1, 90, 90)
    vega_atm = [bsm_greeks(SPOT_REF, 25950, d / 365, R, Q, VIX_NORMAL, "call")["vega_1pct"] * LOT_SIZE for d in dtes]
    vega_otm = [bsm_greeks(SPOT_REF, 25000, d / 365, R, Q, VIX_NORMAL, "put")["vega_1pct"] * LOT_SIZE for d in dtes]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.6), dpi=300)
    fig.suptitle(
        "Vega Term Structure & RBI Policy / Budget Day India VIX Crush Trap (1 Lot = 65 Qty)",
        fontsize=13, fontweight="bold", color=INK, y=0.98
    )

    ax1.plot(dtes, vega_atm, color=BLUE, linewidth=2.5, label="ATM 25,950 Strike Vega (₹ per +1% IV / Lot)")
    ax1.plot(dtes, vega_otm, color=GREEN, linewidth=2.3, linestyle="--", label="OTM 25,000 PE Vega (₹ per +1% IV / Lot)")
    for d_m in [7, 30, 90]:
        v_m = bsm_greeks(SPOT_REF, 25950, d_m / 365, R, Q, VIX_NORMAL, "call")["vega_1pct"] * LOT_SIZE
        ax1.scatter([d_m], [v_m], color=INK, zorder=5)
        xytext = (d_m - 15, v_m - 340) if d_m > 80 else (d_m + 3, v_m + 140)
        ax1.annotate(f"{d_m} DTE\n₹{v_m:,.0f}", xy=(d_m, v_m), xytext=xytext,
                     fontsize=8.5, fontweight="bold", color=INK)
    ax1.set_title("Panel A: Vega Exposure Scales with √T Across Maturities", pad=10)
    ax1.set_xlabel("Days to Expiry (DTE)")
    ax1.set_ylabel("Vega Exposure (₹ per 1% IV Change / Lot)")
    ax1.yaxis.set_major_formatter(mticker.StrMethodFormatter("₹{x:,.0f}"))
    ax1.legend(loc="upper left", fontsize=8.8)

    # Panel B: Scenario 2 P&L Breakdown (ATM 25,950 CE Buyer on +150 pt rally with IV crush 22.5% -> 14.0%)
    s2_attr = summary["scenario2_iv_crush"]["attribution_per_lot_inr"]
    cats = ["Delta Gain\n(+150 pts)", "Gamma Boost\n(Convexity)", "1-Day Theta\nBurn", "India VIX Crush\n(22.5% → 14.0%)", "Net P&L\n(1 Lot = 65)"]
    vals = [
        s2_attr["delta_first_order"],
        s2_attr["gamma_second_order"],
        s2_attr["theta_1day_erosion"],
        s2_attr["vega_iv_crush"],
        s2_attr["net_pnl_lot"],
    ]
    colors = [GREEN, "#22C55E", AMBER, RED, INK]
    bars = ax2.bar(cats, vals, color=colors, width=0.56, edgecolor=INK, linewidth=0.9)
    ax2.axhline(0, color=INK, linewidth=1.1)
    for bar, val in zip(bars, vals):
        va = "bottom" if val >= 0 else "top"
        offset = 180 if val >= 0 else -180
        ax2.text(bar.get_x() + bar.get_width() / 2, val + offset, f"₹{val:+,.0f}",
                 ha="center", va=va, fontsize=8.8, fontweight="bold", color=INK)
    ax2.set_title("Panel B: Scenario 2 — +150 Pt Rally, Net Loss", pad=10)
    ax2.set_ylabel("P&L Attribution (₹ per Lot)")
    ax2.set_ylim(min(vals) * 1.25, max(vals) * 1.25)
    ax2.yaxis.set_major_formatter(mticker.StrMethodFormatter("₹{x:,.0f}"))

    fig.text(
        0.5, 0.01,
        "Source: Author's BSM Scenario 2 (3-DTE 25,950 CE pre-event IV 22.5% -> 2-DTE post-event IV 14.0%, Spot 25,930 -> 26,080). Dr. Tanuj Kumar Yadav (2026).",
        ha="center", fontsize=8.5, color=SLATE, style="italic"
    )
    plt.tight_layout(rect=[0, 0.04, 1, 0.93])
    fig.savefig(CHARTS_DIR / "fig3_vega_term_structure_iv_crush.png", dpi=300)
    plt.close(fig)


def make_fig4_vanna_surface():
    # Heatmap of 25,000 Put Delta magnitude |Δ| across Spot (24,700 to 26,300) and India VIX (11% to 25%) at 60 DTE
    spots = np.linspace(24700, 26300, 9)
    vixes = np.linspace(0.11, 0.25, 8)
    grid = np.zeros((len(vixes), len(spots)))
    for i, v in enumerate(vixes):
        for j, s in enumerate(spots):
            grid[i, j] = abs(bsm_greeks(s, 25000, 60 / 365, R, Q, v, "put")["delta"]) * 100.0

    fig, ax = plt.subplots(figsize=(11.5, 5.8), dpi=300)
    im = ax.imshow(grid, cmap="YlOrRd", aspect="auto", origin="lower")

    ax.set_xticks(range(len(spots)))
    ax.set_xticklabels([f"{int(s):,}" for s in spots], fontsize=9.5, fontweight="bold")
    ax.set_yticks(range(len(vixes)))
    ax.set_yticklabels([f"{v*100:.0f}%" for v in vixes], fontsize=9.5, fontweight="bold")

    for i in range(len(vixes)):
        for j in range(len(spots)):
            val = grid[i, j]
            txt_col = "#FFFFFF" if val > 42 else INK
            ax.text(j, i, f"{val:.1f}Δ", ha="center", va="center", color=txt_col, fontsize=8.5, fontweight="bold")

    cbar = fig.colorbar(im, ax=ax, pad=0.02)
    cbar.set_label("Absolute Put Delta (|Δ| × 100)", fontweight="bold")

    # Annotate diagonal stress path: (Spot 25,930, VIX 15%) -> (Spot 25,130, VIX 21%)
    ax.annotate(
        "Vanna Stress Vector:\nSpot Drop + VIX Spike\nInflates Put Δ > 2×",
        xy=(2, 5), xytext=(5.6, 2.3),
        arrowprops=dict(arrowstyle="->", color=INK, lw=2.2),
        fontsize=9.5, fontweight="bold", color=INK,
        bbox=dict(boxstyle="round,pad=0.35", fc="#FFFFFF", ec=INK, lw=1.2)
    )

    ax.set_title(
        "Vanna Risk Surface: How Spot Drops + India VIX Spikes Compound Short 25,000 Put Delta (60 DTE)",
        fontsize=12.5, fontweight="bold", color=INK, pad=12
    )
    ax.set_xlabel("NIFTY 50 Spot Level")
    ax.set_ylabel("India VIX / Implied Volatility (%)")

    fig.text(
        0.5, 0.01,
        "Source: Author's BSM Vanna matrix (Strike K = 25,000 PE, 60 DTE, r = 6.50%, q = 1.20%). Dr. Tanuj Kumar Yadav (2026).",
        ha="center", fontsize=8.5, color=SLATE, style="italic"
    )
    plt.tight_layout(rect=[0, 0.04, 1, 0.98])
    fig.savefig(CHARTS_DIR / "fig4_vanna_surface_nifty_stress.png", dpi=300)
    plt.close(fig)


def make_fig5_pnl_waterfall(summary):
    w = summary["fig5_waterfall"]
    labels = [
        "Delta P&L\n(−200 pts)",
        "Gamma P&L\n(½Γ·ΔS²)",
        "Theta P&L\n(+1 Day)",
        "Vega P&L\n(+2.5% IV)",
        "Vanna / Higher-\nOrder Residual",
        "Net Daily\nMTM P&L",
    ]
    components = [
        w["delta_pnl"],
        w["gamma_pnl"],
        w["theta_pnl"],
        w["vega_pnl"],
        w["vanna_higher_order"],
        w["net_mtm_pnl"],
    ]

    # Compute waterfall bottoms
    bottoms = []
    running = 0.0
    for idx, val in enumerate(components):
        if idx == len(components) - 1:
            bottoms.append(val if val < 0 else 0.0)
        else:
            if val >= 0:
                bottoms.append(running)
                running += val
            else:
                running += val
                bottoms.append(running)

    heights = [abs(v) for v in components]
    bar_colors = [RED if v < 0 else GREEN for v in components[:-1]] + [INK]

    fig, ax = plt.subplots(figsize=(11.8, 5.6), dpi=300)
    bars = ax.bar(labels, heights, bottom=bottoms, color=bar_colors, width=0.55, edgecolor=INK, linewidth=1.0)
    ax.axhline(0, color=INK, linewidth=1.1)

    for idx, (bar, val, btm) in enumerate(zip(bars, components, bottoms)):
        top_y = btm + abs(val)
        y_pos = top_y + 110 if val >= 0 else btm - 130
        va = "bottom" if val >= 0 else "top"
        ax.text(bar.get_x() + bar.get_width() / 2, y_pos, f"₹{val:+,.0f}",
                ha="center", va=va, fontsize=9.2, fontweight="bold", color=INK)

    ax.set_title(
        "Multi-Greek Daily P&L Attribution Waterfall: 30-DTE NIFTY 25,300/24,700 Bull Put Spread (1 Lot = 65 Qty)\n"
        "Shock: Spot −200 pts (25,930 → 25,730) | +1 Day Elapsed | India VIX +2.5 pts (15.0% → 17.5%)",
        fontsize=11.5, fontweight="bold", color=INK, pad=12
    )
    ax.set_ylabel("Daily MTM P&L Attribution (₹ per Lot)")
    min_y = min(bottoms + [w["net_mtm_pnl"]]) - 700
    max_y = max([b + h for b, h in zip(bottoms, heights)] + [600])
    ax.set_ylim(min_y, max_y)
    ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("₹{x:,.0f}"))

    fig.text(
        0.5, 0.01,
        "Source: Author's Taylor-series BSM P&L decomposition (NSE Nifty 50, Lot Size = 65). Dr. Tanuj Kumar Yadav (2026).",
        ha="center", fontsize=8.5, color=SLATE, style="italic"
    )
    plt.tight_layout(rect=[0, 0.04, 1, 0.98])
    fig.savefig(CHARTS_DIR / "fig5_multi_greek_pnl_waterfall.png", dpi=300)
    plt.close(fig)


def make_fig6_gamma_theta_efficiency():
    # Compare Weekly (7 DTE), Monthly (30 DTE), and Quarterly (90 DTE) across DTE 2..90
    dtes = np.arange(2, 91)
    ratio_straddle = []
    ratio_otm = []
    be_straddle = []
    be_20d_strangle = []

    for d in dtes:
        gc = bsm_greeks(SPOT_REF, 25950, d / 365, R, Q, VIX_NORMAL, "call")
        gp = bsm_greeks(SPOT_REF, 25950, d / 365, R, Q, VIX_NORMAL, "put")
        th_str = abs(gc["theta_day"] + gp["theta_day"])
        gm_str = gc["gamma"] + gp["gamma"]

        go_p = bsm_greeks(SPOT_REF, 25000, d / 365, R, Q, VIX_NORMAL, "put")
        go_c = bsm_greeks(SPOT_REF, 26900, d / 365, R, Q, VIX_NORMAL, "call")
        th_otm = abs(go_p["theta_day"] + go_c["theta_day"])
        gm_otm = go_p["gamma"] + go_c["gamma"]

        ratio_straddle.append(th_str / (gm_str * 10000.0))
        ratio_otm.append(th_otm / (gm_otm * 10000.0))
        be_straddle.append(np.sqrt(2.0 * th_str / gm_str))
        be_20d_strangle.append(np.sqrt(2.0 * th_otm / gm_otm))

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.6), dpi=300)
    fig.suptitle(
        "Gamma-to-Theta Efficiency Ratio Across Weekly (7-DTE), Monthly (30-DTE) & Quarterly (90-DTE) Expiries",
        fontsize=12.6, fontweight="bold", color=INK, y=0.98
    )

    ax1.plot(dtes, ratio_straddle, color=BLUE, linewidth=2.4, label="ATM 25,950 Straddle: |Θ| / (Γ×10⁴)")
    ax1.plot(dtes, ratio_otm, color=GREEN, linewidth=2.4, linestyle="--", label="25,000/26,900 Strangle: |Θ| / (Γ×10⁴)")
    for d_m, lbl, c, x_off, y_off in [
        (7, "7-DTE", RED, 2, -0.02),
        (30, "30-DTE", AMBER, 2, -0.02),
        (90, "90-DTE", GREEN, -13, -0.025),
    ]:
        ax1.axvline(d_m, color=c, linestyle=":", linewidth=1.4)
        idx = d_m - 2
        ax1.scatter([d_m], [ratio_straddle[idx]], color=c, s=45, zorder=5)
        ax1.annotate(lbl, xy=(d_m, ratio_straddle[idx]), xytext=(d_m + x_off, ratio_straddle[idx] + y_off),
                     fontsize=8.3, fontweight="bold", color=c)
    ax1.set_title("Panel A: Theta Earned per Unit of Gamma Risk (|Θ| / Γ)", pad=10)
    ax1.set_xlabel("Days to Expiry (DTE)")
    ax1.set_ylabel("|Theta| per 10⁻⁴ Gamma Unit (₹)")
    ax1.set_ylim(2.04, 2.24)
    ax1.legend(loc="upper left", fontsize=8.4)

    # Panel B: Daily Gamma Breakeven Move ΔS_BE = sqrt(2|Θ|/Γ) vs 1-day Nifty expected move (calendar vs trading day)
    cal_1sigma = SPOT_REF * VIX_NORMAL / np.sqrt(365)
    trd_1sigma = SPOT_REF * VIX_NORMAL / np.sqrt(252)
    ax2.plot(dtes, be_straddle, color=INK, linewidth=2.5, label="ATM 25,950 Straddle Daily ΔS_BE = √(2|Θ|/Γ)")
    ax2.plot(dtes, be_20d_strangle, color=GREEN, linewidth=2.3, linestyle="-.", label="25,000/26,900 Strangle Daily ΔS_BE")
    ax2.axhline(trd_1sigma, color=RED, linestyle="--", linewidth=1.7,
                label=f"1-Trading-Day 1σ Move (~{trd_1sigma:.0f} pts @ 15% VIX)")
    ax2.axhline(cal_1sigma, color=AMBER, linestyle=":", linewidth=1.7,
                label=f"1-Calendar-Day 1σ Move (~{cal_1sigma:.0f} pts @ 15% VIX)")
    ax2.set_title("Panel B: Daily Spot Move Required to Wipe Out 1-Day Theta", pad=10)
    ax2.set_xlabel("Days to Expiry (DTE)")
    ax2.set_ylabel("Breakeven Intraday Index Move (Nifty Points)")
    ax2.set_ylim(192, 258)
    ax2.legend(loc="center left", bbox_to_anchor=(0.02, 0.56), fontsize=8.1)

    fig.text(
        0.5, 0.01,
        "Source: Author's BSM Theta-Gamma efficiency analysis (NIFTY Spot 25,930, IV = 15.0%, r = 6.50%, q = 1.20%). Dr. Tanuj Kumar Yadav (2026).",
        ha="center", fontsize=8.5, color=SLATE, style="italic"
    )
    plt.tight_layout(rect=[0, 0.04, 1, 0.93])
    fig.savefig(CHARTS_DIR / "fig6_gamma_theta_efficiency_ratio.png", dpi=300)
    plt.close(fig)


def main():
    verify_greeks_numerically()
    summary = compute_all_scenarios()
    make_fig1_delta_gamma(summary)
    make_fig2_theta_decay()
    make_fig3_vega_iv_crush(summary)
    make_fig4_vanna_surface()
    make_fig5_pnl_waterfall(summary)
    make_fig6_gamma_theta_efficiency()
    print("Generated all 6 high-resolution (300 DPI) charts in", CHARTS_DIR)


if __name__ == "__main__":
    main()
