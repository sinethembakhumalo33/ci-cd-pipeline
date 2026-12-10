# GitHub Actions vs Jenkins — Comparison

The same pipeline implemented both ways in this repository:
`.github/workflows/ci.yml` (GitHub Actions, **executed**) and
`Jenkinsfile` (Jenkins, **recreated** — requires a Jenkins
controller/agent to execute; none was available in this environment,
so the Jenkins version is validated by inspection against the
Actions pipeline it mirrors, stage for stage).

## Stage-by-stage equivalence

| Stage | GitHub Actions | Jenkins |
|---|---|---|
| Trigger on push/PR | `on.push` / `on.pull_request` (YAML at repo root) | Webhook from GitHub → pipeline **or** multibranch pipeline scanning `Jenkinsfile` |
| Browser matrix | `strategy.matrix.browser: [chromium, firefox, webkit]` — 3 parallel jobs | `parallel` stages or an agent label per browser; typically sequential unless agents are provisioned |
| Python venv + deps | `python -m venv .venv` + pip (setup-python caches pip) | Same shell steps on the agent (`sh` in a stage) |
| Playwright install | `playwright install --with-deps <browser>` on hosted Ubuntu | Same command; `--with-deps` needs apt/sudo rights on the agent |
| Run tests | `.venv/bin/pytest --browser … --screenshot only-on-failure --html=…` | Identical shell step (plus `--junitxml` for Jenkins' JUnit publisher) |
| Test reports | pytest-html file → artifact + Step Summary | HTML Publisher plugin (`publishHTML`) + JUnit plugin (`junit`) |
| Artifacts | `actions/upload-artifact` (`if: always()`) | `archiveArtifacts` in `post.always` |
| Failure notification | `if: failure()` step opens a GitHub issue with run link | `post.failure`: `mail` step (needs SMTP configured) or chat plugins (Slack/Teams) |
| Secrets | Repository secrets / `GITHUB_TOKEN` (per-job, auto-scoped) | Credentials store (username/password, secret text, SSH keys) |
| Failed-run demo | `workflow_dispatch` boolean input | `booleanParam FAILURE_DEMO` build parameter |

## Comparison

| Dimension | GitHub Actions | Jenkins |
|---|---|---|
| Hosting | Fully hosted by GitHub; zero servers to maintain | Self-hosted controller + agents; you own patching, scaling, backups |
| Setup effort | Add one YAML file to the repo — this project took one file | Install/configure controller, agents, plugins (HTML Publisher, JUnit), credentials |
| Repo integration | Native: PR checks, status badges, issue auto-creation, artifact UI | Via plugins/webhooks; integration is powerful but assembled |
| Parallelism | Matrix jobs run in parallel by default (3 browsers at once) | Parallel stages exist, but throughput depends on how many agents you run |
| Cost | Free minutes for public repos; paid tiers/private-repo minutes | Free software; you pay for the machines that run it |
| Customisation | Limited to GitHub-hosted images (or self-hosted runners) | Extremely flexible: any agent topology, internal-only networks, custom hardware/browsers |
| Plugin/marketplace ecosystem | Actions marketplace (checkout, setup-*, upload-artifact…) | 1800+ plugins — huge range, variable quality/maintenance |
| Reproducibility | Workflow-as-code in the repo (YAML) | `Jenkinsfile` in the repo (Groovy DSL) — same as-code benefit |
| Security model | Short-lived `GITHUB_TOKEN`, permissions per job | Credential store + agent trust boundaries are your responsibility |
| Best fit | GitHub-hosted projects, small teams, quick wins | Organisations needing internal/self-hosted build farms, compliance/air-gapped networks, heavy custom pipelines |

## Recommendation for this project

**GitHub Actions** — the code already lives on GitHub, public-repo
minutes are free, the browser matrix runs in parallel with no
infrastructure, and notifications/artifacts/reporting are native.
Choose **Jenkins** if EDHost needs builds inside its own network,
dedicated device/browser agents, or to standardise many existing
non-GitHub repositories under one controller.

## Failure-demo parity

Both pipelines carry the deliberately failing test behind a manual
switch (Actions: `failure_demo` dispatch input; Jenkins:
`FAILURE_DEMO` parameter), so the red-build path — artifacts,
screenshots, summary/notification — can be demonstrated in either
tool without ever breaking `main`.
