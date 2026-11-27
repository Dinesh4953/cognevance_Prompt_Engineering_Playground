# Prompt Engineering Playground - Tested Prompt Library

Total Tested Prompts: **20**

## SUM-01: Executive Incident Report Summary
- **Category:** Summarization
- **Technique:** `zero_shot`
- **Parameters:** `temperature=0.2`, `max_tokens=220`
- **System Instruction:** You are an engineering communications specialist. Produce concise, factual summaries.

**Prompt:**
```text
Summarize the following incident postmortem in exactly 3 bullet points covering Root Cause, Customer Impact, and Remediation:

On May 14 at 08:12 UTC, an automated schema migration locked the primary orders table for 18 minutes during peak traffic. Checkout API error rates spiked to 14.3% affecting approximately 4,200 transactions. Engineers rolled back the migration script at 08:30 UTC and instituted a mandatory staging lock-timeout check in CI.
```
- **Expected Behavior:** Outputs 3 crisp bullets with exact numbers (18 minutes, 14.3%, 4,200 transactions).
- **Tested Observation:** Zero-shot at T=0.2 preserves all numeric facts and respects the 3-bullet constraint cleanly.

## SUM-02: One-Shot Release Note Condenser
- **Category:** Summarization
- **Technique:** `one_shot`
- **Parameters:** `temperature=0.2`, `max_tokens=180`
- **System Instruction:** Match the exact single-line changelog summary style from the example.

**Prompt:**
```text
Example Input:
We upgraded Redis to 7.2, fixed a memory leak in the session worker, and added retry backoff for webhook delivery.
Example Output:
- **Summary:** Stability & infra upgrade (Redis 7.2, worker memory-leak fix, webhook backoff).

Now summarize:
Input:
Version 2.4 introduces dark mode across all dashboards, cuts PDF export time by 45%, and resolves a timezone offset bug in weekly CSV reports.
Output:
```
- **Expected Behavior:** Produces a single bolded Summary bullet matching the example pattern.
- **Tested Observation:** One-shot example enforces identical markdown prefix and concise parenthetical grouping.

## SUM-03: Few-Shot Customer Feedback Digest
- **Category:** Summarization
- **Technique:** `few_shot`
- **Parameters:** `temperature=0.2`, `max_tokens=180`
- **System Instruction:** Extract structured Actionable Theme + Sentiment summaries from user reviews.

**Prompt:**
```text
Example 1:
Review: 'The mobile app crashes whenever I upload a 10MB PDF, though search is super fast.'
Digest: Theme: File Upload Stability | Sentiment: Mixed | Summary: Fast search praised; large PDF upload crashes need fixing.

Example 2:
Review: 'Billing invoices are finally easy to download. Love the new layout!'
Digest: Theme: Billing UX | Sentiment: Positive | Summary: Users praise the redesigned invoice download workflow.

Target:
Review: 'Onboarding took 3 minutes and SSO worked immediately, but dark mode text contrast on tables is hard to read.'
Digest:
```
- **Expected Behavior:** Returns single-line Pipe-delimited Theme, Sentiment, and Summary.
- **Tested Observation:** Few-shot prevents verbose prose and reliably emits the 3-field pipe format.

## SUM-04: Role-Based Board Meeting Brief
- **Category:** Summarization
- **Technique:** `role_based`
- **Parameters:** `temperature=0.3`, `max_tokens=280`
- **System Instruction:** You are a Chief of Staff preparing a 60-second executive brief for non-technical board members.

**Prompt:**
```text
Distill these Q2 engineering metrics into a board-ready brief highlighting business risk and ROI:
- Cloud spend decreased 19% ($42k/month saved) via Spot instances.
- Mean Time to Recovery improved from 54 min to 19 min.
- Legacy billing monolith still causes 2 deployment freezes per month.
```
- **Expected Behavior:** Translates technical metrics into financial savings, reliability gains, and strategic risk.
- **Tested Observation:** Role-based framing shifts vocabulary from infrastructure jargon to ROI and operational risk.

## SUM-05: Chain-of-Thought Research Abstract Synthesis
- **Category:** Summarization
- **Technique:** `chain_of_thought`
- **Parameters:** `temperature=0.3`, `max_tokens=320`
- **System Instruction:** Analyze technical claims step-by-step before producing a final abstract summary.

**Prompt:**
```text
Read the findings below, identify (1) core hypothesis, (2) empirical evidence, and (3) limitations step-by-step, then write a 2-sentence Final Summary:

'In a 12-week study of 180 developers, AI pair-programming reduced boilerplate coding time by 31% on greenfield microservices. However, PR review time rose by 12% on complex legacy modules due to subtle edge-case bugs. Authors noted results may not generalize to embedded C++ teams.'
```
- **Expected Behavior:** Separates explicit reasoning steps before delivering an accurate, nuanced 2-sentence summary.
- **Tested Observation:** CoT catches the legacy-module caveat and sample limitation rather than over-claiming a flat 31% speedup.

## TRN-01: Zero-Shot Technical Documentation Translation (EN -> ES)
- **Category:** Translation
- **Technique:** `zero_shot`
- **Parameters:** `temperature=0.1`, `max_tokens=200`
- **System Instruction:** You are a professional technical translator. Preserve code identifiers and markdown formatting verbatim.

**Prompt:**
```text
Translate the following API documentation snippet into natural Spanish while keeping `rate_limit`, `429`, and `Retry-After` untranslated:

'If your client exceeds the `rate_limit` threshold, the API returns HTTP `429` Too Many Requests along with a `Retry-After` header specifying wait seconds.'
```
- **Expected Behavior:** Accurate Spanish translation with backticked API tokens intact.
- **Tested Observation:** Low temperature (0.1) ensures literal technical accuracy without altering code tokens.

## TRN-02: One-Shot Localization with Tone Preservation (EN -> FR)
- **Category:** Translation
- **Technique:** `one_shot`
- **Parameters:** `temperature=0.3`, `max_tokens=160`
- **System Instruction:** Localize SaaS UI microcopy into warm, concise French matching the example register.

**Prompt:**
```text
Example:
EN: 'Heads up! Your trial ends in 3 days — upgrade anytime to keep your workspaces.'
FR: 'Petit rappel : votre essai se termine dans 3 jours. Passez à la version supérieure à tout moment pour conserver vos espaces.'

Now localize:
EN: 'Nice work! Your report is ready to share with your team.'
FR:
```
- **Expected Behavior:** Uses natural idiomatic French ('vous' form) matching the SaaS tone.
- **Tested Observation:** One-shot anchors the formal 'vous' register and friendly punctuation.

## TRN-03: Few-Shot Domain Glossary Translation (EN -> DE)
- **Category:** Translation
- **Technique:** `few_shot`
- **Parameters:** `temperature=0.1`, `max_tokens=150`
- **System Instruction:** Translate fintech UI strings into German using the established glossary mappings.

**Prompt:**
```text
Glossary Examples:
EN: 'Pending settlement' -> DE: 'Ausstehende Abrechnung'
EN: 'Insufficient margin' -> DE: 'Unzureichende Sicherheitsleistung'
EN: 'Recurring transfer scheduled' -> DE: 'Dauerauftrag eingerichtet'

Translate:
EN: 'Your recurring transfer failed due to insufficient margin.' -> DE:
```
- **Expected Behavior:** Reuses 'Dauerauftrag' and 'unzureichende Sicherheitsleistung' consistently.
- **Tested Observation:** Few-shot glossary prevents generic literal translation of financial terms.

## TRN-04: Role-Based Legal & Compliance Clause Translation (EN -> PT)
- **Category:** Translation
- **Technique:** `role_based`
- **Parameters:** `temperature=0.2`, `max_tokens=220`
- **System Instruction:** You are a certified legal translator specializing in GDPR and SaaS privacy policies in Brazilian Portuguese.

**Prompt:**
```text
Translate this privacy notice clause into formal Brazilian Portuguese legal prose:

'We retain audit logs for a maximum of 90 days solely for security monitoring and regulatory compliance, after which records are irreversibly anonymized.'
```
- **Expected Behavior:** Uses formal LGPD-aligned Brazilian Portuguese legal terminology.
- **Tested Observation:** Role-based prompt produces formal register ('registros de auditoria', 'anonimizados de forma irreversível').

## TRN-05: Chain-of-Thought Idiom-Aware Translation (EN -> JA)
- **Category:** Translation
- **Technique:** `chain_of_thought`
- **Parameters:** `temperature=0.3`, `max_tokens=300`
- **System Instruction:** Analyze idioms and cultural register step-by-step before outputting the final Japanese translation.

**Prompt:**
```text
Translate the English sentence into polite business Japanese (Keigo). First explain the idiom meaning, choose an equivalent business expression, and then provide the Final Japanese Translation:

'Let us not reinvent the wheel; we can ship faster by adopting an existing open-source auth library.'
```
- **Expected Behavior:** Explains 'reinvent the wheel' and maps it cleanly to natural Japanese business phrasing.
- **Tested Observation:** CoT avoids awkward literal '車輪を再発明' phrasing when inappropriate or frames it cleanly in Keigo.

## COD-01: Zero-Shot Python Data Validator
- **Category:** Code Generation
- **Technique:** `zero_shot`
- **Parameters:** `temperature=0.1`, `max_tokens=280`
- **System Instruction:** You are a Python backend developer. Write clean, typed Python 3.12 code with docstrings.

**Prompt:**
```text
Write a Python function `normalize_emails(emails: list[str]) -> list[str]` that strips whitespace, lowercases valid email strings containing '@' and '.', deduplicates while preserving order, and ignores invalid entries.
```
- **Expected Behavior:** Outputs typed Python function preserving insertion order via dict/set.
- **Tested Observation:** Zero-shot at T=0.1 produces clean, deterministic Python without extraneous boilerplate.

## COD-02: One-Shot Pytest Unit Test Generator
- **Category:** Code Generation
- **Technique:** `one_shot`
- **Parameters:** `temperature=0.1`, `max_tokens=260`
- **System Instruction:** Follow the exact pytest naming, AAA pattern, and assertion style shown in the example.

**Prompt:**
```text
Example:
Function: `def clamp(x: int, lo: int, hi: int) -> int: return max(lo, min(x, hi))`
Test:
```python
def test_clamp_bounds():
    # Arrange / Act / Assert
    assert clamp(5, 0, 10) == 5
    assert clamp(-3, 0, 10) == 0
    assert clamp(42, 0, 10) == 10
```

Now write pytest tests for:
`def safe_divide(a: float, b: float) -> float | None: return None if b == 0 else round(a / b, 4)`
```
- **Expected Behavior:** Generates concise AAA pytest functions covering normal, negative, and zero-divisor cases.
- **Tested Observation:** One-shot locks in concise pytest style without unnecessary class wrappers or mocks.

## COD-03: Few-Shot Natural Language to SQL
- **Category:** Code Generation
- **Technique:** `few_shot`
- **Parameters:** `temperature=0.0`, `max_tokens=200`
- **System Instruction:** Convert English analytics questions into parameterized PostgreSQL queries.

**Prompt:**
```text
Schema: orders(id, customer_id, amount_cents, status, created_at)

Example 1:
Q: Total revenue from paid orders this month.
SQL: SELECT COALESCE(SUM(amount_cents), 0) / 100.0 AS revenue_usd FROM orders WHERE status = 'paid' AND created_at >= date_trunc('month', CURRENT_DATE);

Example 2:
Q: Top 5 customers by completed order count.
SQL: SELECT customer_id, COUNT(*) AS order_count FROM orders WHERE status = 'paid' GROUP BY customer_id ORDER BY order_count DESC LIMIT 5;

Target:
Q: Average order value in USD for refunded orders in the last 30 days.
SQL:
```
- **Expected Behavior:** Emits exact PostgreSQL query dividing cents by 100.0 and filtering status='refunded'.
- **Tested Observation:** Few-shot ensures consistent cents-to-USD conversion and PostgreSQL date interval syntax.

## COD-04: Role-Based Security Code Review & Fix
- **Category:** Code Generation
- **Technique:** `role_based`
- **Parameters:** `temperature=0.2`, `max_tokens=360`
- **System Instruction:** You are a Principal Application Security Engineer performing aOWASP Top-10 code audit.

**Prompt:**
```text
Identify the security vulnerabilities in this Flask snippet and provide a hardened replacement:
```python
@app.route('/user')
def get_user():
    uid = request.args.get('id')
    query = f"SELECT * FROM users WHERE id = {uid}"
    return jsonify(db.execute(query).fetchall())
```
```
- **Expected Behavior:** Flags SQL injection, missing input validation, and SELECT * over-exposure; provides parameterized fix.
- **Tested Observation:** Security persona surfaces both SQLi and least-privilege field selection.

## COD-05: Chain-of-Thought Algorithmic Complexity Optimization
- **Category:** Code Generation
- **Technique:** `chain_of_thought`
- **Parameters:** `temperature=0.2`, `max_tokens=350`
- **System Instruction:** Reason step-by-step about time/space complexity before writing optimized Python code.

**Prompt:**
```text
Analyze the O(n^2) bottleneck in the function below, explain the optimal data structure step-by-step, and provide an O(n) Python implementation:
```python
def has_pair_sum(nums: list[int], target: int) -> bool:
    for i in range(len(nums)):
        for j in range(i + 1, len(nums)):
            if nums[i] + nums[j] == target:
                return True
    return False
```
```
- **Expected Behavior:** Explains nested loop O(n^2) cost, hash-set complement lookup, and handles duplicate element edge case.
- **Tested Observation:** CoT explicitly verifies the `complement in seen` order so an element isn't paired with itself.

## QA-01: Zero-Shot Conceptual Q&A (RAG vs Fine-Tuning)
- **Category:** Q&A
- **Technique:** `zero_shot`
- **Parameters:** `temperature=0.3`, `max_tokens=300`
- **System Instruction:** Answer technical questions clearly using concise bullet comparisons.

**Prompt:**
```text
When should an engineering team choose Retrieval-Augmented Generation (RAG) over fine-tuning an LLM? Give 4 concrete decision criteria.
```
- **Expected Behavior:** Covers data freshness, citations/traceability, cost/latency, and behavioral vs factual adaptation.
- **Tested Observation:** Zero-shot works well for established architectural concepts when criteria count is specified.

## QA-02: One-Shot Grounded Policy Q&A
- **Category:** Q&A
- **Technique:** `one_shot`
- **Parameters:** `temperature=0.1`, `max_tokens=180`
- **System Instruction:** Answer strictly using the provided policy context and cite the exact section, following the example format.

**Prompt:**
```text
Example:
Context: [Sec 2.1] Remote employees receive a $500 home-office stipend after 30 days.
Question: When am I eligible for the home-office stipend?
Answer: You become eligible after 30 days of employment, receiving $500. (Citation: Sec 2.1)

Target:
Context: [Sec 4.3] Carryover PTO is capped at 5 days per calendar year and expires on March 31 if unused.
Question: How many PTO days can I carry over and when do they expire?
Answer:
```
- **Expected Behavior:** Outputs direct answer with inline `(Citation: Sec 4.3)` matching the one-shot template.
- **Tested Observation:** One-shot enforces citation formatting with near-zero hallucination at T=0.1.

## QA-03: Few-Shot Intent & Answer Routing Q&A
- **Category:** Q&A
- **Technique:** `few_shot`
- **Parameters:** `temperature=0.2`, `max_tokens=200`
- **System Instruction:** Classify user support questions into Department + Priority and provide a brief first-response answer.

**Prompt:**
```text
Example 1:
Q: 'I forgot my VPN MFA token after getting a new phone.'
A: Department: IT Security | Priority: High | Response: Contact IT Helpdesk with employee ID to reset your MFA enrollment.

Example 2:
Q: 'Where do I download my W-2 tax form?'
A: Department: HR & Payroll | Priority: Low | Response: Log into the Payroll Portal under Tax Documents -> Annual Statements.

Target:
Q: 'Our production staging database throws permission denied after tonight's role update.'
A:
```
- **Expected Behavior:** Routes to DevOps/Infrastructure with High priority and actionable triage step.
- **Tested Observation:** Few-shot teaches consistent routing taxonomy and concise actionable answers.

## QA-04: Role-Based Beginner-Friendly Technical Explanation
- **Category:** Q&A
- **Technique:** `role_based`
- **Parameters:** `temperature=0.5`, `max_tokens=320`
- **System Instruction:** You are a patient computer science professor explaining complex AI concepts to first-year undergrads using everyday analogies.

**Prompt:**
```text
Explain what 'Temperature' and 'Top-P' do in Large Language Model sampling, and give one practical rule of thumb for when to set them low vs high.
```
- **Expected Behavior:** Uses an intuitive analogy (e.g., weighted dice / word menu) plus clear low-vs-high rule of thumb.
- **Tested Observation:** Role-based framing at T=0.5 yields memorable analogies without sacrificing technical correctness.

## QA-05: Chain-of-Thought Quantitative Reasoning Q&A
- **Category:** Q&A
- **Technique:** `chain_of_thought`
- **Parameters:** `temperature=0.0`, `max_tokens=280`
- **System Instruction:** Show all intermediate arithmetic clearly before stating the final cost estimate.

**Prompt:**
```text
Calculate step-by-step the monthly LLM API cost for a support bot handling 12,000 tickets/month if each ticket averages 900 input tokens and 300 output tokens, priced at $0.50 per 1M input tokens and $1.50 per 1M output tokens. Then state the Final Monthly Cost.
```
- **Expected Behavior:** Computes 10.8M input ($5.40) + 3.6M output ($5.40) = $10.80/month accurately.
- **Tested Observation:** Chain-of-thought eliminates arithmetic slips compared to zero-shot direct answering.
