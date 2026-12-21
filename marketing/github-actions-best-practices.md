# GitHub Actions Best Practices: 14 Rules That Save 20+ Minutes Per Build

> Target: Dev.to, Hashnode, Medium, personal blog

## Title Options (A/B test)
- "I Analyzed React's GitHub Actions and Found 95 Optimization Opportunities"
- "14 GitHub Actions Mistakes That Are Wasting Your CI Minutes"
- "How to Cut Your GitHub Actions Build Time in Half"

---

## Post Body

Every minute your CI runs, it costs money. At $0.008/min for Linux runners, a 20-minute build that runs 50 times a day costs **$240/month**. And most of that time is wasted.

I built [CI Optimizer](https://github.com/shiftline-tw/ci-optimizer) to find these optimization opportunities automatically. After analyzing some of the most popular open-source projects, here's what I found.

### The Results Were Shocking

| Project | Findings | Potential Savings |
|---|---|---|
| facebook/react | 95 issues | ~20 min/run |
| vercel/next.js | 39 issues | ~10 min/run |
| rust-lang/rust | 6 issues | ~9 min/run |
| django/django | 8 issues | ~2 min/run |

If **React** — maintained by Meta with hundreds of engineers — has 95 optimization opportunities in their CI, your project probably does too.

### Rule 1: Missing Dependency Cache (~60s)

The most common issue. If you install dependencies without caching, every job downloads the internet every time.

**Before:**
```yaml
- uses: actions/setup-node@v4
- run: npm install
```

**After:**
```yaml
- uses: actions/setup-node@v4
  with:
    cache: 'npm'
- run: npm install
```

**Savings:** 30-120 seconds per job.

### Rule 2: Docker Builds Without Layer Cache (~120s)

Docker builds download base images and re-run every layer on every push.

**Before:**
```yaml
- run: docker build -t myapp .
```

**After:**
```yaml
- uses: docker/build-push-action@v5
  with:
    cache-from: type=gha
    cache-to: type=gha,mode=max
```

**Savings:** 60-300 seconds.

### Rule 3: Serial Jobs That Could Be Parallel (~120s)

Many workflows chain jobs with `needs` when they don't actually depend on each other.

```yaml
# Bad: lint waits for test, test waits for build
jobs:
  build: ...
  test:
    needs: build  # Does test really need build artifacts?
  lint:
    needs: test   # Lint doesn't need test results

# Good: run independent jobs in parallel
jobs:
  build: ...
  test: ...    # runs simultaneously
  lint: ...    # runs simultaneously
```

### Rule 4: No Concurrency Groups (~120s)

Push 3 commits in a row? Without concurrency groups, you get 3 full CI runs. The first two are wasted.

```yaml
concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true
```

### Rule 5: No Path Filters (~300s)

Editing README.md triggers a 10-minute build? Add path filters:

```yaml
on:
  push:
    paths-ignore:
      - '**.md'
      - 'docs/**'
      - '.github/ISSUE_TEMPLATE/**'
```

### Rule 6-14 (Quick Hits)

| Rule | Fix | Savings |
|---|---|---|
| Full git clone | `fetch-depth: 1` | 5-30s |
| No permissions | Add `permissions: contents: read` | Security |
| Unpinned actions | Pin to SHA or version tag | Security |
| No timeout | Add `timeout-minutes: 15` | Prevents budget burn |
| Unpinned runner | `ubuntu-24.04` vs `ubuntu-latest` | Reproducibility |
| No cancel-in-progress | Add to concurrency group | 60-300s |
| Outdated checkout | Upgrade to `actions/checkout@v4` | 5s |
| No artifact retention | `retention-days: 7` | Storage cost |
| Duplicate install | Consolidate install steps | 10-30s |

### Try It Yourself

```bash
pip install ci-optimizer
ci-optimizer .github/workflows/
```

Or paste your YAML in the [online playground](https://claude.ai/artifact/GeC9xrrQa2CKgoF31aCm1p).

### Tags
github-actions, ci-cd, devops, optimization, performance, github, automation, build-time

---

## Cross-posting checklist
- [ ] Dev.to (use canonical URL)
- [ ] Hashnode
- [ ] Medium
- [ ] r/devops
- [ ] r/github
- [ ] r/programming
- [ ] Hacker News (Show HN)
- [ ] Twitter thread
- [ ] LinkedIn article
