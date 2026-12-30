# MP1 - Prompt Strategy Comparison

| Strategy | Accuracy (mean of 3) | Parse rate | Judge score (out of 4) | Total cost ($) | Latency p50 (s) |
|---|---:|---:|---:|---:|---:|
| Zero-shot | 2.7 | 100% | 4.0 | 0.000431 | 1.939343 |
| Few-shot | 3.0 | 100% | 4.0 | 0.000606 | 1.625674 |
| Structured | 2.8 | 100% | 4.0 | 0.000458 | 1.830046 |
| CoT | 2.8 | 100% | 4.0 | 0.000539 | 1.868395 |

**Note:** Total cost includes extraction calls only, excluding LLM judge calls. The judge score follows the implemented 1-4 rubric.
