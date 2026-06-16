from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

FIGURE_DIR = Path(__file__).resolve().parents[2] / "figures"

plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "SimHei", "Microsoft YaHei", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def _save(fig, out_path: str | Path) -> None:
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def plot_build_growth(df: pd.DataFrame, out_path: str | Path = FIGURE_DIR / "ante_pressure.png") -> None:
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    ax.plot(df["ante"], df["boss_requirement"], marker="o", linewidth=1.8, label="Boss requirement")
    ax.plot(df["ante"], df["linear_build"], marker="o", linewidth=1.8, label="Linear build")
    ax.plot(df["ante"], df["balanced_build"], marker="o", linewidth=1.8, label="Balanced build")
    ax.plot(df["ante"], df["multiplicative_build"], marker="o", linewidth=1.8, label="Multiplicative build")
    ax.set_yscale("log")
    ax.set_xlabel("Ante")
    ax.set_ylabel("Score (log scale)")
    ax.set_title("Ante Pressure vs Build Growth")
    ax.set_xticks(df["ante"])
    ax.grid(True, alpha=0.35)
    ax.legend(loc="upper left")
    _save(fig, out_path)


def plot_flush_consistency(df: pd.DataFrame, out_path: str | Path = FIGURE_DIR / "flush_consistency.png") -> None:
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    ax.plot(df["cards_in_target_suit"], df["probability_pct"], marker="o", linewidth=1.8)
    ax.set_xlabel("Cards in target suit")
    ax.set_ylabel("Probability of 5+ target suit in 8-card hand (%)")
    ax.set_title("Flush Consistency from Suit Density")
    ax.grid(True, alpha=0.35)
    _save(fig, out_path)


def plot_agent_clear_rates(df: pd.DataFrame, out_path: str | Path = FIGURE_DIR / "agent_clear_rate.png") -> None:
    scenario_order = ["Base", "Review panel", "Light safety"]
    agent_order = ["Beginner", "Stable", "Greedy", "Wiki-driven", "Math optimizer"]
    pivot = df.pivot(index="agent", columns="scenario", values="clear_rate_pct").loc[agent_order, scenario_order]

    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    x = range(len(agent_order))
    width = 0.25
    offsets = [-width, 0, width]
    for idx, scenario in enumerate(scenario_order):
        xs = [v + offsets[idx] for v in x]
        ax.bar(xs, pivot[scenario].values, width=width, label=scenario)
    ax.set_xticks(list(x))
    ax.set_xticklabels(agent_order, rotation=20, ha="right")
    ax.set_ylim(0, 84)
    ax.set_ylabel("Ante 8 clear rate (%)")
    ax.set_title("Simulated Agent Clear Rate by Scenario")
    ax.grid(axis="y", alpha=0.35)
    ax.legend(loc="upper left")
    _save(fig, out_path)


def plot_risk_score_tradeoff(df: pd.DataFrame, out_path: str | Path = FIGURE_DIR / "risk_score_tradeoff.png") -> None:
    fig, ax = plt.subplots(figsize=(7.2, 4.4))
    ax.scatter(df["average_score_ratio"], df["run_failure_rate"], s=95)
    for _, row in df.iterrows():
        ax.text(row["average_score_ratio"] + 0.012, row["run_failure_rate"] + 0.5, row["archetype"], fontsize=9.5)
    ax.axvline(1.0, linestyle="--", linewidth=1.2)
    ax.set_xlabel("Average score / Boss requirement")
    ax.set_ylabel("Run failure rate (%)")
    ax.set_title("Output Ceiling vs Stability Risk")
    ax.set_xlim(0.96, 1.89)
    ax.set_ylim(14.7, 43.3)
    ax.grid(True, alpha=0.35)
    _save(fig, out_path)


def plot_all(
    build_df: pd.DataFrame,
    flush_df: pd.DataFrame,
    clear_df: pd.DataFrame,
    risk_df: pd.DataFrame,
    fig_dir: str | Path = FIGURE_DIR,
) -> list[Path]:
    fig_dir = Path(fig_dir)
    fig_dir.mkdir(parents=True, exist_ok=True)
    paths = [
        fig_dir / "ante_pressure.png",
        fig_dir / "flush_consistency.png",
        fig_dir / "agent_clear_rate.png",
        fig_dir / "risk_score_tradeoff.png",
    ]
    plot_build_growth(build_df, paths[0])
    plot_flush_consistency(flush_df, paths[1])
    plot_agent_clear_rates(clear_df, paths[2])
    plot_risk_score_tradeoff(risk_df, paths[3])
    return paths
