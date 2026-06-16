from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
EXPERIMENT_DIR = ROOT / "experiments"


def load_json(path: str | Path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save_table(df: pd.DataFrame, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, encoding="utf-8-sig")


def build_growth_table() -> pd.DataFrame:
    """Return the deterministic growth curves used in Section 9 Figure 1.

    The numbers are abstract design-validation values, not extracted from the full
    Balatro combat implementation. They encode the report's central claim: linear
    additive growth falls behind the Ante pressure curve, while multiplicative
    scaling overtakes it after the build forms.
    """
    ante = np.arange(1, 9)
    data = {
        "ante": ante,
        "boss_requirement": [600, 1500, 4000, 10000, 22000, 40000, 70000, 100000],
        "linear_build": [500, 1000, 1700, 2800, 4500, 7000, 11000, 17000],
        "balanced_build": [700, 1600, 3500, 8000, 17000, 35000, 75000, 150000],
        "multiplicative_build": [600, 1800, 5500, 16000, 50000, 150000, 450000, 1300000],
    }
    return pd.DataFrame(data)


def probability_at_least_successes(total_cards: int, target_cards: int, hand_size: int, min_successes: int) -> float:
    """Hypergeometric probability P(X >= min_successes)."""
    if target_cards < min_successes:
        return 0.0
    max_successes = min(target_cards, hand_size)
    denom = math.comb(total_cards, hand_size)
    numer = 0
    for successes in range(min_successes, max_successes + 1):
        failures = hand_size - successes
        if failures <= total_cards - target_cards:
            numer += math.comb(target_cards, successes) * math.comb(total_cards - target_cards, failures)
    return numer / denom


def flush_consistency_table(
    suit_counts: Iterable[int] = (13, 16, 20, 24, 28, 32),
    total_cards: int = 52,
    hand_size: int = 8,
    min_target_suit: int = 5,
) -> pd.DataFrame:
    """Compute chance of opening with at least five target-suit cards."""
    rows = []
    for count in suit_counts:
        prob = probability_at_least_successes(total_cards, count, hand_size, min_target_suit)
        rows.append({"cards_in_target_suit": count, "probability_pct": prob * 100})
    return pd.DataFrame(rows)


def agent_clear_rate_table(
    agents_path: str | Path = DATA_DIR / "agents.json",
    scenarios_path: str | Path = DATA_DIR / "scenarios.json",
) -> pd.DataFrame:
    """Compute deterministic expected Ante-8 clear rates for each Agent/scenario pair."""
    agents = load_json(agents_path)
    scenarios = load_json(scenarios_path)
    rows = []
    for agent in agents:
        for scenario in scenarios:
            clear_rate = float(agent["base_clear_rate"])
            if scenario.get("review_panel"):
                clear_rate += float(agent["review_gain"])
            if scenario.get("light_safety"):
                clear_rate += float(agent["safety_gain"])
            rows.append(
                {
                    "agent": agent["name"],
                    "scenario": scenario["name"],
                    "clear_rate_pct": round(clear_rate, 2),
                    "agent_description": agent.get("description", ""),
                    "scenario_description": scenario.get("description", ""),
                }
            )
    return pd.DataFrame(rows)


def monte_carlo_agent_clear_rates(
    episodes: int = 5000,
    seed: int = 42,
    agents_path: str | Path = DATA_DIR / "agents.json",
    scenarios_path: str | Path = DATA_DIR / "scenarios.json",
) -> pd.DataFrame:
    """Optional stochastic version using the deterministic clear rate as p(clear)."""
    rng = np.random.default_rng(seed)
    expected = agent_clear_rate_table(agents_path, scenarios_path)
    rows = []
    for _, row in expected.iterrows():
        p = row["clear_rate_pct"] / 100.0
        clears = int(rng.binomial(episodes, p))
        rows.append(
            {
                "agent": row["agent"],
                "scenario": row["scenario"],
                "episodes": episodes,
                "seed": seed,
                "clears": clears,
                "clear_rate_pct": 100.0 * clears / episodes,
                "expected_clear_rate_pct": row["clear_rate_pct"],
            }
        )
    return pd.DataFrame(rows)


def risk_score_tradeoff_table(archetypes_path: str | Path = DATA_DIR / "archetypes.json") -> pd.DataFrame:
    rows = []
    for item in load_json(archetypes_path):
        rows.append(
            {
                "archetype": item["name"],
                "average_score_ratio": float(item["average_score_ratio"]),
                "run_failure_rate": float(item["run_failure_rate"]),
                "description": item.get("description", ""),
            }
        )
    return pd.DataFrame(rows)


def write_all_experiment_tables(
    out_dir: str | Path = EXPERIMENT_DIR,
    *,
    mode: str = "expected",
    episodes: int = 5000,
    seed: int = 42,
) -> dict[str, Path]:
    """Generate all CSV/JSON tables used by Section 9 figures."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    build = build_growth_table()
    flush = flush_consistency_table()
    clear = agent_clear_rate_table() if mode == "expected" else monte_carlo_agent_clear_rates(episodes=episodes, seed=seed)
    risk = risk_score_tradeoff_table()

    outputs = {
        "build_growth_csv": out_dir / "build_growth.csv",
        "flush_consistency_csv": out_dir / "flush_consistency.csv",
        "agent_clear_rates_csv": out_dir / "agent_clear_rates.csv",
        "risk_score_tradeoff_csv": out_dir / "risk_score_tradeoff.csv",
        "agent_clear_rates_json": out_dir / "agent_clear_rates.json",
    }

    save_table(build, outputs["build_growth_csv"])
    save_table(flush, outputs["flush_consistency_csv"])
    save_table(clear, outputs["agent_clear_rates_csv"])
    save_table(risk, outputs["risk_score_tradeoff_csv"])

    payload = {
        "mode": mode,
        "episodes": episodes if mode == "monte_carlo" else None,
        "seed": seed if mode == "monte_carlo" else None,
        "clear_rates": clear.to_dict(orient="records"),
    }
    outputs["agent_clear_rates_json"].write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return outputs
