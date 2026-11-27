"""Automated test suite for Prompt Engineering Playground."""

from __future__ import annotations

from pathlib import Path

from src.comparator import compare_techniques, save_comparison_report
from src.llm_client import LLMClient, LLMConfig
from src.prompt_library import (
    export_library_markdown,
    load_prompt_library,
    validate_library,
)
from src.techniques import TECHNIQUES, build_technique_prompt

ROOT = Path(__file__).resolve().parent.parent


def test_prompt_library_has_at_least_15_prompts_and_all_categories():
    entries = load_prompt_library(ROOT / "prompts" / "prompt_library.json")
    stats = validate_library(entries)
    assert stats["total_prompts"] >= 15
    assert stats["missing_categories"] == []
    assert stats["missing_techniques"] == []
    assert stats["is_valid"] is True


def test_all_five_techniques_build_valid_prompts():
    for tech_id in TECHNIQUES:
        sys_msg, user_prompt = build_technique_prompt(
            tech_id,
            "Explain idempotency in REST APIs.",
            role="Backend Architect",
        )
        assert isinstance(sys_msg, str) and len(sys_msg) > 10
        assert isinstance(user_prompt, str) and "idempotency" in user_prompt


def test_demo_client_returns_valid_metrics():
    client = LLMClient()
    cfg = LLMConfig(provider="demo", model="demo-simulator-v1", temperature=0.3, max_tokens=200)
    resp = client.generate("Write a python function to sort numbers", cfg)
    assert resp.is_demo is True
    assert resp.total_tokens > 0
    assert resp.latency_ms >= 0
    assert "def " in resp.text


def test_compare_techniques_and_save_report(tmp_path: Path):
    client = LLMClient()
    results = compare_techniques(
        client=client,
        task_input="Compare REST vs GraphQL for mobile apps.",
        provider="demo",
        model="demo-simulator-v1",
    )
    assert len(results) == 5
    json_out = tmp_path / "comp.json"
    md_out = tmp_path / "comp.md"
    save_comparison_report(
        task_name="REST vs GraphQL",
        task_input="Compare REST vs GraphQL for mobile apps.",
        results=results,
        observations="CoT provides explicit trade-off reasoning.",
        json_path=json_out,
        md_path=md_out,
    )
    assert json_out.exists()
    assert md_out.exists()
    assert "REST vs GraphQL" in md_out.read_text(encoding="utf-8")


def test_export_library_markdown(tmp_path: Path):
    entries = load_prompt_library(ROOT / "prompts" / "prompt_library.json")
    out_md = tmp_path / "lib.md"
    export_library_markdown(entries, out_md)
    text = out_md.read_text(encoding="utf-8")
    assert "SUM-01" in text
    assert "QA-05" in text
