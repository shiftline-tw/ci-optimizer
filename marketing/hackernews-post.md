# Show HN: CI Optimizer – Find hidden optimization opportunities in GitHub Actions workflows

I built a free, open-source static analyzer for GitHub Actions YAML files. It catches common performance mistakes that waste CI minutes — missing caches, unnecessary serial jobs, full git clones, and more.

**Why I built it:**
I was looking at how much teams spend on GitHub Actions minutes and realized most of the waste comes from configuration mistakes, not slow code. Missing a `cache: "npm"` on setup-node costs ~60 seconds every run. No concurrency group means every push to the same branch runs the full pipeline again. These are easy fixes but nobody audits their CI YAML.

**What it does:**
- 14 rules covering caching, parallelism, security, and cost
- Analyzes a 1,000-line workflow in under 100ms
- Zero config, no API keys, no telemetry
- Works as a pip package, GitHub Action, or just `curl | python`

**Real-world results:**
I ran it against some famous repos:
- facebook/react: 95 findings (14 high), ~20 min savings/run
- vercel/next.js: 39 findings (3 high), ~10 min savings/run
- django/django: 8 findings, ~2 min savings/run

Even the best-maintained projects have optimization opportunities in their CI.

**Try it:**
```
pip install ci-optimizer
ci-optimizer .github/workflows/
```

Or add to your repo as a GitHub Action:
```yaml
- uses: shiftline-tw/ci-optimizer@v1
```

GitHub: https://github.com/shiftline-tw/ci-optimizer
GitHub App: https://github.com/apps/ci-optimizer-bot

Looking for feedback on:
1. What other rules would be useful?
2. Would you use a "dynamic analysis" mode that tracks actual run times and measures before/after?
3. Any false positive patterns I should handle?
