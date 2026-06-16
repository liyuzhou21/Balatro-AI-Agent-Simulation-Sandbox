from __future__ import annotations

from pathlib import Path
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from balatro_agent_sim.engine import build_growth_table, flush_consistency_table, agent_clear_rate_table, risk_score_tradeoff_table
from balatro_agent_sim.plots import plot_all


def main() -> None:
    exp_dir = ROOT / "experiments"
    build_path = exp_dir / "build_growth.csv"
    flush_path = exp_dir / "flush_consistency.csv"
    clear_path = exp_dir / "agent_clear_rates.csv"
    risk_path = exp_dir / "risk_score_tradeoff.csv"

    build_df = pd.read_csv(build_path) if build_path.exists() else build_growth_table()
    flush_df = pd.read_csv(flush_path) if flush_path.exists() else flush_consistency_table()
    clear_df = pd.read_csv(clear_path) if clear_path.exists() else agent_clear_rate_table()
    risk_df = pd.read_csv(risk_path) if risk_path.exists() else risk_score_tradeoff_table()

    paths = plot_all(build_df, flush_df, clear_df, risk_df, ROOT / "figures")
    for path in paths:
        print(f"figure: {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
