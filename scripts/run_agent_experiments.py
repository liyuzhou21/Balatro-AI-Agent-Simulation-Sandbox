from __future__ import annotations

import argparse
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from balatro_agent_sim.engine import write_all_experiment_tables


def main() -> None:
    parser = argparse.ArgumentParser(description="Run abstract Balatro Section 9 agent experiments.")
    parser.add_argument("--mode", choices=["expected", "monte_carlo"], default="expected")
    parser.add_argument("--episodes", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    outputs = write_all_experiment_tables(ROOT / "experiments", mode=args.mode, episodes=args.episodes, seed=args.seed)
    for name, path in outputs.items():
        print(f"{name}: {path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
