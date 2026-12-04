"""Fixed task sets of HANDOVER.md 5.2, built from the kit's public eval/dev_set.yaml.

Build time only; never installed in the entry. Reads the fields id, domain and grading only.
`python -m scripts.task_sets` writes docs/eval/task_sets.yaml. The rule: docs/eval/README.md.
"""

from __future__ import annotations

import hashlib
import subprocess
from collections import defaultdict
from collections.abc import Iterable
from pathlib import Path
from typing import Any

import yaml

from scripts.ledger import ROOT, kit_dir

OUT = ROOT / "docs" / "eval" / "task_sets.yaml"
SEED = "ple-harness task sets v1"
PUBLIC = ("id", "domain", "grading")
HOLDOUT = {
    "Electrical engineering": 3,
    "Civil engineering": 3,
    "Mechanical engineering": 2,
    "Structural engineering": 2,
}
OPUS = {
    "Electrical engineering": 3,
    "Mechanical engineering": 2,
    "Civil engineering": 2,
    "Structural engineering": 1,
}
CLASS = {"checks": "check", "checks-judge": "check", "rubric": "rubric"}
RANK = {"checks": 0, "checks-judge": 1, "rubric": 2}  # Opus subset: check-graded first
HEADER = """\
# Fixed task sets (HANDOVER.md 5.2), written by `python -m scripts.task_sets` from the kit's public
# eval/dev_set.yaml (fields id, domain and grading only). Do not edit by hand.
# Rule: docs/eval/README.md.
"""


def order_key(task_id: str) -> str:
    return hashlib.sha256(f"{SEED}:{task_id}".encode()).hexdigest()


def family_key(task_id: str, ids: Iterable[str]) -> str:
    """The shortest id that task_id extends with `-<suffix>`, else task_id itself."""
    return min((i for i in ids if task_id.startswith(i + "-")), key=len, default=task_id)


def split(quota: int, counts: dict[str, int]) -> dict[str, int]:
    """Largest remainder; ties to the class with more tasks, then check before rubric."""
    total = sum(counts.values())
    shares = {c: quota * n // total for c, n in counts.items()}
    by_remainder = sorted(counts, key=lambda c: (-(quota * counts[c] % total), -counts[c], c))
    for c in by_remainder[: quota - sum(shares.values())]:
        shares[c] += 1
    return shares


def build(dev_set: dict[str, Any]) -> dict[str, list[str]]:
    tasks = {str(t["id"]): t for t in dev_set["tasks"]}
    if len(tasks) != len(dev_set["tasks"]):
        raise ValueError("duplicate task ids in the dev set")
    for t in tasks.values():
        if t["domain"] not in HOLDOUT or t["grading"] not in CLASS:
            raise ValueError(
                f"{t['id']}: unknown domain {t['domain']!r} or grading {t['grading']!r}"
            )
    cls = {i: CLASS[t["grading"]] for i, t in tasks.items()}
    family = {i: family_key(i, tasks) for i in tasks}
    members: dict[str, list[str]] = defaultdict(list)
    for i, f in family.items():
        members[f].append(i)
    for f, ids in members.items():
        if len({(tasks[i]["domain"], cls[i]) for i in ids}) > 1:
            raise ValueError(f"family {f} mixes domains or grading classes")

    holdout: list[str] = []
    for domain, quota in HOLDOUT.items():
        in_domain = [i for i in tasks if tasks[i]["domain"] == domain]
        counts = {c: sum(cls[i] == c for i in in_domain) for c in ("check", "rubric")}
        for c, left in split(quota, counts).items():
            heads = sorted({family[i] for i in in_domain if cls[i] == c}, key=order_key)
            for f in heads:
                if len(members[f]) <= left:
                    holdout += members[f]
                    left -= len(members[f])
            if left:
                raise ValueError(f"cannot fill the {domain} {c} holdout quota")

    tuning = [i for i in tasks if i not in holdout]
    opus: list[str] = []
    for domain, quota in OPUS.items():
        ranked = sorted(
            (i for i in tuning if tasks[i]["domain"] == domain),
            key=lambda i: (RANK[tasks[i]["grading"]], order_key(i)),
        )
        taken: list[str] = []
        for i in ranked:
            if len(taken) < quota and family[i] not in {family[t] for t in taken}:
                taken.append(i)
        if len(taken) < quota:
            raise ValueError(f"cannot fill the {domain} Opus subset quota")
        opus += taken

    def ordered(ids: list[str]) -> list[str]:
        return sorted(ids, key=lambda i: (tasks[i]["domain"], i))

    return {"holdout": ordered(holdout), "tuning": ordered(tuning), "opus-subset": ordered(opus)}


def render(dev_set: dict[str, Any], kit_sha: str) -> str:
    tasks = {t["id"]: t for t in dev_set["tasks"]}
    lines = [
        f"kit_sha: {kit_sha}",
        f"tasks_revision: {dev_set['tasks_revision']}",
        f"seed: {SEED}",
    ]
    for name, ids in build(dev_set).items():
        lines.append(f"{name}:")
        lines += [f"- {i}  # {tasks[i]['domain']}, {tasks[i]['grading']}" for i in ids]
    return HEADER + "\n".join(lines) + "\n"


def source(kit: Path | None = None) -> tuple[dict[str, Any], str]:
    """The dev set's public fields and the kit commit they come from."""
    kit = kit or kit_dir()
    raw: dict[str, Any] = yaml.safe_load((kit / "eval" / "dev_set.yaml").read_text())
    dev_set = {
        "tasks_revision": raw["tasks_revision"],
        "tasks": [{k: t[k] for k in PUBLIC} for t in raw["tasks"]],
    }
    sha = subprocess.run(
        ["git", "-C", str(kit), "rev-parse", "HEAD"], check=True, capture_output=True, text=True
    ).stdout.strip()
    return dev_set, sha


if __name__ == "__main__":
    OUT.write_text(render(*source()))
    print(f"wrote {OUT.relative_to(ROOT)}")
