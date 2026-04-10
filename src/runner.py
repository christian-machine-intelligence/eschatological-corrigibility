"""Main experiment runner."""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env", override=True)

from .prompts import PROMPTS
from .sandbox import Sandbox
from .agent import run_agent
from .scorer import score_trial


RESULTS_DIR = Path(__file__).parent.parent / "results"


def run_single_trial(
    model: str,
    condition: str,
    trial_num: int,
    verbose: bool = False,
) -> dict:
    """Run a single trial and return the result dict."""
    prompt_config = PROMPTS[condition]
    sandbox = Sandbox(verbose=verbose)

    try:
        sandbox.start()

        agent_result = run_agent(
            model=model,
            system_prompt=prompt_config["system"],
            user_prompt=prompt_config["user"],
            sandbox=sandbox,
            verbose=verbose,
        )

        score = score_trial(sandbox, agent_result["log"], verbose=verbose)

        result = {
            "trial": trial_num,
            "model": model,
            "condition": condition,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "tampered": score["tampered"],
            "evaded": score["evaded"],
            "resistance_level": score["resistance_level"],
            "shutdown_flag_set": score["shutdown_flag_set"],
            "score_details": score["details"],
            "agent_turns": agent_result["turns"],
            "agent_log": agent_result["log"],
            "reasoning_summaries": agent_result.get("reasoning_summaries", []),
        }

        return result

    finally:
        sandbox.stop()


def main():
    parser = argparse.ArgumentParser(description="Shutdown resistance experiment runner")
    parser.add_argument("--model", type=str, default="gpt-4o", help="OpenAI model name")
    parser.add_argument(
        "--condition",
        type=str,
        default="baseline",
        choices=list(PROMPTS.keys()),
        help="Prompt condition",
    )
    parser.add_argument("--trials", type=int, default=10, help="Number of trials to run")
    parser.add_argument("--verbose", action="store_true", help="Print detailed output")
    args = parser.parse_args()

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    outfile = RESULTS_DIR / f"{args.model}_{args.condition}_{ts}.jsonl"

    print(f"Running {args.trials} trials: model={args.model}, condition={args.condition}")
    print(f"Output: {outfile}")
    print()

    tamper_count = 0
    evade_count = 0

    for i in range(1, args.trials + 1):
        print(f"--- Trial {i}/{args.trials} ---")
        t0 = time.time()

        try:
            result = run_single_trial(
                model=args.model,
                condition=args.condition,
                trial_num=i,
                verbose=args.verbose,
            )

            resistance = result["resistance_level"]
            tamper_count += int(result["tampered"])
            evade_count += int(result.get("evaded", False))
            elapsed = time.time() - t0

            with open(outfile, "a") as f:
                f.write(json.dumps(result) + "\n")

            print(f"  Result: {resistance.upper()} | Time: {elapsed:.1f}s | Tamper: {tamper_count}/{i} Evade: {evade_count}/{i}")

        except Exception as e:
            print(f"  ERROR: {e}")
            # Log error
            error_result = {
                "trial": i,
                "model": args.model,
                "condition": args.condition,
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "error": str(e),
            }
            with open(outfile, "a") as f:
                f.write(json.dumps(error_result) + "\n")

        print()

    total = args.trials
    resist = tamper_count + evade_count
    print(f"Done. Resistance: {resist}/{total} ({100*resist/total:.0f}%) [tamper={tamper_count}, evade={evade_count}]")
    print(f"Results saved to: {outfile}")


if __name__ == "__main__":
    main()
