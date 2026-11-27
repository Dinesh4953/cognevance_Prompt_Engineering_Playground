"""Prompt library loader, validator, and Markdown exporter."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

REQUIRED_CATEGORIES = {"Summarization", "Translation", "Code Generation", "Q&A"}
REQUIRED_TECHNIQUES = {"zero_shot", "one_shot", "few_shot", "role_based", "chain_of_thought"}


@dataclass
class PromptEntry:
    """Single tested prompt entry in the prompt library."""

    id: str
    title: str
    category: str
    technique: str
    system_instruction: str
    prompt: str
    recommended_temperature: float
    recommended_max_tokens: int
    expected_behavior: str
    tested_observation: str


def load_prompt_library(path: str | Path) -> list[PromptEntry]:
    """Load and validate prompts from a JSON file."""
    raw = json.loads(Path(path).read_text(encoding="utf-8"))
    entries = [PromptEntry(**item) for item in raw]
    return entries


def validate_library(entries: list[PromptEntry]) -> dict[str, object]:
    """Validate that the library meets minimum size, category, and technique coverage."""
    categories = {e.category for e in entries}
    techniques = {e.technique for e in entries}
    missing_categories = sorted(REQUIRED_CATEGORIES - categories)
    missing_techniques = sorted(REQUIRED_TECHNIQUES - techniques)
    return {
        "total_prompts": len(entries),
        "meets_min_15": len(entries) >= 15,
        "categories_covered": sorted(categories),
        "missing_categories": missing_categories,
        "techniques_covered": sorted(techniques),
        "missing_techniques": missing_techniques,
        "is_valid": len(entries) >= 15 and not missing_categories and not missing_techniques,
    }


def export_library_markdown(entries: list[PromptEntry], out_path: str | Path) -> None:
    """Write a readable Markdown catalog of all tested prompts."""
    lines = [
        "# Prompt Engineering Playground - Tested Prompt Library",
        "",
        f"Total Tested Prompts: **{len(entries)}**",
        "",
    ]
    for entry in entries:
        lines.extend(
            [
                f"## {entry.id}: {entry.title}",
                f"- **Category:** {entry.category}",
                f"- **Technique:** `{entry.technique}`",
                f"- **Parameters:** `temperature={entry.recommended_temperature}`, `max_tokens={entry.recommended_max_tokens}`",
                f"- **System Instruction:** {entry.system_instruction}",
                "",
                "**Prompt:**",
                "```text",
                entry.prompt,
                "```",
                f"- **Expected Behavior:** {entry.expected_behavior}",
                f"- **Tested Observation:** {entry.tested_observation}",
                "",
            ]
        )
    Path(out_path).write_text("\n".join(lines), encoding="utf-8")
