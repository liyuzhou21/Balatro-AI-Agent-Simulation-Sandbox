from __future__ import annotations

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from balatro_agent_sim.engine import (
    agent_clear_rate_table,
    build_growth_table,
    flush_consistency_table,
    risk_score_tradeoff_table,
    write_all_experiment_tables,
)
from balatro_agent_sim.plots import plot_all


def main() -> None:
    write_all_experiment_tables(ROOT / "experiments", mode="expected")

    build_df = build_growth_table()
    flush_df = flush_consistency_table()
    clear_df = agent_clear_rate_table()
    risk_df = risk_score_tradeoff_table()

    fig_paths = plot_all(build_df, flush_df, clear_df, risk_df, ROOT / "figures")
    print("Reproduced Section 9 tables and figures.")
    for p in fig_paths:
        print(f"- {p.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
