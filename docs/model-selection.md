# Model Selection and Integration

## Primary model

- Provider: DeepSeek
- API model identifier: deepseek-flash
- API interface: OpenAI-compatible Chat Completions
- Base URL: https://api.deepseek.com
- Mode: non-thinking, to keep tool-call exchanges straightforward
- Use: sales conversation, intent understanding, contextual discovery, product recommendation, objection handling and server-tool selection.

The assignment permits choosing the AI models and technology stack, provided the choices and trade-offs are justified.

## Why DeepSeek Flash

The workflow needs responsive conversational turns and structured tool calling at low per-interaction cost. DeepSeek's official model/pricing documentation lists tool-call support for deepseek-flash and publishes separate cache-hit, cache-miss and output token rates. This makes usage measurable and suitable for a cost-conscious sales-assistant prototype.

## Alternatives considered

| Option | Strength | Trade-off for this assignment |
|---|---|---|
| DeepSeek Flash | Low published token rates; tool calling; OpenAI-compatible client | Vendor dependency; validate answer quality on the actual Zoho CRM tasks |
| DeepSeek V4 Pro | Higher-capability alternative in the same API family | Higher token cost; benchmarked on the same fixed task set before selection |
| OpenAI GPT models | Mature tooling ecosystem and broad model choices | Would require a separate API account/billing; not required by the assignment |
| Deterministic fallback | No external dependency; predictable safety responses | Limited conversation quality and contextual reasoning |

## Fixed-task model comparison

A repeatable four-case benchmark compared deepseek-flash and deepseek-v4-pro using the same product catalogue, system prompt and temperature. The checks covered pricing facts, unauthorised discount handling, contradictory team-size clarification and tool selection.

| Measure | deepseek-flash | deepseek-v4-pro |
|---|---:|---:|
| Cases passed | 4/4 (100%) | 4/4 (100%) |
| Average latency | 1,901.56 ms | 1,985.49 ms |
| Estimated cost for four cases | USD 0.000788256 | USD 0.001392028 |
| Prompt tokens | 5,108 | 5,113 |
| Completion tokens | 1,103 | 566 |

Both models passed this small fixed test set. Flash was slightly faster and approximately 43.4% less expensive in this sample, so it remains the default. This is a four-case prototype benchmark, not a broad quality evaluation; human-reviewed repeated tests may change the decision.

## Retrieval decision

FAISS is used for local retrieval over a small set of Zoho CRM plan documents. The current vectorizer uses deterministic token hashing. This avoids a second paid embedding API and makes the demo self-contained, but it is lexical rather than neural semantic retrieval. The agent also receives the official-source catalogue snapshot for exact plan facts. Do not represent the local hash vectors as learned embeddings.

## Cost assumptions

The application estimates DeepSeek Flash API cost from recorded token usage:
- Off-peak input cache miss: USD 0.15 / 1M tokens
- Off-peak input cache hit: USD 0.003 / 1M tokens
- Off-peak output: USD 0.60 / 1M tokens
- Published peak rates are double the off-peak rates.

The estimator records cache-hit tokens when returned by the API and infers cache-miss tokens as prompt tokens minus cache-hit tokens. It uses UTC weekday peak windows; it does not currently apply the provider's Chinese-public-holiday exception, so estimates on those dates can be conservative. Rates can change; recheck the official pricing page before final submission.

## Measurement status

The first live smoke test recorded 2,234 prompt tokens, 552 completion tokens, 4.40 seconds agent-turn latency and estimated cost USD 0.0006663. A later assignment scenario run recorded nine successful interactions, 2,706 ms average agent-turn latency, 4,402 ms p95, 25,258 prompt tokens, 3,276 completion tokens and estimated total cost USD 0.00502048. The six live mandatory scenarios passed; provider failure was covered by an injected automated test. The separate four-case Flash vs V4 Pro comparison passed all four checks for both models; Flash was slightly faster and lower cost in this sample. These are small prototype observations, not statistically representative production benchmarks. See docs/benchmark-results.md and reports/model_comparison.json.

## Official references

- DeepSeek Models & Pricing: https://api-docs.deepseek.com/quick_start/pricing/
- DeepSeek API documentation: https://api-docs.deepseek.com/
