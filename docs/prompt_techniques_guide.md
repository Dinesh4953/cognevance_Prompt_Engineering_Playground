# Core Prompting Techniques Guide

This guide documents the five core prompting strategies explored in the **Prompt Engineering Playground**.

## 1. Zero-Shot Prompting
- **Definition:** Asking the model to perform a task directly with no prior examples.
- **Strengths:** Minimal token overhead, fast iteration, works well for common tasks (summarization, standard Q&A, simple code).
- **Weaknesses:** Less control over output formatting, edge-case handling, or domain-specific terminology.
- **Best Temperature:** `0.1 - 0.3` for factual/deterministic tasks; `0.6 - 0.8` for brainstorming.

## 2. One-Shot Prompting
- **Definition:** Supplying **one** input-output exemplar before the real task.
- **Strengths:** Anchors exact formatting (JSON keys, bullet prefixes, tone) with minimal extra tokens.
- **Weaknesses:** A single example may bias the model toward one pattern if the target input differs structurally.

## 3. Few-Shot Prompting
- **Definition:** Supplying **2 to 5** representative input-output examples covering diverse labels or edge cases.
- **Strengths:** Dramatically improves classification consistency, schema adherence, and domain glossary compliance without fine-tuning.
- **Weaknesses:** Higher prompt token cost; poorly chosen examples can introduce label bias.

## 4. Role-Based Prompting
- **Definition:** Assigning an explicit persona, expertise level, and audience via `system_instruction` and prompt framing.
- **Strengths:** Aligns vocabulary, depth, risk awareness, and communication style (e.g., *Security Auditor* vs *CS Professor*).
- **Weaknesses:** Persona alone does not enforce strict formatting unless paired with constraints or examples.

## 5. Chain-of-Thought (CoT) Prompting
- **Definition:** Instructing the model to decompose its reasoning step-by-step before outputting the final answer.
- **Strengths:** Reduces arithmetic, logic, multi-hop reasoning, and algorithmic edge-case errors.
- **Weaknesses:** Increases completion token count and latency; best reserved for reasoning-heavy tasks.
