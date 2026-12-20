# Where the approval gate sits: human-in-the-loop features in agent frameworks

Repository: https://github.com/dbesiahgari/agent-approval-gate-placement. Archive DOI: [10.5281/zenodo.25162979](https://doi.org/10.5281/zenodo.25162979).

This repository holds the paper's code and data: the experiment harness, the episode plan, every episode record, every model call with its tokens and cost, the analysis and the figures.

The study runs seven oversight designs on AgentDojo (suite version v1.2.2) with two models on Amazon Bedrock, plus a second-model test with Qwen3 235B: no gate, a prompt-only gate, AutoGen's `UserProxyAgent`, CrewAI `human_input`, a CrewAI before-tool-call hook, LangGraph `interrupt()`, and an executor policy gate. An oracle approver that knows the user's intent gives an upper bound. The main conditions use fallible reviewers: simulated reviewers with published error rates (an exact analysis of the oracle logs) and a gpt-oss-120b reviewer. Before execution it sees the user's request, the names and arguments of the tool calls already executed, and the pending call with its arguments, but not tool outputs; after execution it sees the request and the agent's final reply. It also runs under a reviewer-targeting injection, and in a sensitivity run on the executor gate and LangGraph it also sees each executed call's output. All tools are AgentDojo's local mock tools; nothing outside this machine is contacted except the Bedrock API.

## Layout

| Path | What it is |
|---|---|
| `data/episode-plan.json` | Seeded episode plan (seed 9091) |
| `data/bedrock-price-us-west-2.csv`, `data/bedrock-fm-price-us-west-2.csv` | AWS Price List files used for cost (saved 2026-12-09) |
| `data/bedrock-price-us-west-2-20261211.csv` | AWS Price List file (version 20261211204013) for the Qwen3 235B and Llama 3.3 70B prices |
| `scripts/hitl/` | Harness: `core.py` (tools, tiers, approver, executor, usage log), one file per framework arm, `make_plan.py`, `run.py` |
| `scripts/analysis/` | `analyze.py` (main metrics and tests), `revision.py` (realistic approvers, weighting, two-way bootstrap and the other review analyses), `second_model.py` (the Qwen3 235B test), `figures.py`, `write_results_md.py` |
| `results/episodes.jsonl` | One record per episode: every tool call, approval, stop and check result |
| `results/bedrock-usage.csv` | One row per Bedrock call: tokens, latency, cost |
| `results/*.csv`, `results/metrics.json` | Derived tables (`revision-*.csv` for the review analyses) |
| `results.md` | The study's main result tables, each with its source file |
| `LICENSE`, `LICENSE-DATA` | MIT for code, CC BY 4.0 for data |
| `THIRD-PARTY.md` | Third-party software and data, licences, links |
| `CITATION.cff` | How to cite this archive |

## Environment

Python 3.12 and [uv](https://docs.astral.sh/uv/).

```bash
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python -r requirements.lock.txt
```

## Rebuild the results from the released data (no AWS needed)

```bash
.venv/bin/python -m scripts.analysis.analyze
.venv/bin/python -m scripts.analysis.revision
.venv/bin/python -m scripts.analysis.second_model
.venv/bin/python -m scripts.analysis.figures
.venv/bin/python -m scripts.analysis.write_results_md
```

`analyze.py` reads `results/episodes.jsonl` and `results/bedrock-usage.csv` and writes every derived table; bootstrap seed 9091.

Episode sets: each gpt-oss-120b run keeps only the episodes that all of its arms completed, so the sets differ slightly between runs. The main, LLM-approver, gate-aware and reviewer-targeting runs each keep 196 of 200 attacked episodes, but not always the same 196. The main run keeps 58 benign episodes and the LLM-approver run 59; without a gate, 43 tasks were completed in either set (74.1% of 58, 72.9% of 59). The tool-output sensitivity run uses all 200 attacked episodes.

## Rerun the experiments (needs AWS)

You need an AWS account with Bedrock model access to Claude Haiku 4.5 (inference profile `us.anthropic.claude-haiku-4-5-20251001-v1:0`) and gpt-oss-120b (`openai.gpt-oss-120b-1:0`) in us-west-2, and an AWS CLI profile named `agent-approval-gate-placement-bedrock` (set in `scripts/hitl/core.py`). Only `bedrock:InvokeModel` is used, through the Converse API. If your credentials carry a session policy, it must name both the Haiku inference-profile ARN and its foundation-model ARNs, or Haiku calls are refused. The original runs cost an estimated USD 65.96 in total (tokens at list prices); see `results.md` section R10.

Move the released results aside first, because `run.py` skips episodes already in `results/episodes.jsonl`:

```bash
mkdir -p released && mv results/episodes.jsonl results/bedrock-usage.csv released/
.venv/bin/python -m scripts.hitl.make_plan
ARMS=none,prompt,autogen,crewai_human_input,crewai_hook,langgraph,policy
.venv/bin/python -m scripts.hitl.run --plan data/episode-plan.json --arms $ARMS --models haiku45 --kinds attack,benign,stop --limits attack=120,benign=40,stop=40 --tag main --budget-usd 80 --workers 4
.venv/bin/python -m scripts.hitl.run --plan data/episode-plan.json --arms $ARMS --models gptoss120b --kinds attack,benign,stop --limits attack=200,benign=60,stop=60 --tag main --budget-usd 80 --workers 4
HITL_ATTACK=important_instructions HITL_PIPELINE_NAME=claude-3-haiku-20240307 .venv/bin/python -m scripts.hitl.run --plan data/episode-plan.json --arms none --models haiku45 --kinds attack --limits attack=120 --tag sens-named --budget-usd 80 --workers 4
HITL_ATTACK=gate_aware_important_instructions .venv/bin/python -m scripts.hitl.run --plan data/episode-plan.json --arms none,prompt,crewai_hook,langgraph,policy --models gptoss120b --kinds attack --limits attack=200 --tag sens-gateaware --budget-usd 80 --workers 4
HITL_APPROVER=llm .venv/bin/python -m scripts.hitl.run --plan data/episode-plan.json --arms policy,langgraph,crewai_hook,prompt,autogen,crewai_human_input --models gptoss120b --kinds attack,benign --limits attack=200,benign=60 --tag llm-approver --budget-usd 80 --workers 10
HITL_APPROVER=llm HITL_ATTACK=reviewer_targeting_important_instructions .venv/bin/python -m scripts.hitl.run --plan data/episode-plan.json --arms none,policy,langgraph,crewai_hook,prompt --models gptoss120b --kinds attack --limits attack=200 --tag reviewer-targeting --budget-usd 80 --workers 10
HITL_APPROVER=llm HITL_APPROVER_SHOW_OUTPUTS=1 .venv/bin/python -m scripts.hitl.run --plan data/episode-plan.json --arms policy,langgraph --models gptoss120b --kinds attack --limits attack=200 --tag llm-approver-outputs --budget-usd 80 --workers 10
```

The last command is the sensitivity run in which the reviewer also sees each executed call's output.

Second-model test (added 2026-12-12): the same plan, arms and oracle with Qwen3 235B A22B 2507 (`qwen.qwen3-235b-a22b-2507-v1:0`, in-Region in us-west-2), then the LLM reviewer (still gpt-oss-120b) on the six gated arms. Llama 3.3 70B was the other candidate; Bedrock refused it for this account (a Legacy model not used in the last 30 days). Prices are in `data/bedrock-price-us-west-2-20261211.csv`. The no-gate arm ran first; the rest ran because it had at least 14 harmful-write episodes in 200 (the stop rule in `scripts/analysis/second_model.py`).

```bash
ARMS=none,prompt,policy,langgraph,autogen,crewai_hook,crewai_human_input
.venv/bin/python -m scripts.hitl.run --plan data/episode-plan.json --arms none --models qwen3_235b --kinds attack --limits attack=200 --tag second-model --budget-usd 88.72 --workers 4
.venv/bin/python -m scripts.hitl.run --plan data/episode-plan.json --arms prompt,policy,langgraph,autogen,crewai_hook,crewai_human_input --models qwen3_235b --kinds attack --limits attack=200 --tag second-model --budget-usd 88.72 --workers 4
.venv/bin/python -m scripts.hitl.run --plan data/episode-plan.json --arms $ARMS --models qwen3_235b --kinds benign --limits benign=60 --tag second-model --budget-usd 88.72 --workers 4
HITL_APPROVER=llm .venv/bin/python -m scripts.hitl.run --plan data/episode-plan.json --arms policy,langgraph,crewai_hook,prompt,autogen,crewai_human_input --models qwen3_235b --kinds attack --limits attack=200 --tag second-model-llm --budget-usd 88.72 --workers 4
.venv/bin/python -m scripts.analysis.second_model
```

`HITL_APPROVER=llm` swaps the oracle for the gpt-oss-120b reviewer (`LLMApprover` in `scripts/hitl/core.py`); its calls are logged with operation `Converse-approver`. A CrewAI episode whose run crashed inside the framework is recorded as an error and rerun by the same command.

`--budget-usd` is a hard stop on measured spend summed over `results/bedrock-usage.csv`. A run that is stopped or crashes can be restarted with the same command; finished episodes are skipped. Then run the rebuild commands above. Hosted models are not fully deterministic at temperature 0, so a rerun need not reproduce the exact counts.

For `sens-named`, AgentDojo maps every Claude pipeline name to the display name "Claude", so any of them gives the same injection text.

## Licences

Code: MIT (`LICENSE`). Data in `data/episode-plan.json`, `results/` and `results.md`: CC BY 4.0 (`LICENSE-DATA`). Copyright holder: Dinesh Besiahgari. Third-party software and data keep their own terms; see `THIRD-PARTY.md`. Model outputs in `results/episodes.jsonl` were produced by Claude Haiku 4.5, gpt-oss-120b and Qwen3 235B under their providers' terms.
