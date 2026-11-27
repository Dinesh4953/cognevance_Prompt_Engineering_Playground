"""Side-by-side prompt technique comparison and observation logging."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path

from src.llm_client import LLMClient, LLMConfig
from src.techniques import TECHNIQUES, build_technique_prompt


@dataclass
class TechniqueResult:
    """Single technique run result for a given comparison task."""

    technique_id: str
    technique_name: str
    system_instruction: str
    prompt_used: str
    response_text: str
    provider: str
    model: str
    latency_ms: float
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    word_count: int
    is_demo: bool


def compare_techniques(
    client: LLMClient,
    task_input: str,
    technique_ids: list[str] | None = None,
    provider: str = "groq",
    model: str = "openai/gpt-oss-20b",
    temperature: float = 0.4,
    max_tokens: int = 512,
    role: str = "Senior AI Solutions Architect",
) -> list[TechniqueResult]:
    """Execute the same task across multiple prompting techniques and collect metrics."""
    selected = technique_ids or list(TECHNIQUES.keys())
    results: list[TechniqueResult] = []

    for tech_id in selected:
        sys_msg, user_prompt = build_technique_prompt(
            technique_id=tech_id,
            task_input=task_input,
            role=role,
        )
        cfg = LLMConfig(
            provider=provider,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            system_instruction=sys_msg,
        )
        resp = client.generate(user_prompt, cfg, technique_hint=tech_id)
        results.append(
            TechniqueResult(
                technique_id=tech_id,
                technique_name=TECHNIQUES[tech_id].name,
                system_instruction=sys_msg,
                prompt_used=user_prompt,
                response_text=resp.text,
                provider=resp.provider,
                model=resp.model,
                latency_ms=resp.latency_ms,
                prompt_tokens=resp.prompt_tokens,
                completion_tokens=resp.completion_tokens,
                total_tokens=resp.total_tokens,
                word_count=len(resp.text.split()),
                is_demo=resp.is_demo,
            )
        )
    return results


def save_comparison_report(
    task_name: str,
    task_input: str,
    results: list[TechniqueResult],
    observations: str,
    json_path: str | Path,
    md_path: str | Path,
) -> None:
    """Persist structured JSON and human-readable Markdown observations."""
    timestamp = datetime.now(timezone.utc).isoformat()
    payload = {
        "task_name": task_name,
        "task_input": task_input,
        "generated_at": timestamp,
        "observations": observations,
        "results": [asdict(r) for r in results],
    }

    json_file = Path(json_path)
    json_file.parent.mkdir(parents=True, exist_ok=True)
    existing: list[dict] = []
    if json_file.exists():
        try:
            loaded = json.loads(json_file.read_text(encoding="utf-8"))
            if isinstance(loaded, list):
                existing = loaded
        except json.JSONDecodeError:
            existing = []
    existing.append(payload)
    json_file.write_text(json.dumps(existing, indent=2), encoding="utf-8")

    md_lines = [
        f"## Comparison Run: {task_name}",
        f"- **Timestamp (UTC):** {timestamp}",
        f"- **Task Input:** {task_input}",
        "",
        "| Technique | Model | Latency (ms) | Total Tokens | Word Count | Demo? |",
        "|---|---|---:|---:|---:|:---:|",
    ]
    for r in results:
        md_lines.append(
            f"| {r.technique_name} | `{r.model}` | {r.latency_ms:.1f} | {r.total_tokens} | {r.word_count} | {'Yes' if r.is_demo else 'No'} |"
        )
    md_lines.extend(["", "### Recorded Observations", observations, ""])
    for r in results:
        md_lines.extend(
            [
                f"#### {r.technique_name}",
                "```text",
                r.response_text,
                "```",
                "",
            ]
        )

    md_file = Path(md_path)
    md_file.parent.mkdir(parents=True, exist_ok=True)
    if md_file.exists():
        prior = md_file.read_text(encoding="utf-8").rstrip() + "\n\n---\n\n"
    else:
        prior = "# Prompt Technique Comparison & Observations\n\n"
    md_file.write_text(prior + "\n".join(md_lines), encoding="utf-8")
