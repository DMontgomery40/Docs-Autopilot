import argparse
import os
import json
from pathlib import Path
from .core import build_plan, call_llm, apply_patch


def main():
    ap = argparse.ArgumentParser(
        prog="docs-autopilot",
        description="LLM-assisted instructional docs updates from code diffs",
    )
    ap.add_argument("--base", default="origin/development", help="Git ref to diff against")
    ap.add_argument("--llm", choices=["openai", "anthropic"], default=None, help="Provider to use (optional)")
    ap.add_argument("--apply", action="store_true", help="Apply returned unified diff to working tree")
    ap.add_argument("--output", default="mkdocs-docs-plan.md", help="Where to write the plan or patch")
    args = ap.parse_args()

    if not args.llm:
        plan = build_plan(args.base)
        Path(args.output).write_text(plan, encoding="utf-8")
        print(f"Wrote plan: {args.output}")
        return

    # LLM path
    prompt = (
        "You are a senior technical writer. Propose concise updates to instructional docs (MkDocs), "
        "modifying only files under docs/ and mkdocs.yml. Output only a unified diff patch.\n\n"
        + build_plan(args.base)
    )
    patch = call_llm(prompt, args.llm)
    Path("mkdocs-docs-llm.patch").write_text(patch, encoding="utf-8")
    print("LLM patch saved: mkdocs-docs-llm.patch")
    if args.apply:
        ok, err = apply_patch("mkdocs-docs-llm.patch")
        if not ok:
            print(f"Failed to apply patch: {err}")
        else:
            print("Patch applied to index.")


if __name__ == "__main__":
    main()
