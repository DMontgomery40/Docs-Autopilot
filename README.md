# Docs Autopilot

LLM‑assisted instructional documentation updates for MkDocs + mike sites. It watches your code diffs, proposes doc changes, and (optionally) opens a PR with edits to `docs/` and `mkdocs.yml`.

## Features
- Plan mode: generates a checklist of suggested updates from diffs (no LLM/API required)
- LLM mode: OpenAI or Anthropic to draft unified diff patches (keeps scope to `docs/` + `mkdocs.yml`)
- Optional `--apply` to stage patches locally
- GitHub Actions workflows to generate plans and PR patches automatically

## Quickstart

1) Install

```
pip install -e .
```

2) Generate a plan (no LLM)

```
docs-autopilot --base origin/development --output mkdocs-docs-plan.md
```

3) Generate a patch with OpenAI (requires `OPENAI_API_KEY`)

```
export OPENAI_API_KEY=... 
docs-autopilot --base origin/development --llm openai --apply
# review changes, then commit to your docs branch (e.g., mkdocs)
```

## GitHub Actions

Add two workflows to your repo:

- Plan on code changes (artifact only)
- Manual LLM patch and PR

See `.github/workflows/examples/` in this repo.

## Safety
- Prompts include only public‑safe excerpts (AGENTS.md, OpenAPI, provider traits, .env.example)
- No PHI/secrets are included; do not pass secrets in content
- Review all PRs — LLM output can be wrong

## License
MIT
