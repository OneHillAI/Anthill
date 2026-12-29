# Tasks

- [x] Copy ASDD's `agents/review-merge.md` to `.github/asdd/agents/review-merge.md`.
- [x] `merge-review.py`: deterministic floor, model may only make it stricter, waiting while checks run.
- [x] `post-merge-review.sh`: `asdd/merge-review` status, one comment of its own, model reason without links or markup.
- [x] The workflow: evidence job read-only, publish job with the only write scope, both through the policy point.
- [x] `.asdd.yml`: `merge_required_checks`, `auto_merge_class: []`.
- [x] Tests: `tests/test_asdd_merge_review.py` (floor cases, stricter-only model, fencing, publish, policy point, workflow guards).
- [x] Process page.
- [ ] Acceptance: the first PR after merge gets an `asdd/merge-review` status and one comment with the verdict.
