# Product Hunt Launch

## Tagline (60 chars max)
Find hidden optimization opportunities in your GitHub Actions

## Description
CI Optimizer is a free, open-source static analyzer for GitHub Actions workflows. It checks 14 rules covering caching, parallelism, security, and cost optimization in under 100ms.

We ran it against the most popular open-source projects and found:
- React: 95 optimization opportunities (~20 min savings per build)
- Next.js: 39 findings (~10 min savings per build)
- Django: 8 findings (~2 min savings per build)

**Install in 10 seconds:**
`pip install ci-optimizer`

**Or add as a GitHub Action:**
`uses: shiftline-tw/ci-optimizer@v1`

**Or try the online playground** — paste your YAML, get instant results.

No API keys, no sign-up, no telemetry. Pure YAML analysis, forever free.

## Topics
- Developer Tools
- GitHub
- DevOps
- Open Source
- Productivity

## First comment
Hey Product Hunt! I built CI Optimizer because I noticed most CI pipeline waste comes from configuration mistakes, not slow code. Missing a cache parameter costs 60 seconds per job per run. No concurrency group means every push spawns duplicate builds.

I ran it against React's CI (1,122 lines of YAML) and found 95 issues — including 14 jobs that download npm dependencies from scratch every run. That's roughly 14 minutes of wasted CI time, every single build.

The tool checks 14 rules in under 100ms and needs zero configuration. It's free and open source, and always will be.

What rules would you want to see added?

---

# Awesome Lists to Submit To

## awesome-github-actions
- Repo: https://github.com/sdras/awesome-actions
- Section: Utility / Linting
- Entry: `[CI Optimizer](https://github.com/shiftline-tw/ci-optimizer) - Static analyzer that finds optimization opportunities in GitHub Actions workflows (caching, parallelism, security).`

## awesome-devops
- Repo: https://github.com/wmariuss/awesome-devops
- Section: CI/CD
- Entry: `[CI Optimizer](https://github.com/shiftline-tw/ci-optimizer) - Find optimization opportunities in GitHub Actions workflows.`

## awesome-actions (another)
- Repo: https://github.com/vchinnipilli/awesome-actions
- Section: Tools
- Entry: same as above

## awesome-ci
- Repo: https://github.com/ligurio/awesome-ci
- Section: Tools
- Entry: `[CI Optimizer](https://github.com/shiftline-tw/ci-optimizer) - Static analysis for GitHub Actions YAML files.`

---

# Newsletter/Blog Outreach Targets

1. **Changelog** (changelog.com) — open source news, they feature new dev tools weekly
2. **Console.dev** — weekly newsletter of the best developer tools
3. **DevOps Weekly** — popular newsletter, accepts community submissions
4. **GitHub Blog** — if the tool gains traction, pitch for a "community spotlight"
5. **The Pragmatic Engineer** — covers developer productivity tools
6. **TLDR Newsletter** — large reach dev newsletter
7. **Hacker Newsletter** — curated from HN front page
