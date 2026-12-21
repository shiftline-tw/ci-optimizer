# CI Optimizer — Showcase Analysis

## Summary Table

| Project | Stars | Workflow Lines | Findings | High | Medium | Low | Est. Savings |
|---|---|---|---|---|---|---|---|
| facebook/react | 234k | 1,122 | 95 | 14 | 23 | 58 | ~20 min/run |
| vercel/next.js | 131k | 1,051 | 39 | 3 | 4 | 32 | ~10 min/run |
| rust-lang/rust | 102k | 357 | 6 | 2 | 2 | 2 | ~9 min/run |
| django/django | 83k | 112 | 8 | 1 | 4 | 3 | ~2 min/run |
| pallets/flask | 69k | 64 | 6 | 1 | 2 | 3 | ~2 min/run |

## Key Takeaways

1. **Caching is the #1 miss** — Every project had at least one missing dependency cache. React had 14 jobs without `cache: "npm"` on setup-node.

2. **Full git clones are everywhere** — React clones full history in 22 jobs. At ~15s each, that's 5+ minutes of unnecessary git traffic per run.

3. **Path filters are rare** — Next.js and Rust trigger on all file changes. A README typo fix runs the entire test suite.

4. **Security permissions are often missing** — Next.js has no top-level `permissions` block, defaulting to broad read-write access.

5. **Even small projects have issues** — Flask (64 lines) still had 6 findings including a missing Python cache.

## Methodology

- Analyzed the main CI/test workflow from each project
- Downloaded directly from GitHub API (live main branch)
- All analysis performed by CI Optimizer v0.1.0
- Analysis time: <100ms per workflow
- Date: December 2026
