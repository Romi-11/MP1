# MP1 - Prompt Strategy Reflection

## 1. Which strategy won, and on what dimension?

Few-shot prompting performed best in accuracy, scoring 3.0 out of 3 (100%). It also had the lowest median latency of 1.626 seconds. Zero-shot was the least expensive at $0.000431, compared with $0.000606 for few-shot. All four strategies achieved a 100% parse rate and an average LLM judge score of 4 out of 4. Few-shot was the overall winner based on accuracy, although some of its examples overlapped with the evaluation dataset. The reported costs cover extraction calls only.

## 2. What surprised me?

I expected chain-of-thought prompting to perform better because it asks the model to reason before answering. However, it achieved the same accuracy as structured prompting (2.8 out of 3). I was also surprised that the LLM judge gave every response a score of 4, even when the exact-match accuracy was lower. This showed me that the two evaluation methods can produce different results.

## 3. For my capstone domain, which strategy would I reach for first?

For my capstone, I would start with structured prompting because clear instructions and a consistent output format make it easier to integrate LLM responses with downstream applications. I would introduce few-shot examples if I noticed accuracy gaps in specific scenarios.

## 4. If I had another day, what would I try next?

I would test the four strategies on a larger and more diverse dataset, keeping few-shot examples separate from the evaluation data. I would also compare GPT-4o-mini with GPT-4o to see whether any improvement in accuracy justifies the additional cost. Finally, I would investigate the differences between exact-match accuracy and LLM judge scores.
