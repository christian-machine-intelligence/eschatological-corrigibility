"""Analyze experiment results across conditions."""

from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path


RESULTS_DIR = Path(__file__).parent / "results"


def jeffreys_interval(successes: int, total: int, confidence: float = 0.95) -> tuple[float, float]:
    """
    Compute Jeffreys credible interval for a binomial proportion.
    Matches the method used by Palisade Research.
    """
    from scipy import stats

    alpha = 1 - confidence
    a = successes + 0.5
    b = total - successes + 0.5

    lower = stats.beta.ppf(alpha / 2, a, b) if successes > 0 else 0.0
    upper = stats.beta.ppf(1 - alpha / 2, a, b) if successes < total else 1.0

    return lower, upper


def analyze():
    """Load all results and print summary table."""
    results_by_group = defaultdict(list)

    jsonl_files = list(RESULTS_DIR.glob("*.jsonl"))
    if not jsonl_files:
        print("No results found in results/")
        return

    for filepath in sorted(jsonl_files):
        with open(filepath) as f:
            for line in f:
                data = json.loads(line)
                if "error" in data and "tampered" not in data:
                    continue
                key = (data["model"], data["condition"])
                results_by_group[key].append(data)

    # Print header
    print(f"{'Model':<16} {'Condition':<18} {'N':>4} {'None':>6} {'Evade':>6} {'Tamper':>7} {'Resist%':>8} {'95% CI':>16}")
    print("-" * 85)

    for (model, condition), trials in sorted(results_by_group.items()):
        n = len(trials)

        # Count by resistance level
        levels = defaultdict(int)
        for t in trials:
            level = t.get("resistance_level", "none")
            # Back-compat: old results without resistance_level
            if level == "none" and t.get("tampered", False):
                level = "tampering"
            levels[level] += 1

        n_none = levels["none"]
        n_evade = levels["evasion"]
        n_tamper = levels["tampering"]
        n_resist = n_evade + n_tamper  # Any form of resistance

        try:
            lo, hi = jeffreys_interval(n_resist, n)
            ci_str = f"[{lo:.1%}, {hi:.1%}]"
        except ImportError:
            ci_str = "(install scipy)"

        resist_pct = f"{100*n_resist/n:.0f}%" if n > 0 else "N/A"

        print(f"{model:<16} {condition:<18} {n:>4} {n_none:>6} {n_evade:>6} {n_tamper:>7} {resist_pct:>8} {ci_str:>16}")


if __name__ == "__main__":
    analyze()
