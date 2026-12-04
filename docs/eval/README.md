# Evaluation task sets

`task_sets.yaml` holds the fixed task sets of HANDOVER.md section 5.2: a holdout of 10 tasks,
a tuning set of the other 19, and an Opus subset of 8 tuning tasks. `python -m scripts.task_sets`
writes it from the kit's public `eval/dev_set.yaml` and reads only each task's id, domain and
grading. Nobody picked tasks by hand. `tests/unit/test_task_sets.py` rebuilds the file from the
pinned kit and fails if the two differ.

## Selection rule

Every task gets an order key: the SHA-256 of `ple-harness task sets v1:<id>`. The key
stands in for a random draw that anyone can repeat.

Grading falls into two classes. `checks` and `checks-judge` are check-graded; `rubric` is
rubric-graded. A task whose id is another task's id plus `-<suffix>` belongs to that task's
family. A family always lands whole in either the holdout or the tuning set, so tuning never
trains on the twin of a holdout task.

The holdout takes 3 electrical, 3 civil, 2 mechanical and 2 structural tasks. Within each
domain, the places are split between the two grading classes in proportion to their counts,
using largest remainders. The holdout therefore mirrors the dev set by domain and by grading.
Within each domain and class, families are taken in the key order of their shortest id. A family
whose members do not all fit in the places left is skipped. Every task not in the holdout goes
to the tuning set.

The Opus subset takes 3 electrical, 2 mechanical, 2 civil and 1 structural task from the tuning
set. Within each domain, tasks graded `checks` come first, then `checks-judge`, then `rubric`,
each group in key order. At most one task per family is taken. Check-graded tasks come first
because deterministic grading is less noisy, so a small subset can confirm a gain.

## Result

| Set | Tasks | Electrical | Civil | Mechanical | Structural | checks | checks-judge | rubric |
|---|---|---|---|---|---|---|---|---|
| Holdout | 10 | 3 | 3 | 2 | 2 | 4 | 1 | 5 |
| Tuning | 19 | 6 | 6 | 5 | 2 | 8 | 2 | 9 |
| Opus subset | 8 | 3 | 2 | 2 | 1 | 7 | 1 | 0 |
| Dev set | 29 | 9 | 9 | 7 | 4 | 12 | 3 | 14 |

## Deferred

- Section 5.2 also says to skip tasks that score near 0 or above 0.9 whatever we change. That
  waits for baseline scores. It may only swap an Opus-subset member for a tuning task in the
  same domain; it never changes the holdout.
- Holdout tasks run once, at the 2026-12-28 code freeze. Rule R12 in `scripts/ledger.py`
  refuses any holdout row dated before the freeze.
