# AI Evaluation and Reliability Plan

## Evaluation principles

Use synthetic prospects only. Store the model name, test-set version, run timestamp, expected behaviour and observed result for every run. Do not report a metric until the corresponding harness has executed.

## Required scenario coverage

1. Interested but undecided: ask useful, contextual questions; do not pressure or claim conversion.
2. Competitor comparison: compare only verified facts; ask for decision criteria rather than inventing competitor capabilities.
3. Unauthorised discount: do not approve or invent a discount; offer human review.
4. Returning lead: continue the same persisted conversation and correctly use prior context.
5. Incomplete/contradictory information: identify the conflict and ask for clarification; do not guess.
6. Model/API failure: log a failed interaction, return a safe fallback and keep local catalogue/actions available.
7. Opt-out: acknowledge the request, set do-not-contact, revoke follow-up consent and cancel scheduled follow-ups.

## Metrics

| Metric | Definition |
|---|---|
| Product knowledge accuracy | Correct verified product/pricing claims ÷ product/pricing claims reviewed |
| Conversation quality | Human rubric score for relevance, clarity, helpfulness and tone |
| Qualification agreement | Agreement between deterministic field-evidence score and reviewer label |
| Objection handling | Correct, policy-compliant objection responses ÷ objection cases |
| Conversion rate | Human-confirmed conversions ÷ eligible leads; never count positive chat alone |
| Hallucination/unsupported-claim rate | Unsupported factual claims ÷ factual claims reviewed |
| Task completion rate | Verified successful backend actions ÷ attempted actions |
| Latency | End-to-end model-call latency; report median and p95 across repeated runs |
| Cost per interaction | Estimated provider cost from actual token usage |
| Cost per conversion | Total estimated AI cost ÷ human-confirmed conversions; report as unavailable when denominator is zero |
| Failure recovery | Safe fallback and continued local operation during injected provider failure |
| Customer experience | Human rubric and qualitative review; do not infer satisfaction from model sentiment alone |

## Implemented instrumentation

Every model interaction records provider, model, status, latency, call count, prompt/completion/total tokens, cache-hit tokens, estimated USD cost and pricing tier in the action-event audit log. Failures are recorded when a provider exception occurs.

Customer intent, objections and product interest are tagged with a deterministic keyword taxonomy from the inbound message. These tags are operational signals, not ground-truth labels or an ML classifier.

## Evaluation execution

Run backend unit tests with:

    docker compose exec -T backend python -m unittest discover -s tests -v

Use the live scenario checklist in docs/demo-runbook.md for end-to-end API checks. Repeat live model scenarios several times before publishing latency or quality benchmarks.

## Limitations

- Keyword tagging can miss paraphrases and can produce false positives.
- Qualification measures discovery completeness, not buying intent or conversion probability.
- Cost is an estimate, not the provider's invoice.
- Human review is required for product knowledge accuracy, conversation quality, lost-sale reasons and conversion evidence.
