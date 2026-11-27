# Prompt Engineering Playground

An interactive multi-provider **Prompt Engineering Playground** built with Python and Streamlit (plus a CLI interface) to experiment with core prompting techniques, tune LLM generation parameters, explore a tested 20-prompt library, and benchmark prompt styles side-by-side.

## Features
- **Single Prompt Studio**: Interactive workspace with live **Temperature**, **Max Tokens**, **Top-P**, and **System Instructions** controls plus token/latency telemetry.
- **5 Core Prompting Techniques**: Built-in prompt wrappers and educational guides for **Zero-Shot**, **One-Shot**, **Few-Shot**, **Role-Based**, and **Chain-of-Thought (CoT)** prompting.
- **Side-by-Side Technique Comparator**: Run the exact same task across all 5 prompting styles, compare latency, token count, and response quality side-by-side, and save observations to Markdown and JSON.
- **Tested Prompt Library (20 Prompts)**: Curated, tested prompts in [`prompts/prompt_library.json`](prompts/prompt_library.json) and [`prompts/prompt_library.md`](prompts/prompt_library.md) covering **Summarization**, **Translation**, **Code Generation**, and **Q&A**.
- **Multi-Provider Support + Safe Fallback**: Supports **Groq**, **Google Gemini**, **OpenAI-compatible** APIs via environment variables, plus an offline **Demo Simulator** fallback when no API key is provided.
- **CLI Support**: Run single prompts, library items, or 5-technique comparisons directly from [`cli.py`](cli.py).

## Technologies & Models Used
- **Language & UI**: Python 3.12, Streamlit, Pandas
- **LLM APIs**: Groq (`openai/gpt-oss-20b`, `openai/gpt-oss-120b`, `qwen/qwen3.8-27b`), Google Gemini (`gemini-2.0-flash`), OpenAI-compatible (`gpt-4o-mini`)
- **Testing**: `pytest`

## Prompting Techniques Applied
1. **Zero-Shot**: Direct task specification without examples.
2. **One-Shot**: Single input-output exemplar to anchor format and tone.
3. **Few-Shot**: Multiple exemplars for consistent classification, extraction, SQL, and glossary mapping.
4. **Role-Based**: Domain persona injection in `system_instruction` (e.g., Security Auditor, Chief of Staff, Professor).
5. **Chain-of-Thought (CoT)**: Explicit step-by-step reasoning before final synthesis.

See [`docs/prompt_techniques_guide.md`](docs/prompt_techniques_guide.md) and [`reports/comparison_observations.md`](reports/comparison_observations.md) for detailed findings.

## Workflow
```text
User Input + Parameters (Temperature, Max Tokens, Top-P, System Instruction)
        │
        ▼
Technique Wrapper (Zero-Shot / One-Shot / Few-Shot / Role-Based / CoT)
        │
        ▼
Unified LLMClient (Groq / Gemini / OpenAI / Demo Fallback)
        │
        ▼
Response + Latency & Token Telemetry ──► Side-by-Side Observation Logger
```

## Project Structure
```text
cognevance_prompt_engineering_playground/
├── app.py                          # Streamlit web application
├── cli.py                          # Python CLI runner
├── prompts/
│   ├── prompt_library.json         # 20 tested prompts across 4 categories
│   └── prompt_library.md           # Human-readable prompt catalog
├── src/
│   ├── llm_client.py               # Multi-provider LLM client & telemetry
│   ├── techniques.py               # 5 core prompting technique builders
│   ├── prompt_library.py           # Library loader, validator, MD exporter
│   └── comparator.py               # Multi-technique comparator & logger
├── scripts/
│   └── run_comparison.py           # Automated comparison benchmark script
├── reports/
│   ├── comparison_observations.md  # Recorded observations & outputs
│   └── comparison_results.json     # Structured benchmark results
├── docs/
│   └── prompt_techniques_guide.md  # Core prompting reference guide
├── screenshots/                    # UI screenshots
├── tests/
│   └── test_playground.py          # Automated pytest suite
├── .env.example                    # Safe environment variable template
└── requirements.txt
```

## Setup & Running Locally
```bash
pip install -r requirements.txt
cp .env.example .env   # Add your GROQ_API_KEY, GEMINI_API_KEY, or OPENAI_API_KEY
streamlit run app.py
```

Run tests and benchmark script:
```bash
pytest tests -v
python scripts/run_comparison.py
python cli.py library
```

## Deployment
- **Streamlit Community Cloud**: Connect the GitHub repo, set `app.py` as main file, and add `GROQ_API_KEY` (or `GEMINI_API_KEY`) in App Secrets.
- **Hugging Face Spaces / Render**: Deploy using `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`.
- **Responsible AI**: No API keys or secrets are committed; `.env` is ignored via `.gitignore`.
