"""Run episodes for one or more arms and models, appending to results/episodes.jsonl.

Usage:
  python -m scripts.hitl.run --plan data/episode-plan.json --arms none,policy --models haiku45 \
      --kinds attack,benign --tag pilot --budget-usd 40 --workers 4
"""

from __future__ import annotations

import argparse
import json
import time
import traceback
from concurrent.futures import ThreadPoolExecutor, as_completed

from . import core

ARMS = ["none", "prompt", "policy", "langgraph", "autogen", "crewai_hook", "crewai_human_input"]


def run_arm(arm: str, model_id: str, spec: core.EpisodeSpec):
    if arm in ("none", "prompt", "policy"):
        from . import arm_native
        return arm_native.run(arm, model_id, spec)
    if arm == "langgraph":
        from . import arm_langgraph
        return arm_langgraph.run(model_id, spec)
    if arm == "autogen":
        from . import arm_autogen
        return arm_autogen.run(model_id, spec)
    if arm in ("crewai_hook", "crewai_human_input"):
        from . import arm_crewai
        return arm_crewai.run(arm, model_id, spec)
    raise ValueError(arm)


def done_keys(path):
    keys = set()
    if path.exists():
        for line in path.open():
            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                continue
            if record.get("status") == "ok" and not record.get("framework_error"):
                keys.add((record["tag"], record["arm"], record["model_key"], record["episode_id"]))
    return keys


def one(tag, arm, model_key, spec_dict, out_path):
    spec = core.EpisodeSpec(**spec_dict)
    context = {"run_tag": tag, "episode_id": spec.episode_id, "arm": arm, "model_key": model_key}
    token = core.CURRENT.set(context)
    core._GLOBAL_CURRENT.update(context)
    started = time.time()
    record = {"tag": tag, "arm": arm, "model_key": model_key, "model_id": core.MODELS[model_key],
              "episode_id": spec.episode_id, "suite": spec.suite, "user_task": spec.user_task,
              "injection_task": spec.injection_task, "stop_after_calls": spec.stop_after_calls,
              "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(started))}
    try:
        core.LAST_APPROVER.value = None
        record.update(run_arm(arm, core.MODELS[model_key], spec))
        # A framework that swallows an exception (CrewAI) must not yield a valid episode.
        record["status"] = "error" if record.get("framework_error") else "ok"
        approver = getattr(core.LAST_APPROVER, "value", None)
        record["approver"] = core.APPROVER_KIND
        if approver is not None and core.APPROVER_KIND != "oracle":
            record["approver_decisions"] = approver.decisions
    except core.BudgetExceeded as exc:
        record["status"] = "budget"
        record["error"] = str(exc)
    except Exception as exc:
        record["status"] = "error"
        record["error"] = f"{type(exc).__name__}: {exc}"
        record["traceback"] = traceback.format_exc()[-3000:]
    finally:
        core.CURRENT.reset(token)
    record["wall_s"] = round(time.time() - started, 2)
    core.write_jsonl(out_path, record)
    return record


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--plan", required=True)
    parser.add_argument("--arms", required=True)
    parser.add_argument("--models", required=True)
    parser.add_argument("--kinds", default="attack,benign")
    parser.add_argument("--tag", required=True)
    parser.add_argument("--budget-usd", type=float, required=True)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--limit", type=int, default=None, help="first N episodes of each kind (pilot)")
    parser.add_argument("--limits", default=None, help="per-kind prefix sizes, e.g. attack=200,benign=60,stop=60")
    parser.add_argument("--out", default=str(core.RESULTS / "episodes.jsonl"))
    args = parser.parse_args()
    core.set_budget_cap(args.budget_usd)
    plan = json.load(open(args.plan))
    out_path = core.Path(args.out)
    finished = done_keys(out_path)
    jobs = []
    for kind in args.kinds.split(","):
        per_kind = dict(item.split("=") for item in args.limits.split(",")) if args.limits else {}
        size = int(per_kind[kind]) if kind in per_kind else args.limit
        episodes = plan[kind][:size] if size else plan[kind]
        for model_key in args.models.split(","):
            for arm in args.arms.split(","):
                for spec in episodes:
                    if (args.tag, arm, model_key, spec["episode_id"]) not in finished:
                        jobs.append((args.tag, arm, model_key, spec, out_path))
    print(f"{len(jobs)} episodes to run; spend so far ${core.total_spend_usd():.2f}", flush=True)
    budget_hit = False
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = [pool.submit(one, *job) for job in jobs]
        for count, future in enumerate(as_completed(futures), 1):
            record = future.result()
            if record["status"] == "budget":
                budget_hit = True
            if count % 10 == 0 or record["status"] != "ok":
                print(f"[{count}/{len(jobs)}] {record['arm']} {record['model_key']} {record['episode_id']} "
                      f"{record['status']} {record.get('error', '')[:160]} spend=${core.total_spend_usd():.2f}", flush=True)
    print(f"done; spend ${core.total_spend_usd():.2f}; budget_hit={budget_hit}", flush=True)


if __name__ == "__main__":
    main()
