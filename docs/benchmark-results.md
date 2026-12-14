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
