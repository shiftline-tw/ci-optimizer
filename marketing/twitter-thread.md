# Twitter/X Thread

## Tweet 1 (hook)
I ran a CI optimizer against React, Next.js, and Django's GitHub Actions workflows.

React alone has 95 optimization opportunities hiding in one workflow file.

Here's what I found (thread):

## Tweet 2 (React)
facebook/react — 1,122 lines of CI YAML

14 jobs install dependencies without caching. That's ~14 minutes of wasted downloads. Every. Single. Run.

Adding `cache: "npm"` to setup-node is a one-line fix.

## Tweet 3 (Next.js)
vercel/next.js — 25+ jobs, all chained serially

The workflow triggers on ALL file changes. A typo fix in README? Full test suite.

Path filters would skip ~300 seconds of unnecessary builds per docs-only PR.

## Tweet 4 (the tool)
I built CI Optimizer to catch these automatically:

- 14 rules (caching, parallelism, security, cost)
- Runs in <100ms
- Zero config
- Free and open source

```
pip install ci-optimizer
ci-optimizer .github/workflows/
```

## Tweet 5 (CTA)
Try it on your repo. I bet you'll find at least 3 things.

GitHub: github.com/shiftline-tw/ci-optimizer
GitHub App: github.com/apps/ci-optimizer-bot

Or just: `pip install ci-optimizer`

Star it if it saves you time.

---

# Reddit Post (r/devops, r/github)

**Title:** I built a free CI optimizer that found 95 issues in React's GitHub Actions workflow

**Body:**
I built an open-source static analyzer for GitHub Actions YAML files. It checks 14 rules covering caching, parallelism, security, and cost optimization.

I ran it against some popular repos:
- **React**: 95 findings, 14 high-severity (missing caches), ~20 min savings/run
- **Next.js**: 39 findings, missing path filters and permissions
- **Django**: 8 findings, missing Python cache
- **Flask**: 6 findings

It runs in <100ms, zero config, no API keys.

**Install:**
```
pip install ci-optimizer
ci-optimizer .github/workflows/
```

**Or as a GitHub Action:**
```yaml
- uses: shiftline-tw/ci-optimizer@v1
```

GitHub: https://github.com/shiftline-tw/ci-optimizer

Would love feedback on what rules to add next. Currently thinking about:
- Auto-fix mode
- Dynamic analysis (actual run time tracking)
- Cost estimation

---

# LinkedIn Post

Just shipped CI Optimizer — a free, open-source tool that finds hidden optimization opportunities in GitHub Actions workflows.

I ran it against React's CI pipeline (1,122 lines of YAML) and found 95 issues. 14 jobs install dependencies without caching. That's ~14 minutes of wasted CI time, every single build.

The tool checks 14 rules in under 100ms:
- Missing dependency caches
- Serial jobs that could run in parallel
- Docker builds without layer caching
- Unnecessary full git clones
- Missing security permissions

Even the best-maintained open-source projects have CI waste hiding in plain sight.

Try it: `pip install ci-optimizer`
GitHub: https://github.com/shiftline-tw/ci-optimizer

#DevOps #CI #GitHubActions #OpenSource #DeveloperTools
