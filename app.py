"""GitHub App webhook server — receives events, analyzes workflows, posts results."""

import hashlib
import hmac
import logging
import os

import yaml
from fastapi import FastAPI, Request, HTTPException

from analyzer import WorkflowOptimizer
from github_service import GitHubService

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("ci-optimizer")

app = FastAPI(title="CI Optimizer")

GITHUB_APP_ID = os.environ.get("GITHUB_APP_ID", "")
GITHUB_PRIVATE_KEY = os.environ.get("GITHUB_PRIVATE_KEY", "")
GITHUB_WEBHOOK_SECRET = os.environ.get("GITHUB_WEBHOOK_SECRET", "")

gh = GitHubService(GITHUB_APP_ID, GITHUB_PRIVATE_KEY)


def verify_signature(payload: bytes, signature: str) -> bool:
    if not GITHUB_WEBHOOK_SECRET:
        return True
    expected = "sha256=" + hmac.new(
        GITHUB_WEBHOOK_SECRET.encode(), payload, hashlib.sha256
    ).hexdigest()
    return hmac.compare_digest(expected, signature)


def analyze_workflow_content(name: str, content: str) -> dict | None:
    try:
        workflow = yaml.safe_load(content)
    except yaml.YAMLError:
        return None
    if not isinstance(workflow, dict):
        return None
    optimizer = WorkflowOptimizer(workflow, name)
    findings = optimizer.analyze()
    if not findings:
        return None
    return {
        "file": name,
        "findings": findings,
        "high": sum(1 for f in findings if f.severity == "high"),
        "medium": sum(1 for f in findings if f.severity == "medium"),
        "total_savings": sum(f.estimated_savings_seconds for f in findings),
    }


def build_check_summary(results: list[dict]) -> str:
    lines = ["## CI Optimization Report\n"]
    total_savings = 0
    total_findings = 0

    for r in results:
        total_savings += r["total_savings"]
        total_findings += len(r["findings"])
        lines.append(f"### `{r['file']}` — {len(r['findings'])} issues\n")
        for f in r["findings"]:
            icon = {"high": "🔴", "medium": "🟡", "low": "⚪"}[f.severity]
            savings = f" (~{f.estimated_savings_seconds}s)" if f.estimated_savings_seconds else ""
            lines.append(f"- {icon} **{f.rule}**{savings}: {f.message}")
            lines.append(f"  - 💡 {f.suggestion.split(chr(10))[0]}")
        lines.append("")

    header = (
        f"Found **{total_findings} optimizations** across {len(results)} workflow(s). "
        f"Estimated savings: **~{total_savings // 60} min/run**.\n"
    )
    lines.insert(1, header)
    return "\n".join(lines)


@app.post("/webhook")
async def webhook(request: Request):
    payload = await request.body()
    signature = request.headers.get("X-Hub-Signature-256", "")
    if not verify_signature(payload, signature):
        raise HTTPException(status_code=401, detail="Invalid signature")

    event = request.headers.get("X-GitHub-Event", "")
    data = await request.json()

    if event == "installation" and data.get("action") in ("created",):
        await handle_installation(data)
    elif event == "push":
        await handle_push(data)

    return {"ok": True}


async def handle_installation(data: dict):
    installation_id = data["installation"]["id"]
    repos = data.get("repositories", [])
    log.info(f"New installation {installation_id}, {len(repos)} repos")

    for repo_info in repos:
        full_name = repo_info["full_name"]
        owner, repo = full_name.split("/")
        await scan_repo(installation_id, owner, repo)


async def handle_push(data: dict):
    installation_id = data["installation"]["id"]
    full_name = data["repository"]["full_name"]
    owner, repo = full_name.split("/")
    head_sha = data.get("after", "")

    changed_files = []
    for commit in data.get("commits", []):
        changed_files.extend(commit.get("added", []))
        changed_files.extend(commit.get("modified", []))

    workflow_changed = any(f.startswith(".github/workflows/") for f in changed_files)
    if not workflow_changed:
        return

    log.info(f"Workflow changed in {full_name}, scanning")
    results = await scan_repo(installation_id, owner, repo)

    if results and head_sha:
        summary = build_check_summary(results)
        try:
            gh.create_check_run(installation_id, owner, repo, head_sha, summary)
            log.info(f"Posted check run to {full_name}")
        except Exception as e:
            log.error(f"Failed to post check run: {e}")


async def scan_repo(installation_id: int, owner: str, repo: str) -> list[dict]:
    try:
        files = gh.get_workflow_files(installation_id, owner, repo)
    except Exception as e:
        log.error(f"Failed to read workflows from {owner}/{repo}: {e}")
        return []

    results = []
    for wf in files:
        result = analyze_workflow_content(wf["name"], wf["content"])
        if result:
            results.append(result)

    if results:
        log.info(f"{owner}/{repo}: {sum(len(r['findings']) for r in results)} findings across {len(results)} workflows")

    return results


@app.get("/health")
async def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
