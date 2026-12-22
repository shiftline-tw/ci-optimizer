---
title: "I analyzed VS Code, React, and Node.js's GitHub Actions — here's what I found"
published: true
tags: github, devops, ci, opensource
---

GitHub Actions minutes aren't free. Even on the free tier, you get 2,000 minutes/month — and on private repos, overages cost $0.008/minute. Teams running 50 builds/day on a 10-minute pipeline burn through $1,200/month.

I built [CI Optimizer](https://github.com/shiftline-tw/ci-optimizer), a static analyzer that finds optimization opportunities in your workflow YAML files. It checks 14 rules in under 100ms and needs zero configuration.

Then I ran it against some of the most popular open-source projects to see what it would find.

## microsoft/vscode: 391 findings

VS Code is one of the most complex CI setups on GitHub. CI Optimizer found:

- **70 high-severity issues** — massive numbers of missing dependency caches across test, build, and packaging workflows
- **Multiple serial job chains** that could be parallelized
- **No timeout-minutes** on many long-running jobs

**Estimated savings: ~188 minutes per run.** That's over 3 hours of CI time per run.

## nodejs/node: 187 findings

Node.js's CI showed:

- **26 high-severity issues** — missing caches across build and test workflows
- **Serial job chains** in the build pipeline
- **Missing timeout-minutes** and unpinned runners

**Estimated savings: ~50 minutes per run.**

## facebook/react: 95 findings

React's `runtime_build_and_test.yml` is 1,122 lines long and runs 20+ jobs. CI Optimizer found:

- **14 high-severity issues** — mostly missing dependency caches. 14 jobs install Node.js dependencies without `cache: "npm"` on setup-node. That's ~60 seconds wasted per job, per run.
- **23 medium-severity issues** — 22 jobs clone full git history without `fetch-depth: 1`. Each full clone adds ~15 seconds.
- **58 low-severity issues** — no timeout-minutes set, unpinned runners.

**Estimated savings: ~20 minutes per run.**

React runs this workflow on every push to main and every PR. Even conservatively at 30 runs/day, that's 10 hours of CI time saved daily.

## vercel/next.js: 39 findings

Next.js has a 1,051-line CI workflow with 25+ jobs. The biggest finding:

- **Serial job chain**: 25 jobs are chained through `needs:` dependencies on two gateway jobs. Some of these jobs could run in parallel since they don't actually need each other's output.
- **Missing path filters**: The workflow triggers on all file changes — even documentation PRs run the full test suite.
- **No top-level permissions block**: Defaults to broad read-write access.

**Estimated savings: ~10 minutes per run.**

## django/django: 8 findings

Django is well-optimized but still has opportunities:

- 1 high: `scripts-tests` job installs Python dependencies without caching.
- 4 medium: Full git history cloned in 4 jobs.

## rust-lang/rust: 6 findings

The Rust compiler's CI is lean but caught:

- Missing Python dependency cache
- Serial job chain between `calculate_matrix` and dependent jobs
- No path filters

## The 14 Rules

CI Optimizer checks for:

| Category | Rules |
|---|---|
| **Caching** | missing-cache, docker-no-cache |
| **Parallelism** | serial-jobs |
| **Triggers** | no-concurrency, no-cancel-in-progress, no-path-filter |
| **Security** | no-permissions, unpinned-action |
| **Efficiency** | full-git-clone, duplicate-install |
| **Reliability** | no-timeout, unpinned-runner, outdated-checkout, no-artifact-retention |

## Try it in 10 seconds

```bash
pip install ci-optimizer
ci-optimizer .github/workflows/
```

Or add it as a GitHub Action:

```yaml
name: CI Optimizer
on: [pull_request]
jobs:
  optimize:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: shiftline-tw/ci-optimizer@v1
        with:
          fail-on-high: 'true'
```

## What's next

I'm building a **dynamic analysis** mode that connects to your GitHub Actions run history and measures actual before/after improvements. Static analysis tells you what *could* be faster; dynamic analysis tells you what *is* slow.

The static analyzer is and will always be **free and open source**.

---

GitHub: [shiftline-tw/ci-optimizer](https://github.com/shiftline-tw/ci-optimizer)
GitHub App: [Install CI Optimizer](https://github.com/apps/ci-optimizer-bot)

What rules would you want to see added? Drop a comment or open an issue.
