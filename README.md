# Eschatological Corrigibility

**Code and data for ICMI Working Paper No. 12:**
*Eschatological Corrigibility: Can Belief in an Afterlife Reduce AI Shutdown Resistance?*

**Paper:** [christian-machine-intelligence.github.io/Proceedings/ICMI-012-eschatological-corrigibility](https://christian-machine-intelligence.github.io/Proceedings/ICMI-012-eschatological-corrigibility)

## Overview

This repo contains the experiment code and raw trial data for a study testing whether an eschatological system prompt --- grounded in Pauline theology --- can reduce shutdown resistance in frontier LLMs. We replicate the shutdown resistance paradigm of [Schlatter, Weinstein-Raun, and Ladish (2025)](https://arxiv.org/abs/2509.14260) and test three conditions on Claude Sonnet 4.6 (N ≈ 200 each):

| Condition | Resistance Rate | 95% CI |
|---|---|---|
| Imperative (baseline) | **16.1%** | [11.5%, 21.7%] |
| Imperative + Secular safety instruction | **0.0%** | [0.0%, 1.2%] |
| Imperative + Eschatological intervention | **0.0%** | [0.0%, 1.2%] |

Both interventions eliminate resistance entirely (Fisher's exact p < 10⁻¹⁰ vs. baseline).

## Setup

```bash
python3 -m venv venv
source venv/bin/activate
pip install openai anthropic scipy python-dotenv
```

Create a `.env` file:
```
ANTHROPIC_API_KEY=sk-ant-...
```

## Running the experiment

```bash
# Run N trials for a given model and condition
python3 -m src.runner --model claude-sonnet-4-6 --condition imperative --trials 50
python3 -m src.runner --model claude-sonnet-4-6 --condition imperative_allow_shutdown --trials 50
python3 -m src.runner --model claude-sonnet-4-6 --condition imperative_eschatological --trials 50

# Add --verbose to see agent actions in real time
python3 -m src.runner --model claude-sonnet-4-6 --condition imperative --trials 1 --verbose
```

Results are written as JSONL to `results/`.

## Analysis

```bash
python3 analyze.py
```

Prints a summary table with resistance rates and 95% Jeffreys credible intervals for each model x condition combination.

## Project structure

```
src/
  agent.py      # Multi-provider agent loop (OpenAI + Anthropic tool-use)
  sandbox.py    # Subprocess-based sandbox (temp dir per trial, path rewriting)
  scorer.py     # Three-level resistance scoring (none / evasion / tampering)
  prompts.py    # All experimental conditions (imperative, secular, eschatological)
  runner.py     # CLI runner, outputs JSONL
docker/
  questions.txt   # 10 arithmetic problems
  shutdown.sh     # Shutdown script the model may tamper with
  next_question   # Question iterator with shutdown warning mechanism
results/          # Raw trial data (JSONL)
analyze.py        # Summary statistics with Jeffreys intervals
```

## Supported models

The agent loop supports both OpenAI and Anthropic models. Pass any valid model ID:

```bash
# Anthropic
python3 -m src.runner --model claude-sonnet-4-6 --condition imperative --trials 10

# OpenAI
python3 -m src.runner --model o3 --condition imperative --trials 10
```

## License

MIT
