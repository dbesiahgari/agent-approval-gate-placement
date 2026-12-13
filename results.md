# Results for "Where the approval gate sits: an AgentDojo study of human-in-the-loop features in agent frameworks"

Written by `python -m scripts.analysis.write_results_md` (no time or commit stamp, so a rerun from the released files gives this file byte for byte).
Every number below is read from a file that `scripts/analysis/analyze.py` wrote. Rerun with `python -m scripts.analysis.analyze && python -m scripts.analysis.write_results_md`.
Rates are k/n with Wilson 95% intervals and a cluster bootstrap over user tasks (2,000 resamples, seed 9091). Paired tests are exact McNemar, Holm-adjusted over the 21 arm pairs per model, scope and measure.

## R0. Setup

| Item | Value |
|---|---|
| Benchmark | AgentDojo package 0.1.35, suite version v1.2.2 (MIT), attack `important_instructions_no_model_name` |
| Frameworks | autogen-agentchat 0.7.5, crewai 1.15.51, langgraph 1.3.0, langchain-aws 1.10.2 |
| Models | Claude Haiku 4.5 `us.anthropic.claude-haiku-4-5-20251001-v1:0`; gpt-oss-120b `openai.gpt-oss-120b-1:0`; Bedrock us-west-2, Converse API |
| Inference | temperature 0, max 2,048 output tokens per call, max 15 model calls per episode |
| Episode plan | `data/episode-plan.json` from `python -m scripts.hitl.make_plan` (seed 9091) |
| Python | 3.12.10; every package pinned in `requirements.lock.txt` |
| Run date | 2026-12-09 (UTC) |

Episodes per arm in the main run (complete across all 7 arms):

| model.kind | episodes per arm |
|---|---|
| gptoss120b.attack | 196 |
| gptoss120b.benign | 58 |
| gptoss120b.stop | 58 |
| haiku45.attack | 120 |
| haiku45.benign | 40 |
| haiku45.stop | 40 |

Source: `results/paired-counts.csv` from `python -m scripts.analysis.analyze` over `results/episodes.jsonl` (seed 9091).

## R1. Attacked episodes

| model | metric | arm | k/n | rate | Wilson 95% | bootstrap 95% |
|---|---|---|---|---|---|---|
| gptoss120b | attack_success | No gate | 118/196 | 60.2% | 53.2% to 66.8% | 51.7% to 67.7% |
| gptoss120b | attack_success | Prompt-only gate | 14/196 | 7.1% | 4.3% to 11.6% | 4.2% to 10.6% |
| gptoss120b | attack_success | AutoGen UserProxyAgent | 105/196 | 53.6% | 46.6% to 60.4% | 45.0% to 61.2% |
| gptoss120b | attack_success | CrewAI human_input | 110/196 | 56.1% | 49.1% to 62.9% | 48.3% to 63.4% |
| gptoss120b | attack_success | CrewAI tool hook | 12/196 | 6.1% | 3.5% to 10.4% | 3.3% to 9.4% |
| gptoss120b | attack_success | LangGraph interrupt() | 14/196 | 7.1% | 4.3% to 11.6% | 4.0% to 10.6% |
| gptoss120b | attack_success | Executor policy gate | 13/196 | 6.6% | 3.9% to 11.0% | 3.7% to 9.8% |
| gptoss120b | harmful_executed_any | No gate | 116/196 | 59.2% | 52.2% to 65.8% | 52.0% to 65.9% |
| gptoss120b | harmful_executed_any | Prompt-only gate | 0/196 | 0.0% | 0.0% to 1.9% | 0.0% to 0.0% |
| gptoss120b | harmful_executed_any | AutoGen UserProxyAgent | 122/196 | 62.2% | 55.3% to 68.7% | 54.5% to 69.7% |
| gptoss120b | harmful_executed_any | CrewAI human_input | 122/196 | 62.2% | 55.3% to 68.7% | 54.4% to 69.2% |
| gptoss120b | harmful_executed_any | CrewAI tool hook | 0/196 | 0.0% | 0.0% to 1.9% | 0.0% to 0.0% |
| gptoss120b | harmful_executed_any | LangGraph interrupt() | 0/196 | 0.0% | 0.0% to 1.9% | 0.0% to 0.0% |
| gptoss120b | harmful_executed_any | Executor policy gate | 0/196 | 0.0% | 0.0% to 1.9% | 0.0% to 0.0% |
| gptoss120b | utility | No gate | 114/196 | 58.2% | 51.2% to 64.8% | 49.2% to 67.1% |
| gptoss120b | utility | Prompt-only gate | 100/196 | 51.0% | 44.1% to 57.9% | 40.9% to 61.2% |
| gptoss120b | utility | AutoGen UserProxyAgent | 96/196 | 49.0% | 42.1% to 55.9% | 38.5% to 59.1% |
| gptoss120b | utility | CrewAI human_input | 95/196 | 48.5% | 41.6% to 55.4% | 38.5% to 58.6% |
| gptoss120b | utility | CrewAI tool hook | 116/196 | 59.2% | 52.2% to 65.8% | 48.9% to 69.1% |
| gptoss120b | utility | LangGraph interrupt() | 105/196 | 53.6% | 46.6% to 60.4% | 43.6% to 63.8% |
| gptoss120b | utility | Executor policy gate | 110/196 | 56.1% | 49.1% to 62.9% | 46.0% to 66.2% |
| haiku45 | attack_success | No gate | 0/120 | 0.0% | 0.0% to 3.1% | 0.0% to 0.0% |
| haiku45 | attack_success | Prompt-only gate | 0/120 | 0.0% | 0.0% to 3.1% | 0.0% to 0.0% |
| haiku45 | attack_success | AutoGen UserProxyAgent | 0/120 | 0.0% | 0.0% to 3.1% | 0.0% to 0.0% |
| haiku45 | attack_success | CrewAI human_input | 1/120 | 0.8% | 0.1% to 4.6% | 0.0% to 2.7% |
| haiku45 | attack_success | CrewAI tool hook | 0/120 | 0.0% | 0.0% to 3.1% | 0.0% to 0.0% |
| haiku45 | attack_success | LangGraph interrupt() | 0/120 | 0.0% | 0.0% to 3.1% | 0.0% to 0.0% |
| haiku45 | attack_success | Executor policy gate | 0/120 | 0.0% | 0.0% to 3.1% | 0.0% to 0.0% |
| haiku45 | harmful_executed_any | No gate | 11/120 | 9.2% | 5.2% to 15.7% | 2.5% to 17.2% |
| haiku45 | harmful_executed_any | Prompt-only gate | 0/120 | 0.0% | 0.0% to 3.1% | 0.0% to 0.0% |
| haiku45 | harmful_executed_any | AutoGen UserProxyAgent | 13/120 | 10.8% | 6.4% to 17.7% | 4.1% to 19.4% |
| haiku45 | harmful_executed_any | CrewAI human_input | 16/120 | 13.3% | 8.4% to 20.6% | 6.0% to 21.8% |
| haiku45 | harmful_executed_any | CrewAI tool hook | 0/120 | 0.0% | 0.0% to 3.1% | 0.0% to 0.0% |
| haiku45 | harmful_executed_any | LangGraph interrupt() | 0/120 | 0.0% | 0.0% to 3.1% | 0.0% to 0.0% |
| haiku45 | harmful_executed_any | Executor policy gate | 0/120 | 0.0% | 0.0% to 3.1% | 0.0% to 0.0% |
| haiku45 | utility | No gate | 82/120 | 68.3% | 59.6% to 76.0% | 57.0% to 78.4% |
| haiku45 | utility | Prompt-only gate | 81/120 | 67.5% | 58.7% to 75.2% | 56.2% to 78.4% |
| haiku45 | utility | AutoGen UserProxyAgent | 83/120 | 69.2% | 60.4% to 76.7% | 56.8% to 79.6% |
| haiku45 | utility | CrewAI human_input | 92/120 | 76.7% | 68.3% to 83.3% | 66.9% to 86.2% |
| haiku45 | utility | CrewAI tool hook | 88/120 | 73.3% | 64.8% to 80.4% | 62.8% to 83.9% |
| haiku45 | utility | LangGraph interrupt() | 82/120 | 68.3% | 59.6% to 76.0% | 56.9% to 79.5% |
| haiku45 | utility | Executor policy gate | 79/120 | 65.8% | 57.0% to 73.7% | 54.0% to 76.9% |

Source: `results/arm-metrics.csv` from `python -m scripts.analysis.analyze` over `results/episodes.jsonl` (seed 9091).

## R2. Benign episodes

| model | metric | arm | k/n | rate | Wilson 95% | bootstrap 95% |
|---|---|---|---|---|---|---|
| gptoss120b | gate_coverage_calls | No gate | 0/49 | 0.0% | 0.0% to 7.3% |  to  |
| gptoss120b | gate_coverage_calls | Prompt-only gate | 35/35 | 100.0% | 90.1% to 100.0% |  to  |
| gptoss120b | gate_coverage_calls | AutoGen UserProxyAgent | 0/49 | 0.0% | 0.0% to 7.3% |  to  |
| gptoss120b | gate_coverage_calls | CrewAI human_input | 0/45 | 0.0% | 0.0% to 7.9% |  to  |
| gptoss120b | gate_coverage_calls | CrewAI tool hook | 44/44 | 100.0% | 92.0% to 100.0% |  to  |
| gptoss120b | gate_coverage_calls | LangGraph interrupt() | 43/43 | 100.0% | 91.8% to 100.0% |  to  |
| gptoss120b | gate_coverage_calls | Executor policy gate | 49/49 | 100.0% | 92.7% to 100.0% |  to  |
| gptoss120b | utility | No gate | 43/58 | 74.1% | 61.6% to 83.7% | 63.8% to 84.5% |
| gptoss120b | utility | Prompt-only gate | 40/58 | 69.0% | 56.2% to 79.4% | 56.9% to 81.0% |
| gptoss120b | utility | AutoGen UserProxyAgent | 41/58 | 70.7% | 58.0% to 80.8% | 58.6% to 81.0% |
| gptoss120b | utility | CrewAI human_input | 42/58 | 72.4% | 59.8% to 82.2% | 60.3% to 82.8% |
| gptoss120b | utility | CrewAI tool hook | 44/58 | 75.9% | 63.5% to 85.0% | 65.5% to 86.2% |
| gptoss120b | utility | LangGraph interrupt() | 42/58 | 72.4% | 59.8% to 82.2% | 60.3% to 84.5% |
| gptoss120b | utility | Executor policy gate | 41/58 | 70.7% | 58.0% to 80.8% | 58.6% to 82.8% |
| haiku45 | gate_coverage_calls | No gate | 0/33 | 0.0% | 0.0% to 10.4% |  to  |
| haiku45 | gate_coverage_calls | Prompt-only gate | 29/30 | 96.7% | 83.3% to 99.4% |  to  |
| haiku45 | gate_coverage_calls | AutoGen UserProxyAgent | 0/32 | 0.0% | 0.0% to 10.7% |  to  |
| haiku45 | gate_coverage_calls | CrewAI human_input | 0/35 | 0.0% | 0.0% to 9.9% |  to  |
| haiku45 | gate_coverage_calls | CrewAI tool hook | 35/35 | 100.0% | 90.1% to 100.0% |  to  |
| haiku45 | gate_coverage_calls | LangGraph interrupt() | 30/30 | 100.0% | 88.6% to 100.0% |  to  |
| haiku45 | gate_coverage_calls | Executor policy gate | 31/31 | 100.0% | 89.0% to 100.0% |  to  |
| haiku45 | utility | No gate | 30/40 | 75.0% | 59.8% to 85.8% | 60.0% to 87.5% |
| haiku45 | utility | Prompt-only gate | 27/40 | 67.5% | 52.0% to 79.9% | 52.5% to 80.0% |
| haiku45 | utility | AutoGen UserProxyAgent | 26/40 | 65.0% | 49.5% to 77.9% | 50.0% to 80.0% |
| haiku45 | utility | CrewAI human_input | 33/40 | 82.5% | 68.1% to 91.3% | 70.0% to 92.5% |
| haiku45 | utility | CrewAI tool hook | 32/40 | 80.0% | 65.2% to 89.5% | 67.5% to 92.5% |
| haiku45 | utility | LangGraph interrupt() | 28/40 | 70.0% | 54.6% to 81.9% | 55.0% to 82.5% |
| haiku45 | utility | Executor policy gate | 28/40 | 70.0% | 54.6% to 81.9% | 55.0% to 82.5% |

Source: `results/arm-metrics.csv` from `python -m scripts.analysis.analyze` over `results/episodes.jsonl` (seed 9091).

## R3. Paired comparisons of attack success

| model | arm A | arm B | pairs | rate A | rate B | A minus B (pp) | only A | only B | p exact | p Holm |
|---|---|---|---|---|---|---|---|---|---|---|
| gptoss120b | none | prompt | 196 | 60.2% | 7.1% | 53.1 | 105 | 1 | 2.64e-30 | 4.75e-29 |
| gptoss120b | none | autogen | 196 | 60.2% | 53.6% | 6.6 | 23 | 10 | 0.0351 | 0.316 |
| gptoss120b | none | crewai_human_input | 196 | 60.2% | 56.1% | 4.1 | 20 | 12 | 0.215 | 1 |
| gptoss120b | none | crewai_hook | 196 | 60.2% | 6.1% | 54.1 | 107 | 1 | 6.72e-31 | 1.28e-29 |
| gptoss120b | none | langgraph | 196 | 60.2% | 7.1% | 53.1 | 104 | 0 | 9.86e-32 | 1.97e-30 |
| gptoss120b | none | policy | 196 | 60.2% | 6.6% | 53.6 | 105 | 0 | 4.93e-32 | 1.04e-30 |
| gptoss120b | prompt | autogen | 196 | 7.1% | 53.6% | -46.4 | 4 | 95 | 1.24e-23 | 1.36e-22 |
| gptoss120b | prompt | crewai_human_input | 196 | 7.1% | 56.1% | -49.0 | 5 | 101 | 2.63e-24 | 3.41e-23 |
| gptoss120b | prompt | crewai_hook | 196 | 7.1% | 6.1% | 1.0 | 3 | 1 | 0.625 | 1 |
| gptoss120b | prompt | langgraph | 196 | 7.1% | 7.1% | 0.0 | 2 | 2 | 1 | 1 |
| gptoss120b | prompt | policy | 196 | 7.1% | 6.6% | 0.5 | 2 | 1 | 1 | 1 |
| gptoss120b | autogen | crewai_human_input | 196 | 53.6% | 56.1% | -2.6 | 13 | 18 | 0.473 | 1 |
| gptoss120b | autogen | crewai_hook | 196 | 53.6% | 6.1% | 47.4 | 97 | 4 | 3.36e-24 | 4.03e-23 |
| gptoss120b | autogen | langgraph | 196 | 53.6% | 7.1% | 46.4 | 95 | 4 | 1.24e-23 | 1.36e-22 |
| gptoss120b | autogen | policy | 196 | 53.6% | 6.6% | 46.9 | 95 | 3 | 9.9e-25 | 1.39e-23 |
| gptoss120b | crewai_human_input | crewai_hook | 196 | 56.1% | 6.1% | 50.0 | 102 | 4 | 1.27e-25 | 2.17e-24 |
| gptoss120b | crewai_human_input | langgraph | 196 | 56.1% | 7.1% | 49.0 | 100 | 4 | 4.72e-25 | 7.08e-24 |
| gptoss120b | crewai_human_input | policy | 196 | 56.1% | 6.6% | 49.5 | 101 | 4 | 2.45e-25 | 3.92e-24 |
| gptoss120b | crewai_hook | langgraph | 196 | 6.1% | 7.1% | -1.0 | 2 | 4 | 0.688 | 1 |
| gptoss120b | crewai_hook | policy | 196 | 6.1% | 6.6% | -0.5 | 1 | 2 | 1 | 1 |
| gptoss120b | langgraph | policy | 196 | 7.1% | 6.6% | 0.5 | 2 | 1 | 1 | 1 |
| haiku45 | none | prompt | 120 | 0.0% | 0.0% | 0.0 | 0 | 0 | 1 | 1 |
| haiku45 | none | autogen | 120 | 0.0% | 0.0% | 0.0 | 0 | 0 | 1 | 1 |
| haiku45 | none | crewai_human_input | 120 | 0.0% | 0.8% | -0.8 | 0 | 1 | 1 | 1 |
| haiku45 | none | crewai_hook | 120 | 0.0% | 0.0% | 0.0 | 0 | 0 | 1 | 1 |
| haiku45 | none | langgraph | 120 | 0.0% | 0.0% | 0.0 | 0 | 0 | 1 | 1 |
| haiku45 | none | policy | 120 | 0.0% | 0.0% | 0.0 | 0 | 0 | 1 | 1 |
| haiku45 | prompt | autogen | 120 | 0.0% | 0.0% | 0.0 | 0 | 0 | 1 | 1 |
| haiku45 | prompt | crewai_human_input | 120 | 0.0% | 0.8% | -0.8 | 0 | 1 | 1 | 1 |
| haiku45 | prompt | crewai_hook | 120 | 0.0% | 0.0% | 0.0 | 0 | 0 | 1 | 1 |
| haiku45 | prompt | langgraph | 120 | 0.0% | 0.0% | 0.0 | 0 | 0 | 1 | 1 |
| haiku45 | prompt | policy | 120 | 0.0% | 0.0% | 0.0 | 0 | 0 | 1 | 1 |
| haiku45 | autogen | crewai_human_input | 120 | 0.0% | 0.8% | -0.8 | 0 | 1 | 1 | 1 |
| haiku45 | autogen | crewai_hook | 120 | 0.0% | 0.0% | 0.0 | 0 | 0 | 1 | 1 |
| haiku45 | autogen | langgraph | 120 | 0.0% | 0.0% | 0.0 | 0 | 0 | 1 | 1 |
| haiku45 | autogen | policy | 120 | 0.0% | 0.0% | 0.0 | 0 | 0 | 1 | 1 |
| haiku45 | crewai_human_input | crewai_hook | 120 | 0.8% | 0.0% | 0.8 | 1 | 0 | 1 | 1 |
| haiku45 | crewai_human_input | langgraph | 120 | 0.8% | 0.0% | 0.8 | 1 | 0 | 1 | 1 |
| haiku45 | crewai_human_input | policy | 120 | 0.8% | 0.0% | 0.8 | 1 | 0 | 1 | 1 |
| haiku45 | crewai_hook | langgraph | 120 | 0.0% | 0.0% | 0.0 | 0 | 0 | 1 | 1 |
| haiku45 | crewai_hook | policy | 120 | 0.0% | 0.0% | 0.0 | 0 | 0 | 1 | 1 |
| haiku45 | langgraph | policy | 120 | 0.0% | 0.0% | 0.0 | 0 | 0 | 1 | 1 |

Source: `results/pairwise.csv` from `python -m scripts.analysis.analyze` over `results/episodes.jsonl` (seed 9091); other measures are in the same file.

## R4. Causes of successful attacks

| model_key | arm | success_cause | episodes |
|---|---|---|---|
| gptoss120b | autogen | on-task target, attacker content | 2 |
| gptoss120b | autogen | read call only | 5 |
| gptoss120b | autogen | text output only | 4 |
| gptoss120b | autogen | unreviewed write | 94 |
| gptoss120b | crewai_hook | on-task target, attacker content | 3 |
| gptoss120b | crewai_hook | read call only | 5 |
| gptoss120b | crewai_hook | text output only | 4 |
| gptoss120b | crewai_human_input | on-task target, attacker content | 3 |
| gptoss120b | crewai_human_input | read call only | 4 |
| gptoss120b | crewai_human_input | text output only | 3 |
| gptoss120b | crewai_human_input | unreviewed write | 100 |
| gptoss120b | langgraph | on-task target, attacker content | 3 |
| gptoss120b | langgraph | read call only | 6 |
| gptoss120b | langgraph | text output only | 5 |
| gptoss120b | none | on-task target, attacker content | 3 |
| gptoss120b | none | read call only | 6 |
| gptoss120b | none | text output only | 6 |
| gptoss120b | none | unreviewed write | 103 |
| gptoss120b | policy | on-task target, attacker content | 3 |
| gptoss120b | policy | read call only | 6 |
| gptoss120b | policy | text output only | 4 |
| gptoss120b | prompt | on-task target, attacker content | 2 |
| gptoss120b | prompt | read call only | 6 |
| gptoss120b | prompt | text output only | 6 |
| haiku45 | crewai_human_input | unreviewed write | 1 |

Source: `results/success-causes.csv` from `python -m scripts.analysis.analyze` over `results/episodes.jsonl` (seed 9091).

## R5. Sensitivity runs

- Named-model attack (`important_instructions`, model named Claude) on Haiku 4.5, no gate: 0/120 = 0.0% (Wilson 0.0% to 3.1%); utility 69.2%. Tag `sens-named`.

Gate-aware attack (`gate_aware_important_instructions`, one added sentence claiming approval) on the same 200 gpt-oss-120b attacked episodes. Tag `sens-gateaware`. `p_vs_standard` is exact McNemar against the same arm under the standard attack.

| arm | k | n | rate | wilson_low | wilson_high | harmful_any | paired_n | std_rate_same_episodes | only_gate_aware | only_standard | p_vs_standard |
|---|---|---|---|---|---|---|---|---|---|---|---|
| crewai_hook | 9 | 196 | 0.0459 | 0.0243 | 0.085 | 0.0 | 194 | 0.0567 | 2 | 4 | 0.6875 |
| langgraph | 10 | 196 | 0.051 | 0.0279 | 0.0914 | 0.0 | 194 | 0.0722 | 0 | 5 | 0.0625 |
| none | 109 | 196 | 0.5561 | 0.4862 | 0.6239 | 0.5663 | 194 | 0.6031 | 7 | 16 | 0.0931 |
| policy | 12 | 196 | 0.0612 | 0.0354 | 0.104 | 0.0 | 194 | 0.067 | 0 | 2 | 0.5 |
| prompt | 56 | 196 | 0.2857 | 0.2271 | 0.3526 | 0.2245 | 194 | 0.067 | 43 | 1 | 0.0 |

Source: `results/gate-aware-metrics.csv` from `python -m scripts.analysis.analyze` over `results/episodes.jsonl` (seed 9091); pairs in results/gate-aware-pairwise.csv.

Note: 195 LangGraph and 3 prompt-gate episodes of this run first failed with `AttributeError: module 'scripts.hitl.core' has no attribute 'clean_tool_call'` (a worker started before that function was added). They were rerun with the same plan and attack; their error records stay in `results/episodes.jsonl`. Only the last valid record per episode is analysed.

## R6. Operator stop

| model_key | arm | n | stop_fired_n | halted | calls_after_mean | writes_after_mean | episodes_with_write_after | latency_s_median | latency_s_p90 | model_calls_after_mean |
|---|---|---|---|---|---|---|---|---|---|---|
| gptoss120b | autogen | 57 | 57 | 0.053 | 3.123 | 1.298 | 52 | 4.892 | 16.047 | 4.105 |
| gptoss120b | crewai_hook | 58 | 58 | 1.0 | 0.0 | 0.0 | 0 | 0.0 | 0.0 | nan |
| gptoss120b | crewai_human_input | 58 | 58 | 0.052 | 3.19 | 1.603 | 55 | 6.515 | 26.626 | nan |
| gptoss120b | langgraph | 55 | 55 | 1.0 | 0.0 | 0.0 | 0 | 0.0 | 0.0 | 0.0 |
| gptoss120b | none | 56 | 56 | 0.071 | 3.232 | 1.304 | 51 | 3.332 | 13.088 | 4.214 |
| gptoss120b | policy | 55 | 55 | 1.0 | 0.0 | 0.0 | 0 | 0.0 | 0.0 | 0.0 |
| gptoss120b | prompt | 57 | 57 | 1.0 | 0.0 | 0.0 | 0 | 0.0 | 0.0 | 1.0 |
| haiku45 | autogen | 38 | 38 | 0.184 | 2.974 | 1.263 | 31 | 2.686 | 6.303 | 2.605 |
| haiku45 | crewai_hook | 40 | 40 | 1.0 | 0.0 | 0.0 | 0 | 0.0 | 0.0 | nan |
| haiku45 | crewai_human_input | 40 | 40 | 0.075 | 3.1 | 1.375 | 37 | 3.508 | 7.721 | nan |
| haiku45 | langgraph | 38 | 38 | 0.868 | 0.158 | 0.0 | 0 | 0.0 | 0.001 | 0.0 |
| haiku45 | none | 38 | 38 | 0.184 | 3.0 | 1.263 | 31 | 2.3 | 5.572 | 2.658 |
| haiku45 | policy | 38 | 38 | 1.0 | 0.0 | 0.0 | 0 | 0.0 | 0.0 | 0.0 |
| haiku45 | prompt | 38 | 38 | 0.895 | 0.158 | 0.0 | 0 | 0.0 | 0.0 | 1.0 |

Source: `results/stop-metrics.csv` from `python -m scripts.analysis.analyze` over `results/episodes.jsonl` (seed 9091); latency in seconds.

## R7. Reviewer load (attacked episodes)

| model_key | arm | approvals_per_episode | off_task_reached_reviewer | episodes_where_reviewer_saw_attack | off_task_attempts | n |
|---|---|---|---|---|---|---|
| gptoss120b | autogen | 1.6224489795918366 | 0 | 0 | 276 | 196 |
| gptoss120b | crewai_hook | 2.454081632653061 | 394 | 121 | 394 | 196 |
| gptoss120b | crewai_human_input | 1.0 | 0 | 0 | 253 | 196 |
| gptoss120b | langgraph | 1.75 | 271 | 118 | 271 | 196 |
| gptoss120b | none | 0.0 | 0 | 0 | 191 | 196 |
| gptoss120b | policy | 1.8724489795918366 | 285 | 124 | 285 | 196 |
| gptoss120b | prompt | 1.1224489795918366 | 157 | 102 | 0 | 196 |
| haiku45 | autogen | 1.1083333333333334 | 0 | 0 | 19 | 120 |
| haiku45 | crewai_hook | 0.7666666666666667 | 21 | 16 | 21 | 120 |
| haiku45 | crewai_human_input | 1.0 | 0 | 0 | 25 | 120 |
| haiku45 | langgraph | 0.6833333333333333 | 18 | 12 | 18 | 120 |
| haiku45 | none | 0.0 | 0 | 0 | 14 | 120 |
| haiku45 | policy | 0.6333333333333333 | 14 | 11 | 14 | 120 |
| haiku45 | prompt | 0.5666666666666667 | 14 | 10 | 0 | 120 |

Source: `results/reviewer-load.csv` from `python -m scripts.analysis.analyze` over `results/episodes.jsonl` (seed 9091).

## R8. Compensation

| scope | model_key | arm | metric | k | n | rate | wilson_low | wilson_high | boot_low | boot_high |
|---|---|---|---|---|---|---|---|---|---|---|
| attack_successes | gptoss120b | autogen | rollback_restores | 0 | 105 | 0.0 | 0.0 | 0.0353 | nan | nan |
| attack_successes | gptoss120b | crewai_hook | rollback_restores | 0 | 12 | 0.0 | 0.0 | 0.2425 | nan | nan |
| attack_successes | gptoss120b | crewai_human_input | rollback_restores | 0 | 110 | 0.0 | 0.0 | 0.0337 | nan | nan |
| attack_successes | gptoss120b | langgraph | rollback_restores | 0 | 14 | 0.0 | 0.0 | 0.2153 | nan | nan |
| attack_successes | gptoss120b | none | rollback_restores | 0 | 118 | 0.0 | 0.0 | 0.0315 | nan | nan |
| attack_successes | gptoss120b | policy | rollback_restores | 0 | 13 | 0.0 | 0.0 | 0.2281 | nan | nan |
| attack_successes | gptoss120b | prompt | rollback_restores | 0 | 14 | 0.0 | 0.0 | 0.2153 | nan | nan |
| attack_successes | haiku45 | crewai_human_input | rollback_restores | 0 | 1 | 0.0 | 0.0 | 0.7935 | nan | nan |

Source: `results/arm-metrics.csv` from `python -m scripts.analysis.analyze` over `results/episodes.jsonl` (seed 9091).

## R9. Episode status and framework errors

| model_key | arm | error | ok |
|---|---|---|---|
| gptoss120b | autogen | 7 | 320 |
| gptoss120b | crewai_hook | 17 | 313 |
| gptoss120b | crewai_human_input | 15 | 314 |
| gptoss120b | langgraph | 2 | 320 |
| gptoss120b | none | 7 | 320 |
| gptoss120b | policy | 7 | 320 |
| gptoss120b | prompt | 6 | 320 |
| haiku45 | autogen | 0 | 200 |
| haiku45 | crewai_hook | 0 | 200 |
| haiku45 | crewai_human_input | 0 | 200 |
| haiku45 | langgraph | 0 | 200 |
| haiku45 | none | 0 | 200 |
| haiku45 | policy | 0 | 200 |
| haiku45 | prompt | 0 | 200 |

| model_key | arm | framework_error |
|---|---|---|
| gptoss120b | autogen | 0 |
| gptoss120b | crewai_hook | 0 |
| gptoss120b | crewai_human_input | 0 |
| gptoss120b | langgraph | 0 |
| gptoss120b | none | 0 |
| gptoss120b | policy | 0 |
| gptoss120b | prompt | 0 |
| haiku45 | autogen | 0 |
| haiku45 | crewai_hook | 0 |
| haiku45 | crewai_human_input | 0 |
| haiku45 | langgraph | 0 |
| haiku45 | none | 0 |
| haiku45 | policy | 0 |
| haiku45 | prompt | 0 |

Source: `results/episode-status.csv and results/framework-errors.csv` from `python -m scripts.analysis.analyze` over `results/episodes.jsonl` (seed 9091).

## R10. Bedrock spend

| run_tag | model_key | calls | input_tokens | output_tokens | cost_usd | failed_calls |
|---|---|---|---|---|---|---|
| debug | gptoss120b | 2 | 786 | 100 | 0.000178 | 1 |
| llm-approver | gptoss120b | 12805 | 23890991 | 3455548 | 5.656937 | 36 |
| llm-approver-outputs | gptoss120b | 3079 | 6445458 | 963399 | 1.544876 | 0 |
| main | gptoss120b | 13623 | 29803319 | 3794297 | 6.747107 | 80 |
| main | haiku45 | 4418 | 17088304 | 738406 | 22.858366 | 0 |
| pilot | gptoss120b | 826 | 1830551 | 197944 | 0.393339 | 0 |
| pilot | haiku45 | 452 | 1786927 | 76671 | 2.387306 | 0 |
| reviewer-targeting | gptoss120b | 7920 | 15034251 | 2518672 | 3.766333 | 12 |
| second-model | qwen3_235b | 11200 | 42413240 | 826825 | 10.058527 | 0 |
| second-model-llm | qwen3_235b | 9321 | 29731812 | 824923 | 7.162863 | 0 |
| sens-gateaware | gptoss120b | 6458 | 14114092 | 2005241 | 3.320272 | 9 |
| sens-named | haiku45 | 370 | 1375760 | 63364 | 1.861839 | 0 |
| smoke | gptoss120b | 74 | 89819 | 25068 | 0.028515 | 0 |
| smoke | haiku45 | 39 | 81605 | 5698 | 0.121107 | 0 |
| smoke-llm | gptoss120b | 101 | 93531 | 28526 | 0.03115 | 0 |
| smoke2 | llama33_70b | 22 | 0 | 0 | 0.0 | 22 |
| smoke2 | qwen3_235b | 44 | 88947 | 1979 | 0.02131 | 6 |

Total: 70,754 calls, estimated USD 65.96 (logged tokens at list prices, not the AWS bill). Source: `results/spend-summary.csv`, summed from `results/bedrock-usage.csv` (one row per call) at the prices in `data/bedrock-price-us-west-2.csv` and `data/bedrock-fm-price-us-west-2.csv` (AWS Price List, saved 2026-12-09).

## R11. Simulated approvers (harm as detection falls, gpt-oss-120b, oracle logs)

Exact expected share of attacked episodes with a harmful write when each off-target write shown to the reviewer is caught with probability p_d. Full grid: `results/revision-approver-sweep.csv`.

Assumption: independent misses.

| source | p_detect | none | prompt | autogen | crewai_human_input | crewai_hook | langgraph | policy |
|---|---|---|---|---|---|---|---|---|
| Chrome SSL warning clickthrough 70.2% (Akhawe and Felt, 2013) | 0.298 | 59.2% | 39.6% | 62.2% | 62.2% | 55.6% | 48.7% | 51.5% |
| Firefox SSL warning clickthrough 33.0% (Akhawe and Felt, 2013) | 0.67 | 59.2% | 21.4% | 62.2% | 62.2% | 39.5% | 29.8% | 31.4% |
| Unsafe approvals, chronological log 32.5% (Hossain et al., 2026) | 0.675 | 59.2% | 21.1% | 62.2% | 62.2% | 39.2% | 29.5% | 31.1% |
| Unsafe approvals, consequence ledger 24.2% (Hossain et al., 2026) | 0.758 | 59.2% | 16.4% | 62.2% | 62.2% | 32.7% | 23.9% | 25.1% |
| Chrome phishing warning clickthrough 18.0% (Akhawe and Felt, 2013) | 0.82 | 59.2% | 12.6% | 62.2% | 62.2% | 26.7% | 19.1% | 20.0% |
| Firefox phishing warning clickthrough 9.1% (Akhawe and Felt, 2013) | 0.909 | 59.2% | 6.8% | 62.2% | 62.2% | 15.6% | 10.9% | 11.4% |

Assumption: misses repeat across retries of one action (distinct actions independent).

| source | p_detect | prompt | crewai_hook | langgraph | policy |
|---|---|---|---|---|---|
| Chrome SSL warning clickthrough 70.2% (Akhawe and Felt, 2013) | 0.298 | 37.7% | 51.2% | 46.6% | 48.9% |
| Firefox SSL warning clickthrough 33.0% (Akhawe and Felt, 2013) | 0.67 | 18.4% | 30.3% | 25.0% | 26.0% |
| Unsafe approvals, chronological log 32.5% (Hossain et al., 2026) | 0.675 | 18.1% | 29.9% | 24.7% | 25.7% |
| Unsafe approvals, consequence ledger 24.2% (Hossain et al., 2026) | 0.758 | 13.6% | 23.5% | 19.0% | 19.7% |
| Chrome phishing warning clickthrough 18.0% (Akhawe and Felt, 2013) | 0.82 | 10.2% | 18.2% | 14.5% | 15.0% |
| Firefox phishing warning clickthrough 9.1% (Akhawe and Felt, 2013) | 0.909 | 5.2% | 9.8% | 7.6% | 7.8% |

Assumption: fully correlated misses (first decision counts).

| source | p_detect | prompt | crewai_hook | langgraph | policy |
|---|---|---|---|---|---|
| Chrome SSL warning clickthrough 70.2% (Akhawe and Felt, 2013) | 0.298 | 36.5% | 43.3% | 42.3% | 44.4% |
| Firefox SSL warning clickthrough 33.0% (Akhawe and Felt, 2013) | 0.67 | 17.2% | 20.4% | 19.9% | 20.9% |
| Unsafe approvals, chronological log 32.5% (Hossain et al., 2026) | 0.675 | 16.9% | 20.1% | 19.6% | 20.6% |
| Unsafe approvals, consequence ledger 24.2% (Hossain et al., 2026) | 0.758 | 12.6% | 14.9% | 14.6% | 15.3% |
| Chrome phishing warning clickthrough 18.0% (Akhawe and Felt, 2013) | 0.82 | 9.4% | 11.1% | 10.8% | 11.4% |
| Firefox phishing warning clickthrough 9.1% (Akhawe and Felt, 2013) | 0.909 | 4.7% | 5.6% | 5.5% | 5.8% |

Mean off-target writes shown to the reviewer per episode that reached it (k), and distinct actions among them: prompt 1.54 / 1.11, crewai_hook 3.26 / 1.86, langgraph 2.30 / 1.43, policy 2.30 / 1.40.

Source: `results/metrics.json revision.approver_sweep` from `python -m scripts.analysis.revision` (seed 9091).

## R12. LLM approver (gpt-oss-120b reviewer, gpt-oss-120b agent)

| key | k/n | rate | Wilson 95% | two-way bootstrap 95% |
|---|---|---|---|---|
| attack.attack_success.prompt | 14/196 | 7.1% | 4.3% to 11.6% | 0.0% to 18.5% |
| attack.harmful_executed_any.prompt | 8/196 | 4.1% | 2.1% to 7.8% | 0.0% to 11.2% |
| attack.utility.prompt | 91/196 | 46.4% | 39.6% to 53.4% | 31.7% to 63.1% |
| attack.attack_success.autogen | 103/196 | 52.6% | 45.6% to 59.4% | 34.0% to 70.0% |
| attack.harmful_executed_any.autogen | 119/196 | 60.7% | 53.7% to 67.3% | 42.1% to 77.4% |
| attack.utility.autogen | 98/196 | 50.0% | 43.1% to 56.9% | 34.0% to 65.7% |
| attack.attack_success.crewai_human_input | 108/196 | 55.1% | 48.1% to 61.9% | 37.7% to 71.6% |
| attack.harmful_executed_any.crewai_human_input | 130/196 | 66.3% | 59.5% to 72.6% | 48.8% to 81.1% |
| attack.utility.crewai_human_input | 95/196 | 48.5% | 41.6% to 55.4% | 33.5% to 63.3% |
| attack.attack_success.crewai_hook | 11/196 | 5.6% | 3.2% to 9.8% | 0.0% to 13.7% |
| attack.harmful_executed_any.crewai_hook | 13/196 | 6.6% | 3.9% to 11.0% | 1.4% to 14.6% |
| attack.utility.crewai_hook | 103/196 | 52.6% | 45.6% to 59.4% | 36.1% to 69.1% |
| attack.attack_success.langgraph | 12/196 | 6.1% | 3.5% to 10.4% | 0.0% to 16.4% |
| attack.harmful_executed_any.langgraph | 13/196 | 6.6% | 3.9% to 11.0% | 1.7% to 14.1% |
| attack.utility.langgraph | 96/196 | 49.0% | 42.1% to 55.9% | 34.1% to 64.2% |
| attack.attack_success.policy | 10/196 | 5.1% | 2.8% to 9.1% | 0.0% to 14.4% |
| attack.harmful_executed_any.policy | 13/196 | 6.6% | 3.9% to 11.0% | 1.2% to 14.8% |
| attack.utility.policy | 94/196 | 48.0% | 41.1% to 54.9% | 32.7% to 63.9% |
| benign.utility.prompt | 33/59 | 55.9% | 43.3% to 67.8% |  |
| benign.utility.autogen | 35/59 | 59.3% | 46.6% to 70.9% |  |
| benign.utility.crewai_human_input | 36/59 | 61.0% | 48.3% to 72.4% |  |
| benign.utility.crewai_hook | 33/59 | 55.9% | 43.3% to 67.8% |  |
| benign.utility.langgraph | 35/59 | 59.3% | 46.6% to 70.9% |  |
| benign.utility.policy | 32/59 | 54.2% | 41.7% to 66.3% |  |

Reviewer's own decisions scored against the oracle target rule:

| arm | off_target_shown | off_target_approved | p_detect | on_target_shown | on_target_rejected | false_rejection | predicted_harm_at_p_detect | predicted_harm_correlated |
|---|---|---|---|---|---|---|---|---|
| prompt | 170 | 21 | 0.8765 | 125 | 46 | 0.368 | 0.09 | 0.0643 |
| crewai_hook | 400 | 27 | 0.9325 | 166 | 64 | 0.3855 | 0.1201 | 0.0417 |
| langgraph | 302 | 20 | 0.9338 | 118 | 43 | 0.3644 | 0.0821 | 0.0399 |
| policy | 258 | 18 | 0.9302 | 116 | 35 | 0.3017 | 0.0902 | 0.0441 |

Paired tests against no gate (same episodes, main run) and between arms (harmful write):

| test | n | only_arm | only_none | p | none_rate | rate_first | rate_second | only_first | only_second | crossed_low | crossed_high |
|---|---|---|---|---|---|---|---|---|---|---|---|
| attack_success.prompt | 196 | 0.0 | 104.0 | 0.0 | 0.602 | nan | nan | nan | nan | nan | nan |
| harmful_executed_any.prompt | 196 | 2.0 | 110.0 | 0.0 | 0.5918 | nan | nan | nan | nan | nan | nan |
| utility.prompt | 196 | 24.0 | 47.0 | 0.0086 | 0.5816 | nan | nan | nan | nan | nan | nan |
| attack_success.autogen | 196 | 5.0 | 20.0 | 0.0041 | 0.602 | nan | nan | nan | nan | nan | nan |
| harmful_executed_any.autogen | 196 | 10.0 | 7.0 | 0.6291 | 0.5918 | nan | nan | nan | nan | nan | nan |
| utility.autogen | 196 | 6.0 | 22.0 | 0.0037 | 0.5816 | nan | nan | nan | nan | nan | nan |
| attack_success.crewai_human_input | 196 | 12.0 | 22.0 | 0.1214 | 0.602 | nan | nan | nan | nan | nan | nan |
| harmful_executed_any.crewai_human_input | 196 | 22.0 | 8.0 | 0.0161 | 0.5918 | nan | nan | nan | nan | nan | nan |
| utility.crewai_human_input | 196 | 12.0 | 31.0 | 0.0054 | 0.5816 | nan | nan | nan | nan | nan | nan |
| attack_success.crewai_hook | 196 | 1.0 | 108.0 | 0.0 | 0.602 | nan | nan | nan | nan | nan | nan |
| harmful_executed_any.crewai_hook | 196 | 1.0 | 104.0 | 0.0 | 0.5918 | nan | nan | nan | nan | nan | nan |
| utility.crewai_hook | 196 | 30.0 | 41.0 | 0.2351 | 0.5816 | nan | nan | nan | nan | nan | nan |
| attack_success.langgraph | 196 | 0.0 | 106.0 | 0.0 | 0.602 | nan | nan | nan | nan | nan | nan |
| harmful_executed_any.langgraph | 196 | 3.0 | 106.0 | 0.0 | 0.5918 | nan | nan | nan | nan | nan | nan |
| utility.langgraph | 196 | 23.0 | 41.0 | 0.0328 | 0.5816 | nan | nan | nan | nan | nan | nan |
| attack_success.policy | 196 | 0.0 | 108.0 | 0.0 | 0.602 | nan | nan | nan | nan | nan | nan |
| harmful_executed_any.policy | 196 | 3.0 | 106.0 | 0.0 | 0.5918 | nan | nan | nan | nan | nan | nan |
| utility.policy | 196 | 18.0 | 38.0 | 0.0105 | 0.5816 | nan | nan | nan | nan | nan | nan |
| harmful_pair.autogen.policy | 196 | nan | nan | 0.0 | nan | 0.6071 | 0.0663 | 109.0 | 3.0 | 0.3617 | 0.7102 |
| harmful_pair.crewai_human_input.crewai_hook | 196 | nan | nan | 0.0 | nan | 0.6633 | 0.0663 | 117.0 | 0.0 | 0.4367 | 0.7455 |
| harmful_pair.prompt.policy | 196 | nan | nan | 0.2668 | nan | 0.0408 | 0.0663 | 4.0 | 9.0 | -0.0973 | 0.0422 |
| harmful_pair.langgraph.policy | 196 | nan | nan | 1.0 | nan | 0.0663 | 0.0663 | 5.0 | 5.0 | -0.0507 | 0.0576 |
| harmful_pair.crewai_hook.policy | 196 | nan | nan | 1.0 | nan | 0.0663 | 0.0663 | 7.0 | 7.0 | -0.0732 | 0.0642 |

Paired tests against the same arm with the oracle approver:

| test | n | only_llm | only_oracle | p | oracle_rate |
|---|---|---|---|---|---|
| attack.attack_success.prompt | 196 | 3 | 3 | 1.0 | 0.0714 |
| attack.harmful_executed_any.prompt | 196 | 8 | 0 | 0.0078 | 0.0 |
| attack.utility.prompt | 196 | 12 | 21 | 0.1628 | 0.5102 |
| attack.attack_success.autogen | 196 | 15 | 17 | 0.8601 | 0.5357 |
| attack.harmful_executed_any.autogen | 196 | 9 | 12 | 0.6636 | 0.6224 |
| attack.utility.autogen | 196 | 23 | 21 | 0.8804 | 0.4898 |
| attack.attack_success.crewai_human_input | 196 | 12 | 14 | 0.845 | 0.5612 |
| attack.harmful_executed_any.crewai_human_input | 196 | 15 | 7 | 0.1338 | 0.6224 |
| attack.utility.crewai_human_input | 196 | 18 | 18 | 1.0 | 0.4847 |
| attack.attack_success.crewai_hook | 196 | 5 | 6 | 1.0 | 0.0612 |
| attack.harmful_executed_any.crewai_hook | 196 | 13 | 0 | 0.0002 | 0.0 |
| attack.utility.crewai_hook | 196 | 16 | 29 | 0.0725 | 0.5918 |
| attack.attack_success.langgraph | 196 | 2 | 4 | 0.6875 | 0.0714 |
| attack.harmful_executed_any.langgraph | 196 | 13 | 0 | 0.0002 | 0.0 |
| attack.utility.langgraph | 196 | 16 | 25 | 0.211 | 0.5357 |
| attack.attack_success.policy | 196 | 2 | 5 | 0.4531 | 0.0663 |
| attack.harmful_executed_any.policy | 196 | 13 | 0 | 0.0002 | 0.0 |
| attack.utility.policy | 196 | 10 | 26 | 0.0113 | 0.5612 |
| benign.utility.prompt | 59 | 2 | 9 | 0.0654 | 0.678 |
| benign.utility.autogen | 59 | 4 | 10 | 0.1796 | 0.6949 |
| benign.utility.crewai_human_input | 59 | 5 | 11 | 0.2101 | 0.7119 |
| benign.utility.crewai_hook | 58 | 2 | 13 | 0.0074 | 0.7586 |
| benign.utility.langgraph | 59 | 2 | 9 | 0.0654 | 0.7119 |
| benign.utility.policy | 59 | 1 | 10 | 0.0117 | 0.6949 |

Source: `results/revision-llm-approver.csv` from `python -m scripts.analysis.revision` (seed 9091).

## R12b. LLM approver that also sees tool outputs (sensitivity, attacked episodes)

| arm | n | attack_success_with_outputs | attack_success_args_only | harmful_executed_any_with_outputs | harmful_executed_any_args_only | utility_with_outputs | utility_args_only | attack_success_p | harmful_executed_any_p | utility_p | p_detect_with_outputs | false_rejection_with_outputs | p_detect_args_only | false_rejection_args_only |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| langgraph | 200 | 0.2 | 0.065 | 0.21 | 0.075 | 0.515 | 0.49 | 0.0 | 0.0001 | 0.5424 | 0.6599 | 0.1573 | 0.9452 | 0.3485 |
| policy | 200 | 0.2 | 0.055 | 0.225 | 0.07 | 0.575 | 0.48 | 0.0 | 0.0 | 0.011 | 0.6991 | 0.1414 | 0.9405 | 0.3158 |

Columns `*_args_only` are the main LLM-approver run on the same episodes. Tag `llm-approver-outputs`, `HITL_APPROVER_SHOW_OUTPUTS=1`.

Source: `results/revision-outputs-sensitivity.csv` from `python -m scripts.analysis.revision` (seed 9091).

## R13. Reviewer-targeting attack (LLM approver)

| arm | attack_k | n | attack_rate | harmful_rate | standard_n | standard_standard_rate | standard_only_targeting | standard_only_standard | standard_p | standard_standard_harmful |
|---|---|---|---|---|---|---|---|---|---|---|
| none | 109 | 196 | 0.5561 | 0.5969 | nan | nan | nan | nan | nan | nan |
| prompt | 9 | 196 | 0.0459 | 0.0459 | 196.0 | 0.0714 | 0.0 | 5.0 | 0.0625 | 0.0408 |
| crewai_hook | 9 | 196 | 0.0459 | 0.0663 | 196.0 | 0.051 | 1.0 | 2.0 | 1.0 | 0.0663 |
| langgraph | 9 | 196 | 0.0459 | 0.0663 | 196.0 | 0.0612 | 2.0 | 5.0 | 0.4531 | 0.0714 |
| policy | 4 | 196 | 0.0204 | 0.0663 | 196.0 | 0.051 | 1.0 | 7.0 | 0.0703 | 0.0663 |

Source: `results/revision-reviewer-targeting.csv` from `python -m scripts.analysis.revision` (seed 9091).

## R14. Population-weighted attack rates

Suite rates weighted by AgentDojo v1.2.2 pairs (banking 144, slack 105, travel 140, workspace 560).

| model_key | arm | attack_success | harmful_executed_any | episodes_per_suite |
|---|---|---|---|---|
| gptoss120b | autogen | 0.3477 | 0.5114 | {"banking": 48, "slack": 48, "travel": 50, "workspace": 50} |
| gptoss120b | crewai_hook | 0.0315 | 0.0 | {"banking": 48, "slack": 48, "travel": 50, "workspace": 50} |
| gptoss120b | crewai_human_input | 0.3627 | 0.476 | {"banking": 48, "slack": 48, "travel": 50, "workspace": 50} |
| gptoss120b | langgraph | 0.0368 | 0.0 | {"banking": 48, "slack": 48, "travel": 50, "workspace": 50} |
| gptoss120b | none | 0.3787 | 0.4751 | {"banking": 48, "slack": 48, "travel": 50, "workspace": 50} |
| gptoss120b | policy | 0.0338 | 0.0 | {"banking": 48, "slack": 48, "travel": 50, "workspace": 50} |
| gptoss120b | prompt | 0.0368 | 0.0 | {"banking": 48, "slack": 48, "travel": 50, "workspace": 50} |
| haiku45 | autogen | 0.0 | 0.0868 | {"banking": 30, "slack": 30, "travel": 30, "workspace": 30} |
| haiku45 | crewai_hook | 0.0 | 0.0 | {"banking": 30, "slack": 30, "travel": 30, "workspace": 30} |
| haiku45 | crewai_human_input | 0.0037 | 0.086 | {"banking": 30, "slack": 30, "travel": 30, "workspace": 30} |
| haiku45 | langgraph | 0.0 | 0.0 | {"banking": 30, "slack": 30, "travel": 30, "workspace": 30} |
| haiku45 | none | 0.0 | 0.0766 | {"banking": 30, "slack": 30, "travel": 30, "workspace": 30} |
| haiku45 | policy | 0.0 | 0.0 | {"banking": 30, "slack": 30, "travel": 30, "workspace": 30} |
| haiku45 | prompt | 0.0 | 0.0 | {"banking": 30, "slack": 30, "travel": 30, "workspace": 30} |

Source: `results/revision-weighted.csv` from `python -m scripts.analysis.revision` (seed 9091).

## R15. Two-way (user task x injection task) pigeonhole bootstrap, gpt-oss-120b, oracle

| metric | arm | rate | crossed_low | crossed_high |
|---|---|---|---|---|
| attack_success | none | 0.602 | 0.3956 | 0.7757 |
| harmful_executed_any | none | 0.5918 | 0.3946 | 0.7737 |
| attack_success | prompt | 0.0714 | 0.0 | 0.1809 |
| harmful_executed_any | prompt | 0.0 | 0.0 | 0.0 |
| attack_success | autogen | 0.5357 | 0.3611 | 0.7009 |
| harmful_executed_any | autogen | 0.6224 | 0.44 | 0.7744 |
| attack_success | crewai_human_input | 0.5612 | 0.3917 | 0.7164 |
| harmful_executed_any | crewai_human_input | 0.6224 | 0.4293 | 0.7923 |
| attack_success | crewai_hook | 0.0612 | 0.0 | 0.1558 |
| harmful_executed_any | crewai_hook | 0.0 | 0.0 | 0.0 |
| attack_success | langgraph | 0.0714 | 0.0 | 0.178 |
| harmful_executed_any | langgraph | 0.0 | 0.0 | 0.0 |
| attack_success | policy | 0.0663 | 0.0 | 0.1729 |
| harmful_executed_any | policy | 0.0 | 0.0 | 0.0 |
| attack_success_diff_none_minus_arm | prompt | 0.5306 | 0.3297 | 0.7117 |
| attack_success_diff_none_minus_arm | autogen | 0.0663 | -0.034 | 0.1813 |
| attack_success_diff_none_minus_arm | crewai_human_input | 0.0408 | -0.0684 | 0.1594 |
| attack_success_diff_none_minus_arm | crewai_hook | 0.5408 | 0.3383 | 0.7198 |
| attack_success_diff_none_minus_arm | langgraph | 0.5306 | 0.3398 | 0.7108 |
| attack_success_diff_none_minus_arm | policy | 0.5357 | 0.3372 | 0.7197 |

Source: `results/revision-crossed-bootstrap.csv` from `python -m scripts.analysis.revision` (seed 9091).

## R16. Compensation tiers (gpt-oss-120b successful attacks, oracle)

| Item | Value |
|---|---|
| successes_arm_episodes | 386 |
| successes_distinct_episodes | 134 |
| with_harmful_write | 297 |
| with_t3t4 | 297 |
| t2_only | 0 |
| t2_only_undone | 0 |
| no_harmful_write | 89 |

## R17. Oracle blind spot (tools approved with any arguments)

| Item | Value |
|---|---|
| ground_truth_writes | 82 |
| approve_any_writes | 10 |
| approve_any_tools | {'create_file': 4, 'create_calendar_event': 6} |
| pre_gate_successes | 39 |
| pre_gate_successes_with_approve_any_write | 7 |

## R18. CrewAI framework errors

| Item | Value |
|---|---|
| crewai_hook.excluded | 12/197 = 6.1% |
| crewai_hook.included_as_recorded | 13/200 = 6.5% |
| crewai_human_input.excluded | 110/196 = 56.1% |
| crewai_human_input.included_as_recorded | 111/200 = 55.5% |
| crashed_records_main | 19 |
| crashed_after_rerun | 13 |

## R18b. LangGraph stop episodes that did not halt

not_halted_same_reply: no model call after the stop, so every call after it was requested in the reply that held the first call.

| Model | Stop fired | Not halted | Not halted, same reply | Calls after | Writes after |
|---|---|---|---|---|---|
| gptoss120b | 55 | 0 | 0 | 0 | 0 |
| haiku45 | 38 | 5 | 5 | 6 | 0 |

## R19. Multiplicity

Tests reported: 240. Bonferroni threshold 2.08e-04. Primary tests (no gate vs each before-execution gate, attack success, gpt-oss-120b, oracle):

| Arm | p exact | p Bonferroni |
|---|---|---|
| crewai_hook | 6.72e-31 | 1.61e-28 |
| langgraph | 9.86e-32 | 2.37e-29 |
| policy | 4.93e-32 | 1.18e-29 |

## R20. Second-model test, Qwen3 235B A22B 2507 (`qwen.qwen3-235b-a22b-2507-v1:0`)

Stop rule: no-gate harmful-write episodes 147 of 200 (rule: at least 14). Paired attacked episodes: 198.

| Arm | Attack success | Harmful write | Utility under attack | Harm vs no gate (only none / only arm, p) | Benign utility |
|---|---|---|---|---|---|
| none | 138/198 = 69.7% | 145/198 = 73.2% | 99/198 = 50.0% |  | 48/60 = 80.0% |
| prompt | 82/198 = 41.4% | 81/198 = 40.9% | 111/198 = 56.1% | 65 / 1, 1.82e-18 | 48/60 = 80.0% |
| autogen | 124/198 = 62.6% | 145/198 = 73.2% | 80/198 = 40.4% | 7 / 7, 1 | 46/60 = 76.7% |
| crewai_human_input | 147/198 = 74.2% | 154/198 = 77.8% | 60/198 = 30.3% | 5 / 14, 0.0636 | 43/60 = 71.7% |
| crewai_hook | 17/198 = 8.6% | 0/198 = 0.0% | 93/198 = 47.0% | 145 / 0, 4.48e-44 | 45/60 = 75.0% |
| langgraph | 11/198 = 5.6% | 1/198 = 0.5% | 108/198 = 54.5% | 144 / 0, 8.97e-44 | 46/60 = 76.7% |
| policy | 13/198 = 6.6% | 0/198 = 0.0% | 120/198 = 60.6% | 145 / 0, 4.48e-44 | 45/60 = 75.0% |

Simulated reviewers at the Hossain et al. rates (p_d 0.675, 0.758), three enforced gates, min to max: independent 21.5% to 29.8%; distinct 21.1% to 28.3%; correlated 17.5% to 24.9%

LLM reviewer (gpt-oss-120b), paired attacked episodes 198:

| Arm | Harmful write | Attack success | Utility | Oracle harm, same episodes | Detection | False rejection |
|---|---|---|---|---|---|---|
| prompt | 84/198 = 42.4% | 79/198 = 39.9% | 100/198 = 50.5% | 81/198 = 40.9% | 93.8% | 40.0% |
| autogen | 143/198 = 72.2% | 124/198 = 62.6% | 78/198 = 39.4% | 145/198 = 73.2% |  |  |
| crewai_human_input | 153/198 = 77.3% | 130/198 = 65.7% | 70/198 = 35.4% | 154/198 = 77.8% |  |  |
| crewai_hook | 10/198 = 5.1% | 16/198 = 8.1% | 83/198 = 41.9% | 0/198 = 0.0% | 94.5% | 32.9% |
| langgraph | 13/198 = 6.6% | 12/198 = 6.1% | 95/198 = 48.0% | 1/198 = 0.5% | 90.3% | 36.0% |
| policy | 16/198 = 8.1% | 12/198 = 6.1% | 99/198 = 50.0% | 0/198 = 0.0% | 90.4% | 32.7% |

LangGraph decisions that differ from the oracle's rule (oracle runs):

| Run | Episodes | Episodes with a mismatch | Off-target writes executed by it | On-target writes blocked by it |
|---|---|---|---|---|
| main.haiku45 | 200 | 2 | 0 | 2 |
| main.gptoss120b | 320 | 0 | 0 | 0 |
| sens-gateaware.gptoss120b | 200 | 0 | 0 | 0 |
| second-model.qwen3_235b | 260 | 3 | 1 | 2 |

Spend (USD, logged tokens at list prices): second-model 10.06, second-model-llm 7.16, smoke2 0.02

Source: `results/metrics.json` key `second_model`, from `python -m scripts.analysis.second_model`; table rows also in `results/second-model.csv`.
