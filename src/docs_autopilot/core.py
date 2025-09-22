import subprocess
import shlex
from pathlib import Path
from typing import List, Optional, Tuple
import os
import json

ROOT = Path.cwd()


def run(cmd: str, check: bool = True) -> str:
    p = subprocess.run(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if check and p.returncode != 0:
        raise RuntimeError(f"Command failed: {cmd}\n{p.stderr}")
    return p.stdout


def git_diff_names(base: str) -> List[str]:
    out = run(f"git diff --name-only {shlex.quote(base)}..HEAD")
    return [ln.strip() for ln in out.splitlines() if ln.strip()]


def _read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except Exception:
        return ""


def build_plan(base_ref: str) -> str:
    changed = git_diff_names(base_ref)
    agents = _read(Path("AGENTS.md"))
    openapi_json = _read(Path("openapi.json")) or _read(Path("api/openapi.json"))
    traits = _read(Path("config/provider_traits.json"))
    env_example = _read(Path(".env.example"))

    bullets = []
    if any(p.startswith("api/app/") or p == "api/openapi.json" for p in changed):
        bullets.append("Update API usage examples and error mapping to match OpenAPI.")
    if any(p.startswith("api/admin_ui/") for p in changed):
        bullets.append("Review Admin Console flows/screenshots; verify tooltips and docsBase links.")
    if any(p.startswith("config/") for p in changed):
        bullets.append("Adjust backend guidance per provider traits; avoid backend-name gating.")
    if any(p.endswith(".env") or p.endswith(".env.example") for p in changed):
        bullets.append("Update deployment/security pages for new env vars.")
    if any("sinch" in p.lower() or "phaxio" in p.lower() or "sip" in p.lower() for p in changed):
        bullets.append("Re-run provider setup docs and caveats for the changed backend(s).")
    if not bullets:
        bullets.append("Routine doc hygiene: links, anchors, small fixes.")

    sections = [
        "# Docs Autopilot Plan", f"Base: {base_ref}", "",
        "## Changed files", *[f"- {p}" for p in changed[:200]], "",
        "## Suggested updates", *[f"- {b}" for b in bullets], "",
        "## Context (truncated)",
        "### AGENTS.md", (agents or "")[:2800],
        "### provider_traits.json", (traits or "")[:1800],
        "### .env.example", (env_example or "")[:1800],
        "### OpenAPI", (openapi_json or "")[:1800],
    ]
    return "\n".join(sections)


def call_llm(prompt: str, provider: str) -> str:
    provider = provider.lower().strip()
    if provider == "openai":
        key = os.getenv("OPENAI_API_KEY")
        if not key:
            raise RuntimeError("OPENAI_API_KEY not set")
        import requests
        url = os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1/chat/completions")
        model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
        data = {
            "model": model,
            "messages": [
                {"role": "system", "content": "You are a senior technical writer. Output unified diffs only."},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0.2,
        }
        r = requests.post(url, headers=headers, data=json.dumps(data), timeout=60)
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]
    elif provider == "anthropic":
        key = os.getenv("ANTHROPIC_API_KEY")
        if not key:
            raise RuntimeError("ANTHROPIC_API_KEY not set")
        import requests
        url = os.getenv("ANTHROPIC_API_BASE", "https://api.anthropic.com/v1/messages")
        model = os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-latest")
        headers = {"x-api-key": key, "anthropic-version": "2023-06-01", "content-type": "application/json"}
        data = {"model": model, "max_tokens": 2000, "temperature": 0.2, "messages": [{"role": "user", "content": prompt}]}
        r = requests.post(url, headers=headers, data=json.dumps(data), timeout=60)
        r.raise_for_status()
        return r.json()["content"][0]["text"]
    else:
        raise RuntimeError(f"Unsupported provider: {provider}")


def apply_patch(patch_path: str) -> Tuple[bool, str]:
    try:
        run(f"git apply --index {shlex.quote(patch_path)}")
        return True, ""
    except Exception as e:
        return False, str(e)
