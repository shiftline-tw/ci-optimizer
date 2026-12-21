# awesome-actions PR

## Steps to submit

1. Fork https://github.com/sdras/awesome-actions
2. Edit README.md
3. In the "Static Analysis > Linting" section, add:

```markdown
- [shiftline-tw/ci-optimizer](https://github.com/shiftline-tw/ci-optimizer) - Analyze GitHub Actions workflows and find optimization opportunities — missing caches, serial jobs, unnecessary triggers, and more.
```

4. Create PR with this description:

---

## PR Title
Add ci-optimizer: GitHub Actions workflow analyzer

## PR Body

### What is this action?

[CI Optimizer](https://github.com/shiftline-tw/ci-optimizer) analyzes GitHub Actions workflow YAML files and reports optimization opportunities covering caching, parallelism, security, and cost.

### Why should it be on this list?

- **14 rules** covering the most common workflow misconfigurations
- **Multiple install methods**: GitHub Action, pip, pre-commit, curl, reusable workflow
- **Real results**: tested against React (95 findings), VS Code (391 findings), Node.js (187 findings)
- **Free and open source** (MIT license)
- **Fast**: analyzes a 1,000-line workflow in <100ms
- **Zero config**: works out of the box, no setup needed

### Checklist
- [x] Searched existing entries for duplicates
- [x] Action is published on GitHub Marketplace or usable via `uses:`
- [x] Repository has a clear README with usage instructions
- [x] Repository has a license (MIT)
