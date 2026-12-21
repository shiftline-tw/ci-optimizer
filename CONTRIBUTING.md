# Contributing to CI Optimizer

We welcome contributions! Here's how you can help.

## Adding a New Rule

Each rule lives in the `WorkflowOptimizer` class in `analyzer.py`. To add one:

1. Add a `check_your_rule(self)` method that appends `Finding` objects to `self.findings`
2. Call it from `analyze()`
3. Add a test case to `test-workflow.yml`
4. Update the rule table in `README.md`

```python
def check_your_rule(self):
    for job_name, job in self.jobs.items():
        if some_condition:
            self.findings.append(Finding(
                rule="your-rule-id",
                severity="medium",  # high, medium, or low
                message="What's wrong",
                suggestion="How to fix it",
                estimated_savings_seconds=60,
                job=job_name,
            ))
```

## Running Tests

```bash
pip install pyyaml
python analyzer.py test-workflow.yml
python analyzer.py test-workflow.yml --json
```

## Suggesting Rules

Not sure if your idea is worth a full PR? Open a [Discussion](https://github.com/shiftline-tw/ci-optimizer/discussions/4) first.

## Code Style

- No external dependencies beyond `pyyaml`
- Keep the analyzer a single file for `curl | python` usage
- Every rule needs an estimated savings in seconds
- Severity guide: high = >60s savings, medium = >10s, low = best practice
