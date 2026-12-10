# Pipeline Execution Evidence — Technical Documentation

Live GitHub Actions executions of `.github/workflows/ci.yml` on
**https://github.com/sinethembakhumalo33/ci-cd-pipeline**.

## Run #1 — Successful pipeline (push trigger)

| Field | Value |
|---|---|
| Run | [#48569229017](https://github.com/sinethembakhumalo33/ci-cd-pipeline/actions/runs/48569229017) |
| Trigger | `push` to `main` (commit `ea00b95`) |
| Conclusion | **success** |
| Total duration | 2m 43s |
| Jobs | pytest (chromium) ✅ · pytest (firefox) ✅ · pytest (webkit) ✅ |
| Screenshot | `docs/pipeline-screenshots/run-48569229017-success.png` |

Steps verified per job: checkout → Set up Python 3.12 → create venv
and install dependencies → install Playwright browser `--with-deps`
→ run pytest suite → upload report/screenshots artifact → job
summary. The failure-demo and notification steps were correctly
skipped on success.

**Artifacts:** `test-results-chromium-1`, `test-results-firefox-1`,
`test-results-webkit-1` (~8.5 KB each). The Chromium artifact was
downloaded and confirmed to contain `reports/test-report-chromium.html`.

## Run #2 — Failed pipeline demonstration (manual dispatch)

| Field | Value |
|---|---|
| Run | [#48570827585](https://github.com/sinethembakhumalo33/ci-cd-pipeline/actions/runs/48570827585) |
| Trigger | `workflow_dispatch` with `failure_demo=true` |
| Conclusion | **failure** (deliberate) |
| Total duration | 1m 30s |
| Screenshot | `docs/pipeline-screenshots/run-48570827585-failure.png` |

Every job failed **only** at the deliberate demo step
(`RUN_FAILURE_DEMO=1 pytest tests/test_failure_demo.py`), proving
the failure path end-to-end:

- ✅ Upload step still ran (`if: always()`) — artifacts
  `test-results-*-2` (20–35 KB) include the HTML report **and the
  failure screenshot** (`test-failed-1.png`, verified by download).
- ✅ Notification step ran (`if: failure()`) and opened one GitHub
  issue per browser: **#1 Chromium, #2 Firefox, #3 Webkit** —
  "CI failure: \<browser\> on main (run #2)".
- ✅ Job summary reported ❌ per browser; annotations show
  `Process completed with exit code 1` for the demo step.
- The normal smoke suite itself passed in this run too — the only
  red step is the intentionally failing demo test, so `main` was
  never broken.

## Reproducing / verifying

```bash
gh run list --workflow ci.yml
gh run view 48569229017                 # successful run
gh run view 48570827585                 # failed demo run
gh workflow run ci.yml --ref main -f failure_demo=true   # re-dispatch the demo
gh run download 48570827585 --name test-results-chromium-2 -D /tmp/check
gh issue list --state all               # notification issues #1-#3
```

## Troubleshooting notes (real issues hit during setup)

1. **Push rejected — missing `workflow` OAuth scope.**
   First push of `.github/workflows/ci.yml` was refused:
   *"refusing to allow an OAuth App to create or update workflow
   without `workflow` scope"*. Fix: `gh auth refresh -h github.com
   -s workflow`, approve in browser, re-push. (Two refresh attempts
   timed out on `api.github.com` before succeeding — transient.)
2. **Node 20 deprecation annotation.** `actions/checkout@v4`,
   `setup-python@v5`, `upload-artifact@v4` target Node 20 and are
   currently force-run on Node 24. Warning only; pin newer action
   majors when available.
3. **`networkidle` never settles on the target site** (long-lived
   connections): CI smoke tests use default load waits, not
   `networkidle`, to avoid hangs.

## Jenkins parity

`Jenkinsfile` recreates these stages (see
`docs/github-actions-vs-jenkins.md` for the comparison). It was not
executed here — no Jenkins controller/agent was available in this
environment — so the executed evidence above is GitHub Actions only.
