# CI Optimizer

[![CI](https://github.com/shiftline-tw/ci-optimizer/actions/workflows/test.yml/badge.svg)](https://github.com/shiftline-tw/ci-optimizer/actions/workflows/test.yml)
[![GitHub release](https://img.shields.io/github/v/release/shiftline-tw/ci-optimizer)](https://github.com/shiftline-tw/ci-optimizer/releases)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)

**Find optimization opportunities in your GitHub Actions workflows. No config, no sign-up, runs in under 100ms.**

**[Website](https://shiftline-tw.github.io/ci-optimizer/)** | **[Try the online playground](https://claude.ai/artifact/GeC9xrrQa2CKgoF31aCm1p)** — paste your YAML and get instant results, no install needed.

```
$ ci-optimizer .github/workflows/

============================================================
  CI Optimizer — ci.yml
============================================================

  Found 12 issues (2 critical, 3 high, 4 medium, 3 low)
  Estimated savings: ~7 min per run
============================================================

  [HIGH] missing-cache (~60s)
         Job 'build' installs dependencies (node) without caching.
         -> Add cache to setup-node:
           - uses: actions/setup-node@v4
             with:
               cache: "npm"

  [HIGH] docker-no-cache (~120s)
         Job 'deploy' runs `docker build` without layer caching.
         -> Use docker/build-push-action with GitHub Actions cache

  [MED ] no-concurrency (~120s)
         Workflow has no concurrency group — multiple runs waste minutes.
         -> Add concurrency group with cancel-in-progress

  [MED ] no-path-filter (~300s)
         Workflow triggers on all file changes.
         -> Add paths-ignore for docs and markdown
```

## Install

**Binary** (no dependencies, macOS/Linux):
```bash
curl -fsSL https://shiftline-tw.github.io/ci-optimizer/install.sh | sh
```

Or download from [GitHub Releases](https://github.com/shiftline-tw/ci-optimizer/releases/latest).

**Homebrew** (macOS):
```bash
brew install shiftline-tw/tap/ci-optimizer
```

**pip**:
```bash
pip install ci-optimizer
```

**npx** (no install, Node.js):
```bash
npx ci-optimizer
```

**GitHub Action** (zero install):
```yaml
- uses: shiftline-tw/ci-optimizer@v1
  with:
    fail-on-high: 'true'
```

**Run directly** (no install):
```bash
curl -sL https://raw.githubusercontent.com/shiftline-tw/ci-optimizer/main/analyzer.py | python3 - .github/workflows/
```

**pre-commit hook** (auto-check on every commit):
```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/shiftline-tw/ci-optimizer
    rev: v0.1.0
    hooks:
      - id: ci-optimizer
```

**Analyze any GitHub repo remotely:**
```bash
./analyze-repo.sh facebook/react
```

## Usage

```bash
# Analyze all workflows in .github/workflows/
ci-optimizer

# Analyze a specific file
ci-optimizer .github/workflows/ci.yml

# JSON output (for CI integration)
ci-optimizer --json

# Exit codes: 0 = clean, 1 = high severity, 2 = critical (security)
ci-optimizer && echo "Clean!" || echo "Issues found"
```

## GitHub Action

Add to your repository and get optimization reports on every PR:

```yaml
name: CI Optimizer
on: [pull_request]

permissions:
  contents: read
  pull-requests: write

jobs:
  optimize:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: shiftline-tw/ci-optimizer@v1
        with:
          fail-on-high: 'true'
          comment: 'true'
```

### Inputs

| Input | Default | Description |
|---|---|---|
| `path` | `.github/workflows` | Path to workflow files |
| `min-severity` | `low` | Minimum severity: `high`, `medium`, `low` |
| `fail-on-high` | `false` | Fail check if high-severity issues found |
| `comment` | `false` | Post results as a PR comment |

### Outputs

| Output | Description |
|---|---|
| `total-findings` | Number of findings |
| `high-findings` | Number of high-severity findings |
| `estimated-savings-seconds` | Estimated time savings per run |

## 24 Rules

### Security (supply-chain, injection & release)

| Rule | Severity | What it catches |
|---|---|---|
| `dangerous-checkout` | Critical | `pull_request_target` with PR head checkout — exposes secrets to forks |
| `expression-injection` | Critical | Untrusted input (`${{ github.event.*.title }}`) interpolated in `run:` blocks |
| `release-unpinned-publisher` | Critical | Release workflow passes secrets to actions pinned to mutable refs |
| `unpinned-action` | High | Actions without any version pin |
| `branch-pinned-action` | High | Actions pinned to `@main`/`@master` (mutable) |
| `secrets-to-mutable-action` | High | Secrets passed to third-party actions pinned to tags (not SHA) |
| `release-no-environment` | High | Release workflow without environment protection (anyone with push access can release) |
| `broad-permissions` | High/Medium | `write-all` or 4+ write scopes when fewer are needed |
| `tag-pinned-action` | Medium | Third-party actions pinned to tags instead of commit SHAs |
| `no-permissions` | Medium | Missing least-privilege permissions block (context-aware: suggests different permissions for test vs release vs deploy workflows) |

### Performance & Cost

| Rule | Severity | What it catches |
|---|---|---|
| `missing-cache` | High | Dependencies installed without caching |
| `docker-no-cache` | High | Docker builds without layer caching |
| `serial-jobs` | High | Jobs chained that could run in parallel |
| `no-concurrency` | Medium | No concurrency group (pushing 3 commits starts 3 CI runs). Skipped for release/deploy workflows |
| `no-cancel-in-progress` | Medium | Concurrency without cancel-in-progress |
| `matrix-no-fail-fast` | Medium | Large matrix with fail-fast disabled — all jobs run even after first failure |
| `no-path-filter` | Medium | Triggers on all file changes (docs changes run full CI). Skipped for release/deploy workflows |
| `expensive-macos-runner` | Medium | macOS runner (10x cost) for non-macOS-specific work |
| `deprecated-commands` | Medium | `::set-output`/`::save-state` (deprecated, will stop working) |
| `duplicate-install` | Medium | Multiple dependency installs in one job |
| `no-timeout` | Low | No timeout-minutes (runaway builds) |
| `unpinned-runner` | Low | Using `ubuntu-latest` instead of pinned version |
| `outdated-checkout` | Low | Old checkout action version |
| `continue-on-error` | Low | Step with continue-on-error: true silently ignores failures |
| `no-artifact-retention` | Low | Artifacts without retention-days (default 90 days) |

## Real-World Results

We ran CI Optimizer against some of the most popular open-source projects:

| Project | Findings | High | Estimated Savings |
|---|---|---|---|
| **microsoft/vscode** | 391 | 70 | ~188 min/run |
| **nodejs/node** | 187 | 26 | ~50 min/run |
| **facebook/react** | 95 | 14 | ~20 min/run |
| **vercel/next.js** | 39 | 3 | ~10 min/run |
| **django/django** | 8 | 1 | ~2 min/run |
| **rust-lang/rust** | 6 | 2 | ~9 min/run |
| **pallets/flask** | 6 | 1 | ~2 min/run |

Even well-maintained projects have optimization opportunities hiding in their CI.

## Adopted By

Projects that merged CI Optimizer recommendations:

| Project | Stars | What was improved |
|---|---|---|
| [charmbracelet/bubbletea](https://github.com/charmbracelet/bubbletea) | 29k+ | Permissions, concurrency, timeouts |
| [Delgan/loguru](https://github.com/Delgan/loguru) | 20k+ | Permissions, concurrency, timeouts, pip cache |

> *"Tighter permissions and no more piled up CI runs, love it :)"* — bubbletea maintainer

[Open PRs →](https://github.com/pulls?q=is%3Apr+author%3Ashiftline-tw+is%3Aopen) — more projects reviewing CI Optimizer suggestions.

## Reusable Workflow

Call CI Optimizer from any repo with zero setup:

```yaml
name: Optimize CI
on: [pull_request]

jobs:
  ci-optimizer:
    uses: shiftline-tw/ci-optimizer/.github/workflows/reusable.yml@main
    with:
      fail-on-high: true
```

## GitHub App

Install the [CI Optimizer GitHub App](https://github.com/apps/ci-optimizer-bot) for automatic Check Run reports on every push that modifies workflow files.

## How It Works

CI Optimizer performs static analysis on your GitHub Actions YAML files. It classifies each workflow (test, release, deploy, lint, docs) and applies 24 context-aware rules covering security (supply-chain attacks, injection, release pipeline), caching, parallelism, and cost optimization. No network calls, no API keys, no telemetry.

**Speed**: Analyzes a 1,000-line workflow in under 100ms.
**Zero config**: Works out of the box, no configuration needed.
**No lock-in**: Pure static analysis. Remove it anytime.

## Programmatic Use

```python
from ci_optimizer.analyzer import WorkflowOptimizer
import yaml

with open(".github/workflows/ci.yml") as f:
    workflow = yaml.safe_load(f)

optimizer = WorkflowOptimizer(workflow, "ci.yml")
findings = optimizer.analyze()

for f in findings:
    print(f"{f.severity}: {f.message}")
```

## Why CI Optimizer?

| | CI Optimizer | Blacksmith / WarpBuild | Depot |
|---|---|---|---|
| **What it does** | Finds YAML misconfigurations | Faster runners | Docker build cache |
| **Approach** | Static analysis (fix root cause) | Faster hardware (mask symptoms) | Remote caching |
| **Cost** | Free, forever | $$$+ per seat | $$+ per seat |
| **Setup time** | 30 seconds | Infra migration | Docker config changes |
| **Vendor lock-in** | None (MIT, single file) | Runner dependency | Service dependency |

CI Optimizer fixes the root cause — your workflow configuration — instead of throwing faster hardware at a slow pipeline. Use it first, then consider faster runners for what remains.

## Roadmap

- [ ] Auto-fix mode (apply suggestions automatically)
- [ ] Dynamic analysis (run history, before/after measurement)
- [ ] Cost estimation (GitHub Actions minutes × runner price)
- [ ] Custom rules
- [ ] VS Code extension

## Badge

Show that your project uses CI Optimizer:

```markdown
[![CI Optimized](https://img.shields.io/badge/CI-Optimized-brightgreen?logo=githubactions)](https://github.com/shiftline-tw/ci-optimizer)
```

[![CI Optimized](https://img.shields.io/badge/CI-Optimized-brightgreen?logo=githubactions)](https://github.com/shiftline-tw/ci-optimizer)

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for how to add rules, run tests, and submit changes.

## License

MIT
