"""Core prompting techniques builder and metadata."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class TechniqueSpec:
    """Definition and formatting helper for a core prompting technique."""

    id: str
    name: str
    description: str
    when_to_use: str


TECHNIQUES: dict[str, TechniqueSpec] = {
    "zero_shot": TechniqueSpec(
        id="zero_shot",
        name="Zero-Shot Prompting",
        description="Directly instructs the model without providing any input-output examples.",
        when_to_use="Simple classification, general Q&A, quick drafting, or well-known tasks.",
    ),
    "one_shot": TechniqueSpec(
        id="one_shot",
        name="One-Shot Prompting",
        description="Provides a single worked example to anchor format, tone, and granularity.",
        when_to_use="When output structure matters (e.g., bullet format, JSON keys, tone).",
    ),
    "few_shot": TechniqueSpec(
        id="few_shot",
        name="Few-Shot Prompting",
        description="Provides 2-5 input-output examples demonstrating patterns and edge cases.",
        when_to_use="Nuanced classification, extraction, translation style, or domain mapping.",
    ),
    "role_based": TechniqueSpec(
        id="role_based",
        name="Role-Based Prompting",
        description="Assigns an explicit domain persona, audience, and quality standard.",
        when_to_use="Code reviews, executive summaries, tutoring, and expert consultations.",
    ),
    "chain_of_thought": TechniqueSpec(
        id="chain_of_thought",
        name="Chain-of-Thought (CoT) Prompting",
        description="Asks the model to reason step-by-step before stating the final answer.",
        when_to_use="Multi-step logic, debugging, math, architecture trade-offs, root-cause analysis.",
    ),
}


def build_technique_prompt(
    technique_id: str,
    task_input: str,
    role: str = "Senior AI & Software Engineer",
    one_shot_example: tuple[str, str] | None = None,
    few_shot_examples: list[tuple[str, str]] | None = None,
) -> tuple[str, str]:
    """Return `(system_instruction, user_prompt)` tailored to the chosen technique."""
    clean_task = task_input.strip()

    if technique_id == "zero_shot":
        return (
            "You are a helpful AI assistant. Provide a clear, direct response.",
            clean_task,
        )

    if technique_id == "one_shot":
        ex_in, ex_out = one_shot_example or (
            "Summarize: Remote work reduces commute time and expands hiring reach, though teams must invest in async documentation.",
            "- Core Benefit: Eliminates commute and widens talent pool.\n- Key Requirement: Strong async documentation.",
        )
        prompt = (
            "Follow the exact style and conciseness shown in the example below.\n\n"
            f"Example Input:\n{ex_in}\n\n"
            f"Example Output:\n{ex_out}\n\n"
            f"Now complete this task:\nInput:\n{clean_task}\n\nOutput:"
        )
        return ("You follow demonstrated formatting and style patterns precisely.", prompt)

    if technique_id == "few_shot":
        examples = few_shot_examples or [
            (
                "Task: Classify sentiment -> 'The deployment pipeline broke twice today.'",
                "Label: Negative | Reason: Repeated infrastructure failures.",
            ),
            (
                "Task: Classify sentiment -> 'Latency dropped by 42% after caching.'",
                "Label: Positive | Reason: Measurable performance improvement.",
            ),
            (
                "Task: Classify sentiment -> 'The release notes were published at 9 AM.'",
                "Label: Neutral | Reason: Factual status update without sentiment.",
            ),
        ]
        blocks = "\n\n".join(
            f"Example {idx + 1}:\nInput: {inp}\nOutput: {out}"
            for idx, (inp, out) in enumerate(examples)
        )
        prompt = (
            "Study the examples below and apply the same structure, depth, and reasoning pattern.\n\n"
            f"{blocks}\n\n"
            f"Target Task:\nInput: {clean_task}\nOutput:"
        )
        return ("You are a pattern-consistent assistant matching provided few-shot exemplars.", prompt)

    if technique_id == "role_based":
        sys_msg = (
            f"You are a {role} with 10+ years of production experience. "
            "Write with precision, highlight assumptions, edge cases, and actionable next steps."
        )
        prompt = (
            f"Acting in your capacity as {role}, address the following request with "
            f"industry-grade clarity:\n\n{clean_task}"
        )
        return (sys_msg, prompt)

    if technique_id == "chain_of_thought":
        sys_msg = (
            "You are an analytical problem solver. Always decompose the problem step-by-step "
            "before presenting a concise final conclusion."
        )
        prompt = (
            f"Solve the task below by thinking step-by-step:\n"
            "1. Clarify the goal and constraints.\n"
            "2. Analyze key factors or intermediate steps.\n"
            "3. Verify for edge cases or errors.\n"
            "4. Provide a clear **Final Answer**.\n\n"
            f"Task:\n{clean_task}"
        )
        return (sys_msg, prompt)

    raise ValueError(f"Unknown technique_id: {technique_id}")
