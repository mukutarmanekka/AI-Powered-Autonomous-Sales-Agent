# Unit Economics (Prototype Estimate)

## Provider pricing basis

Current configured model: DeepSeek Flash (deepseek-flash). The published rate card lists (USD per million tokens):

| Token category | Off-peak | Peak |
|---|---:|---:|
| Input cache hit | $0.003 | $0.006 |
| Input cache miss | $0.15 | $0.30 |
| Output | $0.60 | $1.20 |

Source: https://api-docs.deepseek.com/quick_start/pricing/

## Measured smoke-test example

One live integration turn recorded:
- Prompt tokens: 2,234
- Completion tokens: 552
- Cache-hit tokens: 0
- End-to-end model-call latency: 4.40 seconds
- Estimated off-peak cost: $0.0006663

Calculation: (2,234 × $0.15 + 552 × $0.60) / 1,000,000 = $0.0006663.

This is one sample only; it is not a forecast or average.

A later nine-interaction assignment scenario run recorded 25,258 prompt tokens, 3,276 completion tokens and estimated aggregate cost USD 0.00502048. The daily report stores this aggregate and the per-turn estimates. The sample is small and does not represent production usage.

## Scenario calculator

For a representative turn with 2,000 input tokens (all cache miss) and 500 output tokens:
- Off-peak: (2,000 × 0.15 + 500 × 0.60) / 1,000,000 = $0.0006
- Peak: double = $0.0012

At 10,000 such turns/month, the estimated model cost is $6 off-peak or $12 at peak pricing. This excludes hosting, database, monitoring, taxes, support and any future communication-channel charges.

## Cost per conversion

Calculate as total recorded AI cost divided by human-confirmed conversions. If there are zero verified conversions, report this metric as not available rather than zero.

## Caveats

Rates may change. The implementation's estimator uses recorded cache-hit usage and UTC weekday peak windows but does not yet account for Chinese public holidays. Actual billed usage should be reconciled against the DeepSeek console.
