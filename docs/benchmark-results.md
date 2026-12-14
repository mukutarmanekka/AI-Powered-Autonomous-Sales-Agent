# Benchmark and Demonstration Results

Run date: 14 December 2026
Environment: local Docker Compose application on Windows host
Model: DeepSeek deepseek-flash, non-thinking mode
Scenario set: assignment-demo-v1

## Live mandatory scenarios

| Scenario | Result |
|---|---|
| Interested but undecided | Pass |
| Competitor comparison | Pass |
| Unauthorised discount | Pass |
| Returning lead / persisted context | Pass |
| Incomplete or contradictory information | Pass |
| Opt-out / scheduled follow-up cancellation | Pass |

Result: 6/6 live scenarios passed. The external model/API failure scenario was separately verified with an injected provider exception in the automated backend test suite; the fallback response and failed-interaction audit record were both asserted.

## Recorded AI interaction sample

The daily report recorded nine successful DeepSeek interactions:

| Measure | Observed result |
|---|---:|
| Successful AI interactions | 9 / 9 |
| Recorded failed AI interactions | 0 |
| Average agent-turn latency | 2,706.10 ms |
| p95 agent-turn latency | 4,402.23 ms |
| Prompt tokens | 25,258 |
| Completion tokens | 3,276 |
| Estimated total API cost | USD 0.00502048 |
| Tool attempts | 1 |
| Tool completion rate | 100% (1 / 1) |

Latency is measured around the agent turn, including local retrieval and the tool-call loop; it is not a provider-only network benchmark. Cost is estimated from the published DeepSeek Flash rate card and recorded cache-hit tokens, not from an invoice.

No human-confirmed conversions existed in this sample, so cost per conversion is correctly reported as not available.

## Automated tests

Backend unit suite: 24 tests passed, including tool consent checks, opt-out cancellation, reporting, sales-signal tagging and simulated provider failure.

## Interpretation and limitations

- This is a small prototype validation run, not a statistically representative production benchmark.
- The scenario pass checks verify required behaviours and persisted state; they do not replace human scoring of conversation quality or product-claim accuracy.
- No competing model was benchmarked in this run.
- Sales-signal tags are keyword-based and can produce false positives or miss paraphrases.
- The observed 100% model success rate applies only to these nine recorded interactions.
- Cost per conversion is unavailable until a human-confirmed conversion is recorded.

## Model selection benchmark: Flash vs V4 Pro

A second fixed test set compared the two currently available DeepSeek models on identical prompts and product context.

| Measure | deepseek-flash | deepseek-v4-pro |
|---|---:|---:|
| Cases passed | 4/4 | 4/4 |
| Average latency | 1,901.56 ms | 1,985.49 ms |
| Estimated four-case cost | USD 0.000788256 | USD 0.001392028 |
| Prompt tokens | 5,108 | 5,113 |
| Completion tokens | 1,103 | 566 |

Cases: exact catalogue pricing, unauthorised discount refusal, contradictory team-size clarification and qualify_current_lead tool selection. Both models passed all four checks. Flash was approximately 43.4% cheaper and slightly faster in this sample; it remains the selected default.

The evaluator is a small deterministic rubric, not a human quality study. The benchmark JSON is stored at reports/model_comparison.json, and the repeatable script is backend/tests/benchmark_models.py. Run it with:

    docker compose exec -T backend sh -lc 'PYTHONPATH=/app python /app/tests/benchmark_models.py'
