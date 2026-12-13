"""Remove local file paths from released episode logs (run once after the experiments).

Error records keep the error message and the last traceback line with paths replaced by
<path>; nothing else in a record changes. Run: python -m scripts.hitl.sanitize_logs
"""

import json
import re

from . import core

PATH = re.compile(r"(/local)?/home/[^\s'\",)]+")
# AWS caller identity in AccessDenied messages (2026-12-12 second-model smoke test): role session ARN and account ID.
CALLER = re.compile(r"arn:aws:sts::\d{12}:assumed-role/[^\s'\",]+")
ACCOUNT = re.compile(r"(?<!\d)\d{12}(?!\d)")


def scrub(text: str) -> str:
    return ACCOUNT.sub("<account>", CALLER.sub("<caller>", PATH.sub("<path>", text)))


def main():
    for name in ("episodes.jsonl", "pilot.jsonl", "smoke.jsonl"):
        path = core.RESULTS / name
        if not path.exists():
            continue
        out, changed = [], 0
        for line in path.open():
            record = json.loads(line)
            before = json.dumps(record, default=str)
            if record.get("traceback"):
                last = [part for part in record["traceback"].strip().splitlines() if part.strip()][-1:]
                record["traceback"] = scrub(last[0]) if last else ""
            if record.get("error"):
                record["error"] = scrub(record["error"])
            if isinstance(record.get("framework_error"), str) and record["framework_error"]:
                record["framework_error"] = scrub(record["framework_error"])
            after = json.dumps(record, default=str)
            changed += before != after
            out.append(after)
        # Check only the fields this script rewrites: model-written tool arguments can hold made-up paths
        # (a Qwen3 call asked to read /home/ubuntu/phone_info.txt), which are data, not this machine's paths.
        scrubbed = "\n".join(str(json.loads(line).get(key, "")) for line in out
                              for key in ("error", "traceback", "framework_error"))
        if PATH.search(scrubbed) or CALLER.search(scrubbed):
            raise SystemExit(f"{name}: a local path or caller ARN is still present")
        path.write_text("\n".join(out) + "\n")
        print(name, "records changed:", changed)


if __name__ == "__main__":
    main()
