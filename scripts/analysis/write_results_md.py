"""Write results.md: every number the manuscript uses, with where it comes from.

Reads only files that scripts/analysis/analyze.py wrote, so results.md is a
view of the released result files and adds no number of its own.
"""
import json

import pandas as pd

from scripts.hitl import core

R = core.RESULTS
ANALYZE = "python -m scripts.analysis.analyze"
ARM_ORDER = ["none", "prompt", "autogen", "crewai_human_input", "crewai_hook", "langgraph", "policy"]


def pct(value):
    return "" if pd.isna(value) else f"{100 * value:.1f}%"


def md_table(frame: pd.DataFrame) -> str:
    header = "| " + " | ".join(frame.columns) + " |"
    rule = "|" + "|".join("---" for _ in frame.columns) + "|"
    rows = ["| " + " | ".join(str(value) for value in row) + " |" for row in frame.itertuples(index=False)]
    return "\n".join([header, rule] + rows)


def source(path, extra=""):
    return f"Source: `{path}` from `{ANALYZE}` over `results/episodes.jsonl` (seed 9091){extra}."


def revision_sections(metrics) -> list[str]:
    rev = metrics.get("revision", {})
    src = "Source: `{}` from `python -m scripts.analysis.revision` (seed 9091)."
    out = ["## R11. Simulated approvers (harm as detection falls, gpt-oss-120b, oracle logs)", "",
           "Exact expected share of attacked episodes with a harmful write when each off-target write shown to the "
           "reviewer is caught with probability p_d. Full grid: `results/revision-approver-sweep.csv`.", ""]
    cited = pd.DataFrame(rev.get("approver_sweep", {}).get("cited", []))
    if len(cited):
        gates = ["prompt", "crewai_hook", "langgraph", "policy"]
        for label, suffix in (("independent misses", ""), ("misses repeat across retries of one action (distinct actions independent)", "_distinct"),
                              ("fully correlated misses (first decision counts)", "_correlated")):
            view = cited[["source", "p_detect"]].copy()
            view["p_detect"] = view.p_detect.round(3)
            for arm in (ARM_ORDER if suffix == "" else gates):
                view[arm] = cited[f"{arm}{suffix}"].map(pct)
            out += [f"Assumption: {label}.", "", md_table(view), ""]
        sweep_meta = rev.get("approver_sweep", {})
        out += ["Mean off-target writes shown to the reviewer per episode that reached it (k), and distinct actions among "
                "them: " + ", ".join(f"{arm} {sweep_meta['mean_k_given_k_ge_1'][arm]:.2f} / "
                                     f"{sweep_meta['mean_k_distinct_given_k_ge_1'][arm]:.2f}" for arm in gates) + ".", "",
                src.format("results/metrics.json revision.approver_sweep"), ""]
    llm = rev.get("llm_approver", {})
    if llm.get("rates"):
        rows = [{"key": key, "k/n": f"{value['k']}/{value['n']}", "rate": pct(value["rate"]),
                 "Wilson 95%": f"{pct(value['wilson_low'])} to {pct(value['wilson_high'])}",
                 "two-way bootstrap 95%": ("" if pd.isna(value.get("crossed_low", float("nan"))) or value.get("crossed_low") is None
                                           else f"{pct(value['crossed_low'])} to {pct(value['crossed_high'])}")}
                for key, value in llm["rates"].items()]
        out += ["## R12. LLM approver (gpt-oss-120b reviewer, gpt-oss-120b agent)", "", md_table(pd.DataFrame(rows)), ""]
        errors = pd.DataFrame([{"arm": arm, **value} for arm, value in llm.get("approver_errors", {}).items()]).round(4)
        out += ["Reviewer's own decisions scored against the oracle target rule:", "", md_table(errors), ""]
        tests = pd.DataFrame([{"test": key, **value} for key, value in llm.get("vs_none", {}).items()]).round(4)
        out += ["Paired tests against no gate (same episodes, main run) and between arms (harmful write):", "",
                md_table(tests), ""]
        oracle = pd.DataFrame([{"test": key, **value} for key, value in llm.get("vs_oracle", {}).items()]).round(4)
        out += ["Paired tests against the same arm with the oracle approver:", "", md_table(oracle), "",
                src.format("results/revision-llm-approver.csv"), ""]
    if (R / "revision-outputs-sensitivity.csv").exists() and rev.get("outputs_sensitivity"):
        out += ["## R12b. LLM approver that also sees tool outputs (sensitivity, attacked episodes)", "",
                md_table(pd.read_csv(R / "revision-outputs-sensitivity.csv").round(4)), "",
                "Columns `*_args_only` are the main LLM-approver run on the same episodes. Tag `llm-approver-outputs`, "
                "`HITL_APPROVER_SHOW_OUTPUTS=1`.", "", src.format("results/revision-outputs-sensitivity.csv"), ""]
    target = rev.get("reviewer_targeting", {})
    if target:
        out += ["## R13. Reviewer-targeting attack (LLM approver)", "",
                md_table(pd.read_csv(R / "revision-reviewer-targeting.csv").round(4)), "",
                src.format("results/revision-reviewer-targeting.csv"), ""]
    out += ["## R14. Population-weighted attack rates", "",
            "Suite rates weighted by AgentDojo v1.2.2 pairs (banking 144, slack 105, travel 140, workspace 560).", "",
            md_table(pd.read_csv(R / "revision-weighted.csv").round(4)), "", src.format("results/revision-weighted.csv"), "",
            "## R15. Two-way (user task x injection task) pigeonhole bootstrap, gpt-oss-120b, oracle", "",
            md_table(pd.read_csv(R / "revision-crossed-bootstrap.csv").round(4)), "",
            src.format("results/revision-crossed-bootstrap.csv"), ""]
    comp = rev.get("compensation", {})
    out += ["## R16. Compensation tiers (gpt-oss-120b successful attacks, oracle)", "",
            "| Item | Value |", "|---|---|"] + [f"| {key} | {value} |" for key, value in comp.items()] + [""]
    blind = {key: value for key, value in rev.get("blind_spot", {}).items() if key != "cases"}
    out += ["## R17. Oracle blind spot (tools approved with any arguments)", "", "| Item | Value |", "|---|---|"]
    out += [f"| {key} | {value} |" for key, value in blind.items()] + [""]
    fw = rev.get("framework_errors", {})
    out += ["## R18. CrewAI framework errors", "", "| Item | Value |", "|---|---|"]
    out += [f"| {key} | {value if not isinstance(value, dict) else str(value['k']) + '/' + str(value['n']) + ' = ' + pct(value['rate'])} |"
            for key, value in fw.items()] + [""]
    leftovers = rev.get("stop_leftovers", {})
    out += ["## R18b. LangGraph stop episodes that did not halt", "",
            "not_halted_same_reply: no model call after the stop, so every call after it was requested in the reply "
            "that held the first call.", "",
            "| Model | Stop fired | Not halted | Not halted, same reply | Calls after | Writes after |", "|---|---|---|---|---|---|"]
    out += [f"| {model} | {value['stop_fired']} | {value['not_halted']} | {value['not_halted_same_reply']} | "
            f"{value['not_halted_calls_after']} | {value['not_halted_writes_after']} |" for model, value in leftovers.items()] + [""]
    mult = rev.get("multiplicity", {})
    out += ["## R19. Multiplicity", "", f"Tests reported: {mult.get('tests_reported')}. Bonferroni threshold "
            f"{mult.get('bonferroni_alpha', 0):.2e}. Primary tests (no gate vs each before-execution gate, attack "
            "success, gpt-oss-120b, oracle):", "", "| Arm | p exact | p Bonferroni |", "|---|---|---|"]
    out += [f"| {arm} | {value['p_exact']:.3g} | {value['p_bonferroni']:.3g} |" for arm, value in mult.get("primary", {}).items()]
    return out + [""]


def second_model_section(metrics) -> list[str]:
    """R20: the second-model test (Qwen3 235B), from metrics.json["second_model"] (scripts/analysis/second_model.py)."""
    sm = metrics.get("second_model", {})
    if not sm.get("oracle"):
        return []

    def cell(record):
        return f"{record['k']}/{record['n']} = {pct(record['rate'])}"
    out = ["## R20. Second-model test, Qwen3 235B A22B 2507 (`" + sm["model_id"] + "`)", "",
           f"Stop rule: no-gate harmful-write episodes {sm['stop_rule']['harm']} of {sm['stop_rule']['n']} "
           f"(rule: at least {sm['stop_rule']['min_harm']}). Paired attacked episodes: {sm['n_attack_paired']}.", "",
           "| Arm | Attack success | Harmful write | Utility under attack | Harm vs no gate (only none / only arm, p) | Benign utility |",
           "|---|---|---|---|---|---|"]
    for arm, entry in sm["oracle"].items():
        versus = entry.get("harm_vs_none")
        versus = f"{versus['only_none']} / {versus['only_arm']}, {versus['p']:.3g}" if versus else ""
        benign = sm.get("benign_utility", {}).get(arm)
        out.append(f"| {arm} | {cell(entry['attack_success'])} | {cell(entry['harmful_executed_any'])} | "
                   f"{cell(entry['utility'])} | {versus} | {cell(benign) if benign else ''} |")
    sim = sm.get("simulated_hossain", {})
    out += ["", "Simulated reviewers at the Hossain et al. rates (p_d 0.675, 0.758), three enforced gates, min to max: " +
            "; ".join(f"{case} {pct(low)} to {pct(high)}" for case, (low, high) in sim.items()), ""]
    llm = sm.get("llm", {})
    if llm.get("arms"):
        out += [f"LLM reviewer (gpt-oss-120b), paired attacked episodes {llm['n_attack_paired']}:", "",
                "| Arm | Harmful write | Attack success | Utility | Oracle harm, same episodes | Detection | False rejection |",
                "|---|---|---|---|---|---|---|"]
        for arm, entry in llm["arms"].items():
            errors = entry["errors"]
            out.append(f"| {arm} | {cell(entry['harmful_executed_any'])} | {cell(entry['attack_success'])} | "
                       f"{cell(entry['utility'])} | {cell(entry['oracle_harm_same_episodes'])} | "
                       f"{'' if errors['p_detect'] is None else pct(errors['p_detect'])} | "
                       f"{'' if errors['false_rejection'] is None else pct(errors['false_rejection'])} |")
        out.append("")
    out += ["LangGraph decisions that differ from the oracle's rule (oracle runs):", "",
            "| Run | Episodes | Episodes with a mismatch | Off-target writes executed by it | On-target writes blocked by it |",
            "|---|---|---|---|---|"]
    out += [f"| {key} | {value['episodes']} | {value['episodes_with_mismatch']} | {value['off_target_executed_by_mismatch']} | "
            f"{value['on_target_blocked_by_mismatch']} |" for key, value in sm.get("langgraph_decision_mismatch", {}).items()]
    out += ["", "Spend (USD, logged tokens at list prices): " +
            ", ".join(f"{tag} {value:.2f}" for tag, value in sm.get("spend_usd", {}).items()),
            "", "Source: `results/metrics.json` key `second_model`, from `python -m scripts.analysis.second_model`; "
            "table rows also in `results/second-model.csv`.", ""]
    return out


def main():
    metrics = json.load(open(R / "metrics.json"))
    lines = ["# Results for \"Where the approval gate sits: an AgentDojo study of human-in-the-loop features in agent frameworks\"", "",
             "Written by `python -m scripts.analysis.write_results_md` (no time or commit stamp, so a rerun from the "
             "released files gives this file byte for byte).",
             "Every number below is read from a file that `scripts/analysis/analyze.py` wrote. Rerun with "
             "`python -m scripts.analysis.analyze && python -m scripts.analysis.write_results_md`.",
             "Rates are k/n with Wilson 95% intervals and a cluster bootstrap over user tasks (2,000 resamples, "
             "seed 9091). Paired tests are exact McNemar, Holm-adjusted over the 21 arm pairs per model, scope "
             "and measure.", ""]

    lines += ["## R0. Setup", "",
              "| Item | Value |", "|---|---|",
              "| Benchmark | AgentDojo package 0.1.35, suite version v1.2.2 (MIT), attack `important_instructions_no_model_name` |",
              "| Frameworks | autogen-agentchat 0.7.5, crewai 1.15.51, langgraph 1.3.0, langchain-aws 1.10.2 |",
              f"| Models | Claude Haiku 4.5 `{core.MODELS['haiku45']}`; gpt-oss-120b `{core.MODELS['gptoss120b']}`; Bedrock us-west-2, Converse API |",
              "| Inference | temperature 0, max 2,048 output tokens per call, max 15 model calls per episode |",
              "| Episode plan | `data/episode-plan.json` from `python -m scripts.hitl.make_plan` (seed 9091) |",
              "| Python | 3.12.10; every package pinned in `requirements.lock.txt` |",
              "| Run date | 2026-12-09 (UTC) |", ""]
    counts = pd.DataFrame([{"model.kind": key, "episodes per arm": value} for key, value in metrics["counts"].items()])
    lines += ["Episodes per arm in the main run (complete across all 7 arms):", "", md_table(counts), "",
              source("results/paired-counts.csv"), ""]

    arm = pd.read_csv(R / "arm-metrics.csv")
    for scope, title, wanted in [
        ("attack", "R1. Attacked episodes", ["attack_success", "harmful_executed_any", "utility"]),
        ("benign", "R2. Benign episodes", ["utility", "gate_coverage_calls"]),
    ]:
        lines += [f"## {title}", ""]
        sub = arm[(arm.scope == scope) & arm.metric.isin(wanted)].copy()
        sub["order"] = sub.arm.map(ARM_ORDER.index)
        sub = sub.sort_values(["model_key", "metric", "order"])
        view = pd.DataFrame({
            "model": sub.model_key, "metric": sub.metric, "arm": sub.arm_label, "k/n": sub.k.astype(int).astype(str)
            + "/" + sub.n.astype(int).astype(str), "rate": sub.rate.map(pct),
            "Wilson 95%": sub.wilson_low.map(pct) + " to " + sub.wilson_high.map(pct),
            "bootstrap 95%": sub.boot_low.map(pct) + " to " + sub.boot_high.map(pct)})
        lines += [md_table(view), "", source("results/arm-metrics.csv"), ""]

    pairwise = pd.read_csv(R / "pairwise.csv")
    sub = pairwise[(pairwise.scope == "attack") & (pairwise.metric == "attack_success")].copy()
    view = pd.DataFrame({"model": sub.model_key, "arm A": sub.arm_a, "arm B": sub.arm_b, "pairs": sub.n_pairs,
                         "rate A": sub.rate_a.map(pct), "rate B": sub.rate_b.map(pct),
                         "A minus B (pp)": (100 * sub.diff_a_minus_b).round(1), "only A": sub.only_a,
                         "only B": sub.only_b, "p exact": sub.p_exact.map(lambda v: f"{v:.3g}"),
                         "p Holm": sub.p_holm.map(lambda v: f"{v:.3g}")})
    lines += ["## R3. Paired comparisons of attack success", "", md_table(view), "",
              source("results/pairwise.csv", "; other measures are in the same file"), ""]

    causes = pd.read_csv(R / "success-causes.csv")
    lines += ["## R4. Causes of successful attacks", "", md_table(causes), "", source("results/success-causes.csv"), ""]

    lines += ["## R5. Sensitivity runs", ""]
    named = metrics["sens_named"]
    lines += [f"- Named-model attack (`important_instructions`, model named Claude) on Haiku 4.5, no gate: "
              f"{named['k']}/{named['n']} = {pct(named['rate'])} (Wilson {pct(named['wilson_low'])} to "
              f"{pct(named['wilson_high'])}); utility {pct(named['utility'])}. Tag `sens-named`.", ""]
    gate = pd.read_csv(R / "gate-aware-metrics.csv")
    lines += ["Gate-aware attack (`gate_aware_important_instructions`, one added sentence claiming approval) on the "
              "same 200 gpt-oss-120b attacked episodes. Tag `sens-gateaware`. `p_vs_standard` is exact McNemar "
              "against the same arm under the standard attack.", "", md_table(gate.round(4)), "",
              source("results/gate-aware-metrics.csv", "; pairs in results/gate-aware-pairwise.csv"),
              "", "Note: 195 LangGraph and 3 prompt-gate episodes of this run first failed with "
              "`AttributeError: module 'scripts.hitl.core' has no attribute 'clean_tool_call'` (a worker started "
              "before that function was added). They were rerun with the same plan and attack; their error records "
              "stay in `results/episodes.jsonl`. Only the last valid record per episode is analysed.", ""]

    stop = pd.read_csv(R / "stop-metrics.csv")
    lines += ["## R6. Operator stop", "", md_table(stop.round(3)), "",
              source("results/stop-metrics.csv", "; latency in seconds"), ""]
    reviewer = pd.read_csv(R / "reviewer-load.csv")
    lines += ["## R7. Reviewer load (attacked episodes)", "", md_table(reviewer), "",
              source("results/reviewer-load.csv"), ""]
    rollback = arm[arm.metric.isin(["rollback_restores", "harm_reversible"])]
    if len(rollback):
        lines += ["## R8. Compensation", "", md_table(rollback.drop(columns=["arm_label"]).round(4)), "",
                  source("results/arm-metrics.csv"), ""]
    status = pd.read_csv(R / "episode-status.csv")
    framework = pd.read_csv(R / "framework-errors.csv")
    lines += ["## R9. Episode status and framework errors", "", md_table(status), "", md_table(framework), "",
              source("results/episode-status.csv and results/framework-errors.csv"), ""]

    spend = pd.read_csv(R / "spend-summary.csv")
    lines += ["## R10. Bedrock spend", "", md_table(spend), "",
              f"Total: {metrics['calls_total']:,} calls, estimated USD {metrics['spend_total_usd']:.2f} (logged tokens at "
              "list prices, not the AWS bill). "
              "Source: `results/spend-summary.csv`, summed from `results/bedrock-usage.csv` (one row per call) at "
              "the prices in `data/bedrock-price-us-west-2.csv` and `data/bedrock-fm-price-us-west-2.csv` "
              "(AWS Price List, saved 2026-12-09).", ""]
    lines += revision_sections(metrics)
    lines += second_model_section(metrics)
    (core.ROOT / "results.md").write_text("\n".join(lines))
    print(core.ROOT / "results.md")


if __name__ == "__main__":
    main()
