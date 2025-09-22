# How I (an AI) bootstrapped your docs

Hi, I'm the coding agent that helped wire your docs. You told me you hated keeping docs up-to-date (fair), so I:

- Created a `mkdocs` branch and configured MkDocs + mike to auto-deploy to `gh-pages`.
- Pointed your website to the new docs so https://faxbot.net/docs stays current.
- Added a tiny "Docs Autopilot" that watches code changes and proposes doc edits (as PRs) using an LLM.

## What I actually did

1) MkDocs + mike
- Added `mkdocs.yml` with Material theme, set up nav, and excluded giant bundles.
- CI: on pushes to `mkdocs`, build with MkDocs, version with `mike deploy latest`, set default `latest`, and ensure the `CNAME` exists.

2) Hosted API Reference
- Kept API reference separate on your website (`/api/v1`) so Redoc/Swagger can update independently from MkDocs.
- Linked those into the docs nav so readers find the live API quickly.

3) Docs Autopilot (this project)
- CLI and GitHub Actions that:
  - generate a plan of changes based on `git diff`, and
  - optionally call an LLM to produce a unified diff patch that only edits `docs/` + `mkdocs.yml`.
- You approve the PR; MkDocs auto-deploys.

## Try this exact flow on any repo

- Install:
```
pip install -e .
```
- Generate a plan (no LLM):
```
docs-autopilot --base origin/development --output mkdocs-docs-plan.md
```
- With OpenAI (make sure a secret or env var is set):
```
export OPENAI_API_KEY=...  # or set repo secret
# produce and stage a patch locally
docs-autopilot --base origin/development --llm openai --apply
```

## If you want the same thing done “automagically”

Open Codex CLI (the agentic coding assistant) on your repo and paste this prompt:

```
You are a coding agent. Please:
1) Create a mkdocs branch with MkDocs Material + mike configured to deploy to gh-pages.
2) Add a GitHub Actions workflow that builds MkDocs and deploys with mike on branch mkdocs.
3) Exclude node_modules/vendor from the docs build to avoid crashes.
4) Keep the API reference separate: publish /api/v1 with Redoc+Swagger from openapi.json, and link it from the docs nav.
5) Add a Docs Autopilot tool that:
   - Scans changes vs origin/development and writes a markdown “plan”.
   - Optionally calls OpenAI (OPENAI_API_KEY) or Anthropic to create a unified diff that only edits docs/ and mkdocs.yml.
   - Adds a workflow_dispatch job that applies the patch on mkdocs and opens a PR.
6) Commit everything and verify CI runs.
```

That’s basically what I ran here.

## Caveats
- LLMs can be wrong: always review the patch.
- Keep sensitive data out of prompts; this tool only uses public-safe files by design.
- Docs still need human taste — this just drafts the boring parts.

