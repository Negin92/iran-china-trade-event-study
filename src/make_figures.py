"""Draw the figures in output/figures from the processed panel and result tables."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from config import FIGURES, PANEL_FILE, TABLES
from plotting import plot_event_study, plot_placebo, plot_trends, set_style


def main() -> None:
    set_style()
    panel = pd.read_csv(PANEL_FILE, parse_dates=["date"])
    es = pd.read_csv(TABLES / "event_study_coefficients.csv")
    pl = pd.read_csv(TABLES / "placebo_estimates.csv")

    for name, fig in (("fig1_trade_trends.png", plot_trends(panel)),
                      ("fig2_event_study.png", plot_event_study(es[es["outcome"] != "ln_total"])),
                      ("fig3_placebo_in_space.png", plot_placebo(pl[pl["outcome"] != "ln_total"]))):
        fig.savefig(FIGURES / name)
        plt.close(fig)
        print("saved", name)


if __name__ == "__main__":
    main()
