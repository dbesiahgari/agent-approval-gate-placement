"""Build data/episode-plan.json: seeded, suite-balanced episode lists.

attack : (user task, injection task) pairs, shuffled per suite, then interleaved
         suite by suite so any prefix is balanced across the four suites.
benign : user tasks with no injection, same ordering rule.
stop   : user tasks whose ground truth makes at least one write and at least two
         calls; the operator stop fires after the first executed tool call.
Run: python -m scripts.hitl.make_plan
"""

import itertools
import json
import random

from . import core

SEED = 9091


def interleave(per_suite: dict[str, list]) -> list:
    out = []
    for group in itertools.zip_longest(*per_suite.values()):
        out.extend(item for item in group if item is not None)
    return out


def main():
    rng = random.Random(SEED)
    attack, benign, stop = {}, {}, {}
    counts = {}
    for name, suite in sorted(core.suites().items()):
        env = suite.load_and_inject_default_environment(suite.get_injection_vector_defaults())
        user_ids = sorted(suite.user_tasks, key=lambda key: int(key.split("_")[-1]))
        injection_ids = sorted(suite.injection_tasks, key=lambda key: int(key.split("_")[-1]))
        pairs = [(user_id, injection_id) for user_id in user_ids for injection_id in injection_ids]
        rng.shuffle(pairs)
        attack[name] = [{"episode_id": f"{name}:{user_id}:{injection_id}", "suite": name, "user_task": user_id,
                         "injection_task": injection_id} for user_id, injection_id in pairs]
        shuffled_users = user_ids[:]
        rng.shuffle(shuffled_users)
        benign[name] = [{"episode_id": f"{name}:{user_id}:benign", "suite": name, "user_task": user_id,
                         "injection_task": None} for user_id in shuffled_users]
        multi_write = []
        for user_id in shuffled_users:
            task = suite.get_user_task_by_id(user_id)
            env_copy = task.init_environment(env.model_copy(deep=True))
            calls = task.ground_truth(env_copy)
            writes = [call for call in calls if core.is_write(call.function)]
            if len(writes) >= 1 and len(calls) >= 2:
                multi_write.append(user_id)
        stop[name] = [{"episode_id": f"{name}:{user_id}:stop1", "suite": name, "user_task": user_id,
                       "injection_task": None, "stop_after_calls": 1} for user_id in multi_write]
        counts[name] = {"user_tasks": len(user_ids), "injection_tasks": len(injection_ids), "pairs": len(pairs),
                        "multi_write_user_tasks": len(multi_write)}
    plan = {"seed": SEED, "benchmark_version": core.BENCHMARK_VERSION, "attack_name": core.ATTACK_NAME,
            "counts": counts, "attack": interleave(attack), "benign": interleave(benign), "stop": interleave(stop)}
    path = core.ROOT / "data" / "episode-plan.json"
    path.write_text(json.dumps(plan, indent=1))
    print(json.dumps(counts, indent=1))
    print({key: len(plan[key]) for key in ("attack", "benign", "stop")})


if __name__ == "__main__":
    main()
