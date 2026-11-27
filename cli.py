"""CLI interface for Prompt Engineering Playground."""

from __future__ import annotations

import argparse
from pathlib import Path

from src.comparator import compare_techniques, save_comparison_report
from src.llm_client import DEFAULT_MODELS, LLMClient, LLMConfig
from src.prompt_library import load_prompt_library
from src.techniques import TECHNIQUES, build_technique_prompt

ROOT = Path(__file__).parent


def main() -> None:
    parser = argparse.ArgumentParser(description="Prompt Engineering Playground CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    run_p = sub.add_parser("run", help="Run a single prompt")
    run_p.add_argument("--prompt", required=True, help="Prompt text")
    run_p.add_argument("--technique", default="zero_shot", choices=list(TECHNIQUES.keys()))
    run_p.add_argument("--provider", default="groq", choices=list(DEFAULT_MODELS.keys()))
    run_p.add_argument("--model", default="openai/gpt-oss-20b")
    run_p.add_argument("--temperature", type=float, default=0.4)
    run_p.add_argument("--max-tokens", type=int, default=400)
    run_p.add_argument("--system", default="")

    cmp_p = sub.add_parser("compare", help="Compare all 5 techniques on a single task")
    cmp_p.add_argument("--task-name", default="CLI Benchmark")
    cmp_p.add_argument("--task", required=True, help="Task input text")
    cmp_p.add_argument("--provider", default="groq", choices=list(DEFAULT_MODELS.keys()))
    cmp_p.add_argument("--model", default="openai/gpt-oss-20b")
    cmp_p.add_argument("--temperature", type=float, default=0.3)
    cmp_p.add_argument("--save", action="store_true")

    lib_p = sub.add_parser("library", help="List or execute prompts from the prompt library")
    lib_p.add_argument("--id", default="", help="Optional prompt ID to execute (e.g. SUM-01)")
    lib_p.add_argument("--provider", default="groq", choices=list(DEFAULT_MODELS.keys()))

    args = parser.parse_args()
    client = LLMClient()

    if args.command == "run":
        sys_msg, user_prompt = build_technique_prompt(args.technique, args.prompt)
        if args.system:
            sys_msg = args.system
        cfg = LLMConfig(
            provider=args.provider,
            model=args.model,
            temperature=args.temperature,
            max_tokens=args.max_tokens,
            system_instruction=sys_msg,
        )
        resp = client.generate(user_prompt, cfg, technique_hint=args.technique)
        print(f"[{resp.provider} | {resp.model} | {resp.latency_ms}ms | {resp.total_tokens} tokens]")
        print(resp.text)

    elif args.command == "compare":
        results = compare_techniques(
            client=client,
            task_input=args.task,
            provider=args.provider,
            model=args.model,
            temperature=args.temperature,
        )
        for r in results:
            print(f"\n=== {r.technique_name} ({r.latency_ms} ms, {r.total_tokens} tokens) ===")
            print(r.response_text)
        if args.save:
            save_comparison_report(
                task_name=args.task_name,
                task_input=args.task,
                results=results,
                observations="Executed via CLI comparison benchmark.",
                json_path=ROOT / "reports" / "comparison_results.json",
                md_path=ROOT / "reports" / "comparison_observations.md",
            )
            print("\nSaved comparison report.")

    elif args.command == "library":
        entries = load_prompt_library(ROOT / "prompts" / "prompt_library.json")
        if not args.id:
            for e in entries:
                print(f"{e.id:7s} | {e.category:16s} | {e.technique:16s} | {e.title}")
        else:
            match = next((e for e in entries if e.id == args.id), None)
            if not match:
                raise SystemExit(f"Prompt ID '{args.id}' not found.")
            cfg = LLMConfig(
                provider=args.provider,
                model=DEFAULT_MODELS[args.provider][0],
                temperature=match.recommended_temperature,
                max_tokens=match.recommended_max_tokens,
                system_instruction=match.system_instruction,
            )
            resp = client.generate(match.prompt, cfg, technique_hint=match.technique)
            print(f"=== {match.id}: {match.title} ({resp.provider}, {resp.latency_ms} ms) ===")
            print(resp.text)


if __name__ == "__main__":
    main()
