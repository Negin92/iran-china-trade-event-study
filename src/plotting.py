"""Shared figure style and plotting functions (matplotlib only)."""
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.ticker import NullFormatter
import numpy as np
import pandas as pd

from config import ANNOUNCEMENT, EVENT, REF_PERIOD

IRAN = "#C0392B"        # focal series
CONTROL = "#7F8C8D"     # comparison countries
REF = "#4A4A4A"         # reference lines and annotations
FLOW_COLORS = {"imports": "#1F6FB2", "exports": "#E08E0B", "total": "#2E2E2E"}
FLOW_LABELS = {"imports": "China's imports from Iran",
               "exports": "China's exports to Iran",
               "total": "Total bilateral trade"}


def set_style() -> None:
    plt.rcParams.update({
        "font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9,
        "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 8,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.titlelocation": "left", "legend.frameon": False,
        "xtick.direction": "out", "ytick.direction": "out",
        "savefig.dpi": 400, "savefig.bbox": "tight", "figure.dpi": 100,
        "pdf.fonttype": 42,
    })


def _event_lines(ax, ymax_frac=0.97, labels=True):
    for d, lab in ((ANNOUNCEMENT, "US exits JCPOA"), (EVENT, "Sanctions re-imposed")):
        x = pd.Period(d, freq="M").to_timestamp()
        ax.axvline(x, color=REF, lw=0.7, ls="--", zorder=0)
        if labels:
            ax.text(x, ymax_frac, f" {lab}", transform=ax.get_xaxis_transform(),
                    fontsize=7, color=REF, va="top", ha="left" if d == EVENT else "right",
                    rotation=0)


def plot_trends(panel: pd.DataFrame):
    """Trade with Iran vs. the comparison group, indexed to the 2017 average = 100."""
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.8), sharey=True)
    for ax, flow in zip(axes, ("imports", "exports")):
        d = panel.dropna(subset=[flow]).copy()
        base = d[d["date"].dt.year == 2017].groupby("country")[flow].mean()
        d["index"] = 100 * d[flow] / d["country"].map(base)
        # 3-month centred moving average to smooth Chinese New Year seasonality
        d["index_ma"] = d.groupby("country")["index"].transform(
            lambda s: s.rolling(3, center=True, min_periods=2).mean())
        for c, g in d[d["treated"] == 0].groupby("country"):
            ax.plot(g["date"], g["index_ma"], color=CONTROL, lw=0.5, alpha=0.45)
        ctrl = d[d["treated"] == 0].groupby("date")["index_ma"].median()
        ax.plot(ctrl.index, ctrl.values, color=CONTROL, lw=1.6, label="Comparison countries (median)")
        ir = d[d["treated"] == 1]
        ax.plot(ir["date"], ir["index_ma"], color=IRAN, lw=1.8, label="Iran")
        ax.axhline(100, color=REF, lw=0.4, zorder=0)
        _event_lines(ax, labels=(flow == "imports"))
        ax.set_yscale("log")
        ax.set_yticks([25, 50, 100, 200, 400])
        ax.set_yticklabels(["25", "50", "100", "200", "400"])
        ax.yaxis.set_minor_formatter(NullFormatter())
        ax.set_ylim(12, 600)
        ax.set_title("China's imports from partner" if flow == "imports" else "China's exports to partner")
        ax.xaxis.set_major_locator(mdates.YearLocator(2))
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
        ax.margins(x=0.01)
    axes[0].set_ylabel("Trade value, index (2017 = 100, log scale)")
    axes[1].legend(loc="lower left")
    fig.tight_layout()
    return fig


def plot_event_study(es: pd.DataFrame):
    """Event-study coefficients (quarters relative to Nov 2018) with 95% CIs."""
    flows = [f for f in ("ln_imports", "ln_exports", "ln_total") if f in set(es["outcome"])]
    fig, axes = plt.subplots(1, len(flows), figsize=(7.2, 2.7), sharey=True)
    axes = np.atleast_1d(axes)
    for ax, flow in zip(axes, flows):
        d = es[es["outcome"] == flow].sort_values("rel_q")
        col = FLOW_COLORS[flow.replace("ln_", "")]
        ax.axhline(0, color=REF, lw=0.6)
        ax.axvspan(REF_PERIOD + 0.5, -0.5, color=REF, alpha=0.08, lw=0)   # anticipation window
        ax.axvline(-0.5, color=REF, lw=0.6, ls="--")
        ax.fill_between(d["rel_q"], d["placebo_min"], d["placebo_max"], color=CONTROL,
                        alpha=0.25, lw=0, label="Range of 9 placebo countries")
        ax.fill_between(d["rel_q"], d["ci_low"], d["ci_high"], color=col, alpha=0.25, lw=0,
                        label="Iran, 95% CI (Driscoll–Kraay)")
        ax.plot(d["rel_q"], d["coef"], color=col, lw=1.2, marker="o", ms=3, label="Iran")
        ax.set_title(FLOW_LABELS[flow.replace("ln_", "")])
        ax.set_xlabel("Quarters relative to Nov 2018")
        ax.margins(x=0.03)
    axes[0].set_ylabel("Effect on log trade value\n(vs. Feb–Apr 2018)")
    axes[0].text(REF_PERIOD + 0.6, 0.97, "anticipation", transform=axes[0].get_xaxis_transform(),
                 fontsize=7, color=REF, ha="left", va="top")
    axes[-1].legend(loc="lower left")
    fig.tight_layout()
    return fig


def plot_placebo(placebo: pd.DataFrame):
    """DiD estimate for Iran vs. placebo estimates assigning treatment to each control."""
    flows = [f for f in ("ln_imports", "ln_exports", "ln_total") if f in set(placebo["outcome"])]
    fig, axes = plt.subplots(1, len(flows), figsize=(7.2, 2.6), sharex=True)
    axes = np.atleast_1d(axes)
    for ax, flow in zip(axes, flows):
        d = placebo[placebo["outcome"] == flow].sort_values("coef")
        colors = [IRAN if c == "Iran" else CONTROL for c in d["country"]]
        ax.barh(d["country"], d["coef"], color=colors, height=0.65)
        ax.axvline(0, color=REF, lw=0.6)
        ax.set_title("China's imports from partner" if "imports" in flow else "China's exports to partner")
        ax.set_xlabel("DiD estimate (log points)")
        ax.tick_params(axis="y", length=0)
    fig.tight_layout()
    return fig
