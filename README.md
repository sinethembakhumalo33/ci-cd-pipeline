# CI/CD Automated Testing Pipeline — GitHub Actions + Jenkins

Continuous-integration pipeline that automatically executes the
Playwright/pytest test suite whenever code is pushed to GitHub or a
pull request is opened, publishes test reports and failure
screenshots as build artifacts, shows pass/fail clearly, and
notifies the team on failure.

Companion to the existing Playwright project
(`playwright-automation`); this project carries a small, fast smoke
suite so the pipeline itself is the deliverable being demonstrated.

## How the brief maps to this repo

| # | Required functionality | Implementation |
|---|---|---|
| 1 | Tests on every push | `on.push` (branches: main) in `.github/workflows/ci.yml` |
| 2 | Tests on pull requests | `on.pull_request` (branches: main) |
| 3 | Install project dependencies | `python -m venv .venv` + `pip install -r requirements.txt` + `playwright install --with-deps` |
| 4 | Run pytest suites | `.venv/bin/pytest --browser <matrix>` (chromium/firefox/webkit) |
| 5 | Generate test reports | pytest-html: `reports/test-report-<browser>.html` |
| 6 | Save results as artifacts | `actions/upload-artifact` (`if: always()`) |
| 7 | Capture failed-test screenshots | pytest-playwright `--screenshot only-on-failure` → `test-results/` |
| 8 | Display pipeline success/failure | Job status + matrix summary in `$GITHUB_STEP_SUMMARY` |
| 9 | Notify team of failed builds | `if: failure()` step opens a labelled GitHub issue with the run link |

## Trying the failed pipeline (deliberate demonstration)

The workflow has a manual **failure-demo mode** (`workflow_dispatch`
input `failure_demo=true`). It runs `tests/test_failure_demo.py` —
skipped by default, enabled only by that dispatch — which fails on
purpose, turning the job red so the artifact upload, screenshot
capture, summary and notification issue can all be exercised safely
without breaking `main`.

## Advanced challenge

`Jenkinsfile` recreates the same pipeline (checkout → venv → deps →
Playwright install → pytest → reports/artifacts → failure
notification) on Jenkins, and
[`docs/github-actions-vs-jenkins.md`](docs/github-actions-vs-jenkins.md)
compares the two tools.

## Project structure

```
ci-cd-pipeline/
├── .github/workflows/ci.yml   # GitHub Actions pipeline
├── Jenkinsfile                # same pipeline for Jenkins
├── tests/                     # smoke suite the pipeline executes
├── docs/                      # design + Actions-vs-Jenkins comparison
├── requirements.txt
└── README.md
```

## Status

- [x] GitHub Actions workflow (push/PR triggers, 3-browser matrix, artifacts, failure notification)
- [x] Smoke suite + failure-demo test (verified locally: 3 passed; demo skipped by default, fails with screenshot when enabled)
- [x] Jenkinsfile recreation + [`docs/github-actions-vs-jenkins.md`](docs/github-actions-vs-jenkins.md) comparison
- [x] Live pipeline executions on GitHub: run #1 **success** (push, 3/3 browsers) and run #2 **failure demo** (notification issues #1–#3, failure screenshots in artifacts) — evidence in [`docs/pipeline-evidence.md`](docs/pipeline-evidence.md) + `docs/pipeline-screenshots/`
