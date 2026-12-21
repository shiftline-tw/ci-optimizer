# Reddit Posts — Ready to Submit

## r/devops (340k members)

**Title:** I built a free static analyzer for GitHub Actions — it found 391 issues in VS Code's CI

**Body:**

After getting frustrated with slow CI builds, I built a tool that analyzes GitHub Actions workflow YAML files and reports optimization opportunities.

I tested it against some popular repos:

| Project | Findings | Potential Savings |
|---|---|---|
| microsoft/vscode | 391 | ~188 min/run |
| nodejs/node | 187 | ~50 min/run |
| facebook/react | 95 | ~20 min/run |
| vercel/next.js | 39 | ~10 min/run |

It checks 14 rules covering:
- Missing dependency caching (npm, pip, Go, Gradle)
- Serial jobs that could run in parallel
- Docker builds without layer caching
- Missing concurrency groups (duplicate runs)
- Over-permissioned workflows
- Missing path filters (CI runs on README changes)

```bash
pip install ci-optimizer
ci-optimizer .github/workflows/
```

It's completely free, open source (MIT), runs locally with zero network calls, and analyzes a 1,000-line workflow in <100ms.

GitHub: https://github.com/shiftline-tw/ci-optimizer

Would love feedback on what rules to add next.

---

## r/github (90k members)

**Title:** I analyzed GitHub Actions workflows from VS Code, React, and Node.js — here's what I found

**Body:**

I built CI Optimizer, a free tool that checks your GitHub Actions YAML for common misconfigurations. I ran it against some of the biggest repos on GitHub:

**microsoft/vscode**: 391 findings (70 high severity), ~188 min of potential savings per run
**nodejs/node**: 187 findings (26 high), ~50 min savings  
**facebook/react**: 95 findings (14 high), ~20 min savings

The most common issues:
1. **Missing dependency caching** — reinstalling packages every build
2. **Serial jobs** — lint > test > build when they don't depend on each other
3. **No concurrency groups** — 3 pushes = 3 full CI runs
4. **Overly broad permissions** — write access to everything by default

Install: `pip install ci-optimizer`
Or use as a GitHub Action: `uses: shiftline-tw/ci-optimizer@v1`

It's read-only, runs in <100ms, and your YAML never leaves your machine.

https://github.com/shiftline-tw/ci-optimizer

---

## r/programming (6M members)

**Title:** I analyzed React's GitHub Actions and found 95 optimization opportunities worth ~20 minutes per build

**Body:**

I've been working on a static analyzer for GitHub Actions YAML files. It pattern-matches against 14 rules covering caching, parallelism, security, and cost.

The most surprising finding: even Facebook/Meta's React repository has 95 issues in its CI configuration, including 14 high-severity ones. Microsoft's VS Code? 391 issues.

The three biggest time wasters in most workflows:

1. **Missing caching** (30-120s per job) — `actions/setup-node` supports `cache: 'npm'` but most workflows don't use it
2. **Serial jobs** (60-180s) — lint, test, and build chained with `needs:` when they're independent
3. **No path filters** (entire build time) — editing README.md triggers a 10-minute build

One-liner to check your project:
```
pip install ci-optimizer && ci-optimizer
```

MIT licensed, single Python file, zero config: https://github.com/shiftline-tw/ci-optimizer

---

## r/node (220k members)

**Title:** I ran a CI analyzer on nodejs/node and found 187 optimization opportunities

**Body:**

I built a static analyzer for GitHub Actions YAML files and tested it on Node.js's CI:

- **187 findings** (26 high severity)
- **~50 minutes** of estimated savings per run
- Key issues: missing caches, serial jobs, no timeout-minutes

The tool checks 14 rules and runs in <100ms. Try it on your own project:

```bash
pip install ci-optimizer
ci-optimizer .github/workflows/
```

Also works as a GitHub Action:
```yaml
- uses: shiftline-tw/ci-optimizer@v1
```

https://github.com/shiftline-tw/ci-optimizer

---

## r/reactjs (450k members)

**Title:** I analyzed facebook/react's GitHub Actions CI — 95 findings, 14 high severity

**Body:**

I built a CI workflow analyzer and tested it against React's GitHub Actions workflows (1,122 lines of YAML across multiple workflow files).

Results:
- **95 optimization opportunities** found
- **14 high severity** (mostly missing caches and serial jobs)  
- **~20 minutes** of estimated savings per CI run

The most common issues were missing dependency caching (npm builds without `cache: 'npm'` in setup-node) and jobs chained serially that could run in parallel.

You can run it on your own React project in 10 seconds:
```bash
pip install ci-optimizer && ci-optimizer
```

Free, open source, zero config: https://github.com/shiftline-tw/ci-optimizer
