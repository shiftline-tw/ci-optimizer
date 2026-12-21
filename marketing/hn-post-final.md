# Hacker News — Show HN Post

## Option A (strongest hook — VS Code data)

**Title:** Show HN: I found 391 CI optimization opportunities in VS Code's GitHub Actions

**URL:** https://github.com/shiftline-tw/ci-optimizer

**First comment (post immediately after submission):**

Hi HN! I built CI Optimizer, a static analyzer for GitHub Actions workflow YAML.

The idea: most CI slowness comes from configuration mistakes, not compute limits. Missing caches, serial jobs that could be parallel, workflows that trigger on README changes — these are all YAML fixes, not infrastructure upgrades.

I tested it against some well-known repos:
- VS Code: 391 findings (70 high), ~188 min savings
- Node.js: 187 findings, ~50 min savings  
- React: 95 findings, ~20 min savings

It checks 14 rules, runs in <100ms, and works offline (zero network calls).

Install: `pip install ci-optimizer`

Technical choices:
- Single Python file — works with `curl | python` for zero-dependency usage
- Pure pattern matching on YAML AST — no ML, no heuristics
- Exit code 1 on high-severity findings for CI gating
- Also available as a GitHub Action, pre-commit hook, and reusable workflow

Happy to discuss the rules, what I'm planning next (auto-fix, dynamic analysis with run history), or how the analysis works under the hood.

## Option B (cost angle)

**Title:** Show HN: CI Optimizer — find wasted GitHub Actions minutes in your YAML config

## Option C (React angle)  

**Title:** Show HN: I analyzed React's CI and found 95 optimization opportunities

## Posting strategy
- Best time: Tuesday-Thursday, 9-11am ET
- Post URL directly to GitHub repo (no blog post needed for Show HN)
- First comment immediately with technical details
- Reply thoughtfully to every comment in the first 2 hours
- Don't ask for upvotes
