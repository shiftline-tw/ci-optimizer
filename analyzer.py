#!/usr/bin/env python3
"""GitHub Actions Workflow Optimizer - Analyzes YAML and suggests speed improvements."""

import yaml
import sys
import re
import json
from pathlib import Path
from dataclasses import dataclass, field, asdict


@dataclass
class Finding:
    rule: str
    severity: str  # "critical", "high", "medium", "low"
    message: str
    suggestion: str
    estimated_savings_seconds: int = 0
    job: str = ""
    step: str = ""


INJECTABLE_CONTEXTS = [
    "github.event.issue.title",
    "github.event.issue.body",
    "github.event.pull_request.title",
    "github.event.pull_request.body",
    "github.event.comment.body",
    "github.event.review.body",
    "github.event.review_comment.body",
    "github.event.pages.*.page_name",
    "github.event.commits.*.message",
    "github.event.commits.*.author.email",
    "github.event.commits.*.author.name",
    "github.event.head_commit.message",
    "github.event.head_commit.author.email",
    "github.event.head_commit.author.name",
    "github.event.workflow_run.head_branch",
    "github.event.workflow_run.head_commit.message",
    "github.event.workflow_run.head_commit.author.email",
    "github.head_ref",
    "github.event.discussion.title",
    "github.event.discussion.body",
]


class WorkflowOptimizer:
    def __init__(self, workflow: dict, filename: str = ""):
        self.workflow = workflow
        self.filename = filename
        self.findings: list[Finding] = []

    def analyze(self) -> list[Finding]:
        self.findings = []
        jobs = self.workflow.get("jobs", {})
        for job_name, job in jobs.items():
            self._check_cache(job_name, job)
            self._check_checkout_version(job_name, job)
            self._check_timeout(job_name, job)
            self._check_runner(job_name, job)
            self._check_docker_cache(job_name, job)
            self._check_unpinned_actions(job_name, job)
            self._check_artifact_retention(job_name, job)
            self._check_duplicate_install(job_name, job)
            self._check_expression_injection(job_name, job)
            self._check_deprecated_commands(job_name, job)
            self._check_macos_runner_cost(job_name, job)
        self._check_concurrency()
        self._check_parallelism()
        self._check_trigger_filters()
        self._check_cancel_in_progress()
        self._check_permissions()
        self._check_pull_request_target()
        severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        self.findings.sort(key=lambda f: severity_order.get(f.severity, 4))
        return self.findings

    def _get_steps(self, job: dict) -> list[dict]:
        return job.get("steps", [])

    def _step_uses(self, step: dict) -> str:
        return step.get("uses", "")

    def _step_run(self, step: dict) -> str:
        return step.get("run", "")

    # --- Rules ---

    def _check_cache(self, job_name: str, job: dict):
        steps = self._get_steps(job)
        has_cache = False
        has_setup_with_cache = False
        pkg_managers = []

        for step in steps:
            uses = self._step_uses(step)
            run = self._step_run(step)

            if "actions/cache@" in uses:
                has_cache = True

            with_block = step.get("with", {})
            if isinstance(with_block, dict) and with_block.get("cache"):
                has_setup_with_cache = True

            if "setup-node" in uses and not with_block.get("cache"):
                pkg_managers.append("node")
            if "setup-python" in uses and not with_block.get("cache"):
                pkg_managers.append("python")
            if "setup-go" in uses and not with_block.get("cache"):
                pkg_managers.append("go")
            if "setup-java" in uses and not with_block.get("cache"):
                pkg_managers.append("java")

            if re.search(r"npm (ci|install)", run) or "yarn install" in run or "pnpm install" in run:
                if "node" not in pkg_managers:
                    pkg_managers.append("node")
            if re.search(r"pip install", run):
                if "python" not in pkg_managers:
                    pkg_managers.append("python")

        if not has_cache and not has_setup_with_cache and pkg_managers:
            managers_str = ", ".join(set(pkg_managers))
            self.findings.append(Finding(
                rule="missing-cache",
                severity="high",
                message=f"Job '{job_name}' installs dependencies ({managers_str}) without caching.",
                suggestion=self._cache_suggestion(pkg_managers[0]),
                estimated_savings_seconds=60,
                job=job_name,
            ))

    def _cache_suggestion(self, pkg: str) -> str:
        suggestions = {
            "node": 'Add cache to setup-node:\n  - uses: actions/setup-node@v4\n    with:\n      node-version: 20\n      cache: "npm"',
            "python": 'Add cache to setup-python:\n  - uses: actions/setup-python@v5\n    with:\n      python-version: "3.12"\n      cache: "pip"',
            "go": 'Add cache to setup-go:\n  - uses: actions/setup-go@v5\n    with:\n      go-version: "1.22"\n      cache: true',
            "java": 'Add cache to setup-java:\n  - uses: actions/setup-java@v4\n    with:\n      cache: "gradle"',
        }
        return suggestions.get(pkg, "Add actions/cache step for your dependency manager.")

    def _check_checkout_version(self, job_name: str, job: dict):
        for step in self._get_steps(job):
            uses = self._step_uses(step)
            match = re.match(r"actions/checkout@v(\d+)", uses)
            if match and int(match.group(1)) < 4:
                self.findings.append(Finding(
                    rule="outdated-checkout",
                    severity="low",
                    message=f"Job '{job_name}' uses checkout@v{match.group(1)} (latest is v4).",
                    suggestion="Upgrade to actions/checkout@v4 for faster sparse checkout support.",
                    estimated_savings_seconds=5,
                    job=job_name,
                ))

    def _check_timeout(self, job_name: str, job: dict):
        if "timeout-minutes" not in job:
            self.findings.append(Finding(
                rule="no-timeout",
                severity="low",
                message=f"Job '{job_name}' has no timeout-minutes set.",
                suggestion="Add timeout-minutes to prevent runaway builds burning budget:\n  timeout-minutes: 15",
                job=job_name,
            ))

    def _check_runner(self, job_name: str, job: dict):
        runs_on = job.get("runs-on", "")
        if isinstance(runs_on, str) and runs_on == "ubuntu-latest":
            self.findings.append(Finding(
                rule="unpinned-runner",
                severity="low",
                message=f"Job '{job_name}' uses ubuntu-latest (can change unexpectedly).",
                suggestion="Pin to ubuntu-24.04 for reproducibility.",
                job=job_name,
            ))

    def _check_concurrency(self):
        if "concurrency" not in self.workflow:
            triggers = self.workflow.get("on", self.workflow.get(True, {}))
            if isinstance(triggers, dict) and ("push" in triggers or "pull_request" in triggers):
                self.findings.append(Finding(
                    rule="no-concurrency",
                    severity="medium",
                    message="Workflow has no concurrency group — multiple runs on same branch waste minutes.",
                    suggestion='Add at top level:\nconcurrency:\n  group: ${{ github.workflow }}-${{ github.ref }}\n  cancel-in-progress: true',
                    estimated_savings_seconds=120,
                ))

    def _check_cancel_in_progress(self):
        conc = self.workflow.get("concurrency", {})
        if isinstance(conc, dict) and not conc.get("cancel-in-progress", False):
            if conc:
                self.findings.append(Finding(
                    rule="no-cancel-in-progress",
                    severity="medium",
                    message="Concurrency group exists but cancel-in-progress is not enabled.",
                    suggestion="Add cancel-in-progress: true to avoid running stale builds.",
                    estimated_savings_seconds=60,
                ))

    def _check_parallelism(self):
        jobs = self.workflow.get("jobs", {})
        if len(jobs) >= 2:
            dependency_graph = {}
            for name, job in jobs.items():
                dependency_graph[name] = job.get("needs", [])
                if isinstance(dependency_graph[name], str):
                    dependency_graph[name] = [dependency_graph[name]]

            independent_jobs = [n for n, deps in dependency_graph.items() if not deps]
            serial_jobs = [n for n, deps in dependency_graph.items() if deps]

            if len(independent_jobs) <= 1 and len(serial_jobs) >= 2:
                chain = []
                for name, deps in dependency_graph.items():
                    if deps:
                        chain.append(f"{deps[0]} -> {name}")
                if chain:
                    self.findings.append(Finding(
                        rule="serial-jobs",
                        severity="high",
                        message=f"Jobs are chained serially: {', '.join(chain)}. If independent, run in parallel.",
                        suggestion="Remove 'needs' from jobs that don't actually depend on each other's output.",
                        estimated_savings_seconds=180,
                    ))

    def _check_docker_cache(self, job_name: str, job: dict):
        for step in self._get_steps(job):
            run = self._step_run(step)
            uses = self._step_uses(step)
            if "docker build" in run and "--cache-from" not in run:
                if not any("docker/build-push-action" in self._step_uses(s) for s in self._get_steps(job)):
                    self.findings.append(Finding(
                        rule="docker-no-cache",
                        severity="high",
                        message=f"Job '{job_name}' runs `docker build` without layer caching.",
                        suggestion="Use docker/build-push-action with GitHub Actions cache:\n"
                                   "  - uses: docker/build-push-action@v6\n    with:\n"
                                   "      cache-from: type=gha\n      cache-to: type=gha,mode=max",
                        estimated_savings_seconds=120,
                        job=job_name,
                    ))
                    break

    def _check_unpinned_actions(self, job_name: str, job: dict):
        for step in self._get_steps(job):
            uses = self._step_uses(step)
            if not uses or uses.startswith("./"):
                continue
            if "@" not in uses:
                self.findings.append(Finding(
                    rule="unpinned-action",
                    severity="high",
                    message=f"Job '{job_name}' uses '{uses}' without version pin.",
                    suggestion=f"Pin to a commit SHA for supply-chain security: {uses}@<sha>",
                    job=job_name,
                ))
            elif uses.endswith("@master") or uses.endswith("@main"):
                self.findings.append(Finding(
                    rule="branch-pinned-action",
                    severity="high",
                    message=f"Job '{job_name}' pins '{uses.split('@')[0]}' to a branch (mutable, vulnerable to tag hijacking).",
                    suggestion="Pin to a commit SHA for supply-chain security.",
                    job=job_name,
                ))
            else:
                ref = uses.split("@")[1] if "@" in uses else ""
                if ref and re.match(r"^v\d", ref) and not re.match(r"^[0-9a-f]{40}$", ref):
                    action_name = uses.split("@")[0]
                    if not action_name.startswith("actions/"):
                        self.findings.append(Finding(
                            rule="tag-pinned-action",
                            severity="medium",
                            message=f"Job '{job_name}' pins '{action_name}' to tag '{ref}' (mutable).",
                            suggestion=f"Pin to a commit SHA for supply-chain security: {action_name}@<sha> # {ref}",
                            job=job_name,
                        ))

    def _check_artifact_retention(self, job_name: str, job: dict):
        for step in self._get_steps(job):
            uses = self._step_uses(step)
            if "actions/upload-artifact@" in uses:
                with_block = step.get("with", {})
                if not with_block.get("retention-days"):
                    self.findings.append(Finding(
                        rule="no-artifact-retention",
                        severity="low",
                        message=f"Job '{job_name}' uploads artifacts without setting retention-days (default 90 days).",
                        suggestion="Add retention-days to save storage costs:\n  with:\n    retention-days: 7",
                        job=job_name,
                    ))

    def _check_duplicate_install(self, job_name: str, job: dict):
        install_count = 0
        for step in self._get_steps(job):
            run = self._step_run(step)
            if re.search(r"npm (ci|install)\b", run) or "yarn install" in run or "pnpm install" in run:
                install_count += 1
        if install_count >= 2:
            self.findings.append(Finding(
                rule="duplicate-install",
                severity="medium",
                message=f"Job '{job_name}' runs dependency install {install_count} times.",
                suggestion="Install dependencies once and reuse across steps.",
                estimated_savings_seconds=30,
                job=job_name,
            ))

    def _check_permissions(self):
        if "permissions" not in self.workflow:
            self.findings.append(Finding(
                rule="no-permissions",
                severity="medium",
                message="Workflow has no top-level permissions — defaults to broad read-write access.",
                suggestion="Add least-privilege permissions:\npermissions:\n  contents: read",
            ))

    def _check_trigger_filters(self):
        triggers = self.workflow.get("on", self.workflow.get(True, {}))
        if isinstance(triggers, dict):
            push = triggers.get("push", {})
            pr = triggers.get("pull_request", {})
            if isinstance(push, dict) and not push.get("paths") and not push.get("paths-ignore"):
                if isinstance(pr, dict) and not pr.get("paths") and not pr.get("paths-ignore"):
                    self.findings.append(Finding(
                        rule="no-path-filter",
                        severity="medium",
                        message="Workflow triggers on all file changes — runs even when only docs/README change.",
                        suggestion='Add path filters to skip unnecessary runs:\non:\n  push:\n    paths-ignore:\n      - "**.md"\n      - "docs/**"',
                        estimated_savings_seconds=300,
                    ))

    # --- New security rules ---

    def _check_pull_request_target(self):
        triggers = self.workflow.get("on", self.workflow.get(True, {}))
        if not isinstance(triggers, dict):
            return
        if "pull_request_target" not in triggers:
            return
        jobs = self.workflow.get("jobs", {})
        for job_name, job in jobs.items():
            for step in self._get_steps(job):
                uses = self._step_uses(step)
                with_block = step.get("with", {})
                if "actions/checkout@" in uses and isinstance(with_block, dict):
                    ref = str(with_block.get("ref", ""))
                    if "pull_request.head" in ref or "github.head_ref" in ref:
                        self.findings.append(Finding(
                            rule="dangerous-checkout",
                            severity="critical",
                            message=f"Job '{job_name}' checks out PR head in a pull_request_target workflow — exposes secrets to fork PRs.",
                            suggestion="Never checkout untrusted PR code in pull_request_target. Use 'pull_request' trigger instead, or run untrusted code in a separate unprivileged workflow.",
                            job=job_name,
                        ))

    def _check_expression_injection(self, job_name: str, job: dict):
        for step in self._get_steps(job):
            run = self._step_run(step)
            if not run:
                continue
            for context in INJECTABLE_CONTEXTS:
                pattern = context.replace(".*.", r"\.[^}]+\.")
                if re.search(r"\$\{\{\s*" + pattern + r"\s*\}\}", run):
                    self.findings.append(Finding(
                        rule="expression-injection",
                        severity="critical",
                        message=f"Job '{job_name}' interpolates '${{{{ {context} }}}}' in a run: block — command injection via PR title/body/commit message.",
                        suggestion=f"Pass the value as an environment variable instead:\n  env:\n    VALUE: ${{{{ {context} }}}}\n  run: echo \"$VALUE\"",
                        job=job_name,
                    ))
                    break

    def _check_deprecated_commands(self, job_name: str, job: dict):
        for step in self._get_steps(job):
            run = self._step_run(step)
            if not run:
                continue
            if "::set-output " in run or "::save-state " in run:
                deprecated = "set-output" if "::set-output " in run else "save-state"
                replacement = "$GITHUB_OUTPUT" if deprecated == "set-output" else "$GITHUB_STATE"
                self.findings.append(Finding(
                    rule="deprecated-commands",
                    severity="medium",
                    message=f"Job '{job_name}' uses deprecated '::{deprecated}' workflow command.",
                    suggestion=f"Replace with {replacement}:\n  run: echo \"key=value\" >> {replacement}",
                    job=job_name,
                ))

    def _check_macos_runner_cost(self, job_name: str, job: dict):
        runs_on = job.get("runs-on", "")
        if isinstance(runs_on, str) and "macos" in runs_on.lower():
            steps = self._get_steps(job)
            has_macos_specific = False
            for step in steps:
                run = self._step_run(step)
                uses = self._step_uses(step)
                if any(kw in run.lower() for kw in ["xcodebuild", "xcrun", "swift ", "brew ", "xctest", "ios", "macos"]):
                    has_macos_specific = True
                    break
                if any(kw in uses.lower() for kw in ["apple", "xcode", "ios", "macos", "swift"]):
                    has_macos_specific = True
                    break
            if not has_macos_specific:
                self.findings.append(Finding(
                    rule="expensive-macos-runner",
                    severity="medium",
                    message=f"Job '{job_name}' runs on macOS (10x Linux cost) but has no macOS-specific steps.",
                    suggestion="Switch to ubuntu-latest unless macOS-specific behavior is being tested.",
                    job=job_name,
                ))


def analyze_file(path: str) -> dict:
    p = Path(path)
    with open(p) as f:
        workflow = yaml.safe_load(f)

    optimizer = WorkflowOptimizer(workflow, p.name)
    findings = optimizer.analyze()

    total_savings = sum(f.estimated_savings_seconds for f in findings)

    return {
        "file": str(p),
        "findings": [asdict(f) for f in findings],
        "summary": {
            "total_findings": len(findings),
            "critical": sum(1 for f in findings if f.severity == "critical"),
            "high": sum(1 for f in findings if f.severity == "high"),
            "medium": sum(1 for f in findings if f.severity == "medium"),
            "low": sum(1 for f in findings if f.severity == "low"),
            "estimated_savings_seconds": total_savings,
        }
    }


def print_report(result: dict):
    print(f"\n{'='*60}")
    print(f"  CI Optimizer — {result['file']}")
    print(f"{'='*60}")

    s = result["summary"]
    if s["total_findings"] == 0:
        print("\n  No issues found. Workflow looks optimized.\n")
        return

    savings_min = s["estimated_savings_seconds"] / 60
    parts = []
    if s.get("critical", 0):
        parts.append(f"{s['critical']} critical")
    parts.append(f"{s['high']} high")
    parts.append(f"{s['medium']} medium")
    parts.append(f"{s['low']} low")
    print(f"\n  Found {s['total_findings']} issues ({', '.join(parts)})")
    print(f"  Estimated savings: ~{savings_min:.0f} min per run")
    print(f"{'='*60}\n")

    icons = {"critical": "CRIT", "high": "HIGH", "medium": "MED ", "low": "LOW "}

    for i, f in enumerate(result["findings"], 1):
        icon = icons.get(f["severity"], "")
        savings = f""" (~{f['estimated_savings_seconds']}s)""" if f["estimated_savings_seconds"] else ""
        print(f"  [{icon}] {f['rule']}{savings}")
        print(f"         {f['message']}")
        print(f"         -> {f['suggestion']}")
        print()


def analyze_directory(dir_path: str) -> list[dict]:
    p = Path(dir_path)
    results = []
    for yaml_file in sorted(p.glob("*.yml")) + sorted(p.glob("*.yaml")):
        try:
            results.append(analyze_file(str(yaml_file)))
        except Exception as e:
            print(f"  Error parsing {yaml_file}: {e}", file=sys.stderr)
    return results


def main():
    import argparse

    parser = argparse.ArgumentParser(
        prog="ci-optimizer",
        description="Analyze GitHub Actions workflows and find optimization opportunities.",
        epilog="Docs & source: https://github.com/shiftline-tw/ci-optimizer",
    )
    parser.add_argument(
        "target",
        nargs="?",
        default=".github/workflows",
        help="Path to a workflow YAML file or a directory (default: .github/workflows)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="output_json",
        help="Output results as JSON",
    )
    parser.add_argument(
        "--version",
        action="version",
        version="%(prog)s 0.2.0",
    )

    args = parser.parse_args()
    target = args.target

    p = Path(target)
    if not p.exists():
        print(f"Error: '{target}' not found.", file=sys.stderr)
        sys.exit(1)

    if p.is_dir():
        results = analyze_directory(target)
    else:
        results = [analyze_file(target)]

    if not results:
        print(f"No workflow files found in '{target}'.", file=sys.stderr)
        sys.exit(1)

    if args.output_json:
        print(json.dumps(results, indent=2))
    else:
        for r in results:
            print_report(r)

        total_findings = sum(r["summary"]["total_findings"] for r in results)
        total_savings = sum(r["summary"]["estimated_savings_seconds"] for r in results)
        if total_findings > 0:
            print(f"  Total: {total_findings} findings across {len(results)} workflow(s)")
            print(f"  Potential savings: ~{total_savings // 60} min per run")
            print()

    has_critical = any(r["summary"].get("critical", 0) > 0 for r in results)
    has_high = any(r["summary"]["high"] > 0 for r in results)
    sys.exit(2 if has_critical else (1 if has_high else 0))


if __name__ == "__main__":
    main()
