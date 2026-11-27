"""Streamlit Web Application: Prompt Engineering Playground."""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import streamlit as st

from src.comparator import compare_techniques, save_comparison_report
from src.llm_client import DEFAULT_MODELS, LLMClient, LLMConfig
from src.prompt_library import (
    export_library_markdown,
    load_prompt_library,
    validate_library,
)
from src.techniques import TECHNIQUES, build_technique_prompt

ROOT = Path(__file__).parent
LIBRARY_PATH = ROOT / "prompts" / "prompt_library.json"
LIBRARY_MD_PATH = ROOT / "prompts" / "prompt_library.md"
REPORT_JSON_PATH = ROOT / "reports" / "comparison_results.json"
REPORT_MD_PATH = ROOT / "reports" / "comparison_observations.md"

st.set_page_config(
    page_title="Cognevance | Prompt Engineering Playground",
    page_icon="🧪",
    layout="wide",
)

st.title("🧪 Prompt Engineering Playground")
st.caption(
    "Experiment with Zero-Shot, One-Shot, Few-Shot, Role-Based, and Chain-of-Thought prompting, "
    "tune generation parameters, test 20+ curated prompts, and compare outputs side-by-side."
)

# Sidebar configuration
with st.sidebar:
    st.header("⚙️ Model & Parameter Controls")

    available_default = "groq" if os.getenv("GROQ_API_KEY") else (
        "gemini" if os.getenv("GEMINI_API_KEY") else (
            "openai" if os.getenv("OPENAI_API_KEY") else "demo"
        )
    )
    providers = ["groq", "gemini", "openai", "demo"]
    provider = st.selectbox(
        "LLM Provider",
        providers,
        index=providers.index(available_default),
        help="Uses environment variables by default, or enter an optional session key below.",
    )
    model = st.selectbox("Model", DEFAULT_MODELS[provider])
    session_api_key = st.text_input(
        "Optional Session API Key",
        type="password",
        placeholder="Uses .env / env var if left blank",
    )

    st.divider()
    temperature = st.slider("Temperature", min_value=0.0, max_value=1.5, value=0.4, step=0.05)
    max_tokens = st.slider("Max Tokens", min_value=64, max_value=2048, value=512, step=32)
    top_p = st.slider("Top-P", min_value=0.1, max_value=1.0, value=0.95, step=0.05)
    system_instruction = st.text_area(
        "System Instructions",
        value="You are a precise, helpful AI engineering assistant.",
        height=100,
    )

    st.divider()
    entries = load_prompt_library(LIBRARY_PATH)
    lib_stats = validate_library(entries)
    st.metric("Tested Prompt Library", f"{lib_stats['total_prompts']} prompts")
    st.caption(
        f"Categories: {', '.join(lib_stats['categories_covered'])}"
    )

client = LLMClient(api_key=session_api_key.strip() or None)

tab_studio, tab_compare, tab_library, tab_learn = st.tabs(
    [
        "1. Prompt Studio",
        "2. Technique Comparator",
        "3. Prompt Library (20 Tested)",
        "4. Techniques & Observations",
    ]
)

with tab_studio:
    st.subheader("Single Prompt Experimentation")
    col_left, col_right = st.columns([1.2, 1])

    with col_left:
        technique_choice = st.selectbox(
            "Apply Prompting Technique Wrapper",
            ["custom_raw"] + list(TECHNIQUES.keys()),
            format_func=lambda k: "Raw Custom Prompt (No Wrapper)" if k == "custom_raw" else TECHNIQUES[k].name,
        )
        role_input = st.text_input(
            "Role (used for Role-Based prompting)",
            value="Senior AI Solutions Architect",
            disabled=(technique_choice != "role_based"),
        )
        user_prompt = st.text_area(
            "Enter Your Prompt / Task",
            height=210,
            value=(
                "Explain the trade-offs between semantic vector search and BM25 lexical search "
                "in 3 concise bullet points."
            ),
        )
        run_studio = st.button("🚀 Run Prompt", type="primary", use_container_width=True)

    with col_right:
        st.markdown("**Effective Prompt Preview & Response**")
        if run_studio and user_prompt.strip():
            if technique_choice == "custom_raw":
                eff_sys, eff_prompt = system_instruction, user_prompt
                hint = ""
            else:
                eff_sys, eff_prompt = build_technique_prompt(
                    technique_choice,
                    user_prompt,
                    role=role_input,
                )
                hint = technique_choice

            cfg = LLMConfig(
                provider=provider,
                model=model,
                temperature=temperature,
                max_tokens=max_tokens,
                top_p=top_p,
                system_instruction=eff_sys,
            )
            with st.spinner(f"Calling {provider}/{model}..."):
                resp = client.generate(eff_prompt, cfg, technique_hint=hint)

            if resp.error:
                st.warning(f"API fallback triggered ({resp.error}). Showing demo output.")

            m1, m2, m3 = st.columns(3)
            m1.metric("Latency", f"{resp.latency_ms:.0f} ms")
            m2.metric("Total Tokens", resp.total_tokens)
            m3.metric("Provider", resp.provider)

            with st.expander("Inspect Final Sent Prompt", expanded=False):
                st.code(f"[SYSTEM]\n{eff_sys}\n\n[USER]\n{eff_prompt}", language="text")
            st.markdown("### Model Response")
            st.markdown(resp.text)
        else:
            st.info("Adjust parameters on the left and click **Run Prompt** to inspect the response.")

with tab_compare:
    st.subheader("Side-by-Side Prompt Style Comparator")
    task_name = st.text_input("Experiment Name", value="API Rate-Limit Root Cause & Mitigation")
    comp_task = st.text_area(
        "Shared Task Input (Evaluated Across Selected Techniques)",
        height=120,
        value=(
            "Our public REST API experiences 429 bursts every Monday at 09:00 UTC when batch "
            "enterprise sync jobs start. Suggest a practical mitigation strategy."
        ),
    )
    selected_techs = st.multiselect(
        "Techniques to Compare",
        list(TECHNIQUES.keys()),
        default=list(TECHNIQUES.keys()),
        format_func=lambda k: TECHNIQUES[k].name,
    )
    comp_role = st.text_input("Persona for Role-Based", value="Staff Distributed Systems Engineer")
    run_comp = st.button("⚡ Compare All Selected Techniques", type="primary")

    if run_comp and comp_task.strip() and selected_techs:
        with st.spinner("Running comparison across techniques..."):
            results = compare_techniques(
                client=client,
                task_input=comp_task,
                technique_ids=selected_techs,
                provider=provider,
                model=model,
                temperature=temperature,
                max_tokens=max_tokens,
                role=comp_role,
            )
        st.session_state["last_comparison"] = {
            "task_name": task_name,
            "task_input": comp_task,
            "results": results,
        }

    if "last_comparison" in st.session_state:
        comp_data = st.session_state["last_comparison"]
        results = comp_data["results"]

        df = pd.DataFrame(
            [
                {
                    "Technique": r.technique_name,
                    "Latency (ms)": r.latency_ms,
                    "Prompt Tokens": r.prompt_tokens,
                    "Completion Tokens": r.completion_tokens,
                    "Total Tokens": r.total_tokens,
                    "Word Count": r.word_count,
                }
                for r in results
            ]
        )
        st.dataframe(df, use_container_width=True, hide_index=True)

        cols = st.columns(len(results))
        for col, res in zip(cols, results):
            with col:
                st.markdown(f"**{res.technique_name}**")
                st.caption(f"{res.latency_ms:.0f} ms | {res.total_tokens} tokens | {res.word_count} words")
                st.markdown(res.response_text)

        st.divider()
        obs_note = st.text_area(
            "Record Your Observations",
            value=(
                "Zero-shot gave a fast baseline; Role-Based added production specifics (jitter, "
                "token bucket, queue smoothing); Chain-of-Thought explicitly reasoned through burst math."
            ),
            height=90,
        )
        if st.button("💾 Save Comparison & Observations to Reports"):
            save_comparison_report(
                task_name=comp_data["task_name"],
                task_input=comp_data["task_input"],
                results=results,
                observations=obs_note,
                json_path=REPORT_JSON_PATH,
                md_path=REPORT_MD_PATH,
            )
            st.success("Saved to `reports/comparison_results.json` and `reports/comparison_observations.md`.")

with tab_library:
    st.subheader("Tested Prompt Library (Summarization, Translation, Code Generation, Q&A)")
    f_col1, f_col2 = st.columns(2)
    with f_col1:
        cat_filter = st.selectbox(
            "Filter by Category",
            ["All", "Summarization", "Translation", "Code Generation", "Q&A"],
        )
    with f_col2:
        tech_filter = st.selectbox(
            "Filter by Technique",
            ["All"] + list(TECHNIQUES.keys()),
            format_func=lambda k: "All" if k == "All" else TECHNIQUES[k].name,
        )

    filtered = [
        e
        for e in entries
        if (cat_filter == "All" or e.category == cat_filter)
        and (tech_filter == "All" or e.technique == tech_filter)
    ]
    st.write(f"Showing **{len(filtered)}** of **{len(entries)}** tested prompts.")

    for entry in filtered:
        with st.expander(f"[{entry.id}] {entry.title} — {entry.category} ({entry.technique})"):
            st.markdown(f"**System Instruction:** `{entry.system_instruction}`")
            st.markdown(
                f"**Recommended Params:** `temperature={entry.recommended_temperature}`, "
                f"`max_tokens={entry.recommended_max_tokens}`"
            )
            st.code(entry.prompt, language="text")
            st.markdown(f"**Expected Behavior:** {entry.expected_behavior}")
            st.markdown(f"**Tested Observation:** {entry.tested_observation}")

            if st.button(f"▶ Execute {entry.id}", key=f"run_{entry.id}"):
                cfg = LLMConfig(
                    provider=provider,
                    model=model,
                    temperature=entry.recommended_temperature,
                    max_tokens=entry.recommended_max_tokens,
                    top_p=top_p,
                    system_instruction=entry.system_instruction,
                )
                out = client.generate(entry.prompt, cfg, technique_hint=entry.technique)
                st.success(f"Completed in {out.latency_ms:.0f} ms ({out.total_tokens} tokens, {out.provider})")
                st.markdown(out.text)

    if st.button("📄 Regenerate prompts/prompt_library.md"):
        export_library_markdown(entries, LIBRARY_MD_PATH)
        st.success("Updated `prompts/prompt_library.md`.")

with tab_learn:
    st.subheader("Core Prompting Techniques Reference")
    for spec in TECHNIQUES.values():
        with st.container(border=True):
            st.markdown(f"### {spec.name}")
            st.write(spec.description)
            st.caption(f"**When to use:** {spec.when_to_use}")

    st.subheader("Recorded Comparison Observations Report")
    if REPORT_MD_PATH.exists():
        st.markdown(REPORT_MD_PATH.read_text(encoding="utf-8"))
    else:
        st.info("No saved comparison report yet. Run a comparison in Tab 2 or run `scripts/run_comparison.py`.")
