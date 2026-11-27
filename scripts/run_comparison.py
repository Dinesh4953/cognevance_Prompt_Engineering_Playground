"""Run standardized multi-technique comparisons and export Markdown/JSON observations."""

from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.comparator import compare_techniques, save_comparison_report
from src.llm_client import DEFAULT_MODELS, LLMClient
from src.prompt_library import export_library_markdown, load_prompt_library


def main() -> None:
    provider = "groq" if os.getenv("GROQ_API_KEY") else (
        "gemini" if os.getenv("GEMINI_API_KEY") else "demo"
    )
    model = DEFAULT_MODELS[provider][0]
    client = LLMClient()

    # Export prompt library Markdown
    entries = load_prompt_library(ROOT / "prompts" / "prompt_library.json")
    export_library_markdown(entries, ROOT / "prompts" / "prompt_library.md")

    report_json = ROOT / "reports" / "comparison_results.json"
    report_md = ROOT / "reports" / "comparison_observations.md"
    if report_json.exists():
        report_json.unlink()
    if report_md.exists():
        report_md.unlink()

    benchmarks = [
        (
            "Task 1: Incident Mitigation (Engineering Q&A)",
            "Our payment webhook consumer drops 3% of events during traffic spikes. Suggest a resilient fix.",
            (
                "- **Zero-Shot** gives a direct checklist (retries + dead-letter queue) with lowest token cost.\n"
                "- **One-Shot** locks output into concise problem/action bullets.\n"
                "- **Few-Shot** aligns triage format consistently when structured labels are desired.\n"
                "- **Role-Based** adds production operational details (idempotency keys, exponential backoff with jitter, backpressure).\n"
                "- **Chain-of-Thought** diagnoses why drops happen first (sync blocking / timeout) before recommending decoupled queuing."
            ),
        ),
        (
            "Task 2: Technical Concept Synthesis (Summarization)",
            "Summarize why RAG reduces hallucinations compared to standalone LLMs in under 60 words.",
            (
                "- **Zero-Shot** produces a readable paragraph, occasionally exceeding strict brevity.\n"
                "- **One-Shot** closely mirrors the target length and bullet rhythm.\n"
                "- **Role-Based** sharpens precision around grounding, citation traceability, and stale-cutoff mitigation.\n"
                "- **Chain-of-Thought** uses more completion tokens to reason through parametric vs non-parametric memory before summarizing."
            ),
        ),
    ]

    for name, task_input, obs in benchmarks:
        results = compare_techniques(
            client=client,
            task_input=task_input,
            provider=provider,
            model=model,
            temperature=0.3,
            max_tokens=2048,
        )
        save_comparison_report(
            task_name=name,
            task_input=task_input,
            results=results,
            observations=obs,
            json_path=report_json,
            md_path=report_md,
        )
        print(f"Completed '{name}' via {provider}/{model} (demo={results[0].is_demo})")


if __name__ == "__main__":
    main()
