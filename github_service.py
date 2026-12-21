"""GitHub API client — read workflow files, create optimization PRs."""

import time
import jwt
import httpx


class GitHubService:
    def __init__(self, app_id: str, private_key: str):
        self.app_id = app_id
        self.private_key = private_key

    def _make_jwt(self) -> str:
        now = int(time.time())
        payload = {"iat": now - 60, "exp": now + 600, "iss": self.app_id}
        return jwt.encode(payload, self.private_key, algorithm="RS256")

    def _get_installation_token(self, installation_id: int) -> str:
        token = self._make_jwt()
        resp = httpx.post(
            f"https://api.github.com/app/installations/{installation_id}/access_tokens",
            headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json"},
        )
        resp.raise_for_status()
        return resp.json()["token"]

    def _headers(self, token: str) -> dict:
        return {"Authorization": f"token {token}", "Accept": "application/vnd.github+json"}

    def get_workflow_files(self, installation_id: int, owner: str, repo: str) -> list[dict]:
        token = self._get_installation_token(installation_id)
        h = self._headers(token)

        resp = httpx.get(
            f"https://api.github.com/repos/{owner}/{repo}/contents/.github/workflows",
            headers=h,
        )
        if resp.status_code == 404:
            return []
        resp.raise_for_status()

        files = []
        for item in resp.json():
            if item["name"].endswith((".yml", ".yaml")):
                content_resp = httpx.get(item["download_url"], headers=h)
                content_resp.raise_for_status()
                files.append({"name": item["name"], "path": item["path"], "content": content_resp.text})
        return files

    def create_optimization_pr(
        self,
        installation_id: int,
        owner: str,
        repo: str,
        branch: str,
        title: str,
        body: str,
        file_changes: list[dict],
    ) -> dict:
        token = self._get_installation_token(installation_id)
        h = self._headers(token)
        base = f"https://api.github.com/repos/{owner}/{repo}"

        main_ref = httpx.get(f"{base}/git/ref/heads/main", headers=h)
        if main_ref.status_code == 404:
            main_ref = httpx.get(f"{base}/git/ref/heads/master", headers=h)
        main_ref.raise_for_status()
        sha = main_ref.json()["object"]["sha"]

        httpx.post(f"{base}/git/refs", headers=h, json={"ref": f"refs/heads/{branch}", "sha": sha})

        for fc in file_changes:
            existing = httpx.get(f"{base}/contents/{fc['path']}?ref={branch}", headers=h)
            payload = {
                "message": f"ci: optimize {fc['path']}",
                "content": fc["content_b64"],
                "branch": branch,
            }
            if existing.status_code == 200:
                payload["sha"] = existing.json()["sha"]
            httpx.put(f"{base}/contents/{fc['path']}", headers=h, json=payload).raise_for_status()

        pr_resp = httpx.post(
            f"{base}/pulls",
            headers=h,
            json={"title": title, "body": body, "head": branch, "base": "main"},
        )
        if pr_resp.status_code == 422:
            pr_resp = httpx.post(
                f"{base}/pulls",
                headers=h,
                json={"title": title, "body": body, "head": branch, "base": "master"},
            )
        pr_resp.raise_for_status()
        return pr_resp.json()

    def create_check_run(
        self, installation_id: int, owner: str, repo: str, head_sha: str, summary: str
    ) -> dict:
        token = self._get_installation_token(installation_id)
        h = self._headers(token)
        resp = httpx.post(
            f"https://api.github.com/repos/{owner}/{repo}/check-runs",
            headers=h,
            json={
                "name": "CI Optimizer",
                "head_sha": head_sha,
                "status": "completed",
                "conclusion": "neutral",
                "output": {"title": "CI Optimization Report", "summary": summary},
            },
        )
        resp.raise_for_status()
        return resp.json()
