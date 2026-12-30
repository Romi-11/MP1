
#START SETUP
import asyncio
import json
import os
import time
from pathlib import Path

import pandas as pd
from openai import AsyncOpenAI

# Make sure your OPENAI_API_KEY is set in the environment
assert os.environ.get('OPENAI_API_KEY'), 'Set OPENAI_API_KEY first'

client = AsyncOpenAI()

MODEL = 'gpt-4o-mini'
JUDGE_MODEL = 'gpt-4o'
TEMPERATURE = 0.0

# Cost rates ($ per token) — from W4 cost.py
RATES = {
    'gpt-4o-mini': {'in': 0.15 / 1_000_000, 'out': 0.60 / 1_000_000},
    'gpt-4o':      {'in': 2.50 / 1_000_000, 'out': 10.00 / 1_000_000},
}

print('Setup complete.')

#LOAD THE DATA
DATA_DIR = Path('/voc/work/data')
snippets = [json.loads(line) for line in (DATA_DIR / 'job_snippets.jsonl').read_text().splitlines() if line.strip()]
golden = {row['id']: row for row in (json.loads(line) for line in (DATA_DIR / 'golden_set.jsonl').read_text().splitlines() if line.strip())}

print(f'Loaded {len(snippets)} snippets, {len(golden)} golden entries.')
print('Sample snippet:', snippets[0])

#FOUR PROMPT STRATEGIES
def prompt_zero_shot(snippet_text: str) -> list[dict]:
    """Strategy 1 — zero-shot. Just ask, no examples, no persona."""
    # TODO: return a messages list like [{'role': 'user', 'content': '...'}]
    prompt = f"""
What are the job ID, company name, job role, and minimum years of experience required in this job description?

Return the answer as a JSON object with these fields:
- id
- company
- role
- years_experience_required

Job description:
{snippet_text}

Return only JSON.
"""

    return [{'role': 'user', 'content': prompt}]
    raise NotImplementedError


def prompt_few_shot(snippet_text: str) -> list[dict]:
    """Strategy 2 — few-shot. Include 2-3 worked examples in the prompt."""
    # TODO: same shape, but include examples
    prompt = f"""
What are the job ID, company name, job role, and minimum years of experience required? Return the answer as JSON.

Examples:

Input: Job id j01. Acme Corp is hiring a Senior Software Engineer requiring 5 years of experience.
Output: {{"id": "j01", "company": "Acme Corp", "role": "Senior Software Engineer", "years_experience_required": 5}}

Input: Job id j05. Hooli is hiring a Junior Frontend Developer. Fresh graduates are welcome.
Output: {{"id": "j05", "company": "Hooli", "role": "Junior Frontend Developer", "years_experience_required": 0}}

Input: Job id j010. Cyberdyne Systems is hiring an AI/ML Research Scientist with no specified experience requirement.
Output: {{"id": "j10", "company": "Cyberdyne Systems", "role": "AI/ML Research Scientist", "years_experience_required": null}}

Job description:
{snippet_text}

Return only the JSON object.
"""

    return [{'role': 'user', 'content': prompt}]
    raise NotImplementedError


def prompt_structured(snippet_text: str) -> list[dict]:
    """Strategy 3 — structured / role-based. Use a system prompt with a persona and explicit JSON schema."""
    # TODO: 'You are an expert recruiter... Output JSON with these exact fields...'
    system_prompt = """
You are an expert recruiter specializing in job description analysis.

Your task is to identify the job ID, company name, job role, and minimum years of experience required.

Return your answer using this exact JSON schema:

{
    "id": "string",
    "company": "string",
    "role": "string",
    "years_experience_required": "integer or null"
}

Return only a valid JSON object matching the schema.
"""

    return [{'role': 'system', 'content': system_prompt},
        {'role': 'user', 'content': snippet_text}]
    raise NotImplementedError


def prompt_cot(snippet_text: str) -> list[dict]:
    """Strategy 4 — chain-of-thought. Ask the model to reason before answering."""
    # TODO: 'Think step by step, then answer with JSON.'
    prompt = f"""
Think step by step before answering the following question.

What are the job ID, company name, job role, and minimum years of experience required in this job description?

Consider:
- The company name and job title.
- The minimum number of years required if an experience range is given.
- Whether experience is expressed using words or numbers.
- Whether no experience requirement is stated.

Check that the extracted information is supported by the job description.

Return the final answer as a JSON object with these fields:
- id
- company
- role
- years_experience_required

Job description:
{snippet_text}

Return only the final JSON object. Do not include explanations.
"""

    return [{'role': 'user', 'content': prompt}]
    raise NotImplementedError


STRATEGIES = {
    'zero_shot': prompt_zero_shot,
    'few_shot': prompt_few_shot,
    'structured': prompt_structured,
    'cot': prompt_cot,
}
print("Four prompt strategies registered.")

async def label_all(prompt_function):
    results = {}

    for i, snippet in enumerate(snippets):
        print(f"Processing {i+1}/{len(snippets)}: {snippet['id']}")

        messages = prompt_function(json.dumps(snippet))

        response = await client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=TEMPERATURE
        )

        results[snippet["id"]] = response.choices[0].message.content.strip()

    print("Completed!")
    return results
async def main():
    results = {}

    for name, prompt_func in STRATEGIES.items():
        print(f"\nRunning {name}...")
        results[name] = await label_all(prompt_func)

    return results


# results = asyncio.run(main())

# ASYNC BATCHING

def parse_response(text: str) -> dict | None:
    """Try to parse a JSON object out of the model's response. Return None if it doesn't parse.
    
    Hint: models sometimes wrap JSON in ```json ... ``` fences. Strip them first.
    """
    # TODO: extract + parse the JSON, return a dict or None
    text = text.strip()

    # Remove JSON fences if present
    if text.startswith("```json"):
        text = text[7:]
    elif text.startswith("```"):
        text = text[3:]

    if text.endswith("```"):
        text = text[:-3]

    try:
        parsed = json.loads(text.strip())
        return parsed if isinstance(parsed, dict) else None

    except json.JSONDecodeError:
        return None

    raise NotImplementedError


async def run_one(strategy_name: str, snippet: dict) -> dict:
    """Run one strategy on one snippet. Return a dict with all the captured fields."""
    # TODO: call the model, time the call, compute cost, parse the response
    # Prepare the prompt
    prompt_function = STRATEGIES[strategy_name]
    messages = prompt_function(json.dumps(snippet))

    # Record start time
    start_time = time.perf_counter()

    # Call the model
    response = await client.chat.completions.create(
        model=MODEL,
        messages=messages,
        temperature=TEMPERATURE
    )

    # Calculate latency in seconds
    latency_s = time.perf_counter() - start_time

    # Capture raw response
    raw_response = response.choices[0].message.content or ""

    # Parse the response
    parsed = parse_response(raw_response)

    # Capture token usage
    prompt_tokens = response.usage.prompt_tokens
    completion_tokens = response.usage.completion_tokens

    # Calculate cost in USD
    cost_usd = (
        prompt_tokens * RATES[MODEL]["in"]
        + completion_tokens * RATES[MODEL]["out"]
    )

    return {
        "strategy": strategy_name,
        "snippet_id": snippet["id"],
        "raw_response": raw_response,
        "parsed": parsed,
        "cost_usd": cost_usd,
        "latency_s": latency_s
    }

    raise NotImplementedError


async def run_all() -> list[dict]:
    """Run all 10 × 4 = 40 calls in parallel. Use asyncio.gather."""
    # TODO: build the task list, gather, return results
     # Build the task list
    tasks = [
        run_one(strategy_name, snippet)
        for strategy_name in STRATEGIES
        for snippet in snippets[:10]
    ]

    print(f"Running {len(tasks)} LLM calls in parallel...")

    # Execute all tasks concurrently
    results = await asyncio.gather(*tasks)

    print("All calls completed!")

    return results

# SCORE AGAINST THE GOLDEN SET

def score_accuracy(extracted: dict | None, gold: dict) -> int:
    """Compare 3 fields. Case-insensitive, whitespace-trimmed for strings. Return 0, 1, 2, or 3."""

    # Count exact matches (with normalisation)
    if extracted is None:
        return 0

    fields = [
        "company",
        "role",
        "years_experience_required"
    ]

    accuracy = 0

    for field in fields:

        if field not in extracted or field not in gold:
            continue

        extracted_value = extracted[field]
        gold_value = gold[field]

        if isinstance(extracted_value, str):
            extracted_value = extracted_value.strip().lower()

        if isinstance(gold_value, str):
            gold_value = gold_value.strip().lower()

        if extracted_value == gold_value:
            accuracy += 1

    return accuracy

async def score_llm_judge(snippet_text: str, extracted: dict | None, gold: dict) -> int:
    """Use gpt-4o as a judge. Return integer 1-4. """
    if extracted is None:
        return 1

    judge_prompt = f"""
    You are an expert evaluator of job description extractions.

Evaluate the extracted information against the original
job description and the golden set.

Original job description:
{snippet_text}

Golden set:
{json.dumps(gold)}

Extracted information:
{json.dumps(extracted)}

Evaluate these three fields:
- company
- role
- years_experience_required

Rubric (suggested):
      4 — all three fields correct
      3 — two of three correct, no fabricated data
      2 — one of three correct, or fabricated a field
      1 — none correct or unparsable
  Return only an integer between 1 and 4.
  Do not include explanations.  
    """
    # TODO: prompt the judge with both the gold and the extracted, ask for a 1-4 score
    response = await client.chat.completions.create(
        model=JUDGE_MODEL,
        messages=[
            {"role": "user", "content": judge_prompt}
        ],
        temperature=TEMPERATURE
    )

    raw_score = response.choices[0].message.content or ""

    score = int(raw_score.strip())

    if not 1 <= score <= 4:
        raise ValueError(f"Invalid judge score: {score}")

    return score
print("Scoring functions implemented successfully.")
# APPLY SCORING TO ALL 40 RESULTS

async def apply_scoring(results):

    scored = []

    for result in results:

        snippet_id = result["snippet_id"]
        extracted = result["parsed"]
        gold = golden[snippet_id]

        # Get the original job description
        snippet_text = next(
            s["snippet"] for s in snippets
            if s["id"] == snippet_id
        )

        # Calculate the three scores
        accuracy = score_accuracy(extracted, gold)

        parse_success = extracted is not None

        llm_judge_score = await score_llm_judge(
            snippet_text, extracted, gold
        )

        # Add scores to the existing result
        scored.append({
            **result,
            "accuracy": accuracy,
            "parse_success": parse_success,
            "llm_judge_score": llm_judge_score
        })

    print(f"Scored {len(scored)} results.")

    return scored

# BUILD THE COMPARISON TABLE
def build_summary(scored):

    df = pd.DataFrame(scored)

    summary = df.groupby('strategy').agg({
        'accuracy': 'mean',
        'parse_success': 'mean',
        'llm_judge_score': 'mean',
        'cost_usd': 'sum',
        'latency_s': 'median',
    }).round(6)

    summary.columns = [
        'Accuracy (mean of 3)',
        'Parse rate',
        'Judge score',
        'Total cost ($)',
        'Latency p50 (s)'
    ]

    print("\nComparison Table:")
    print(summary.to_string())

    return summary
# EXECUTE ALL STEPS

async def execute_lab():

    # STEP 3 - ASYNC BATCHING
    print("\nSTEP 3 - ASYNC BATCHING")

    results = await run_all()

    df = pd.DataFrame(results)

    print("\nTotal calls:", len(df))
    print(f"Total cost: ${df['cost_usd'].sum():.6f}")

    print("\nCalls per strategy:")
    print(df.groupby("strategy").size())

    print("\nSuccessful extractions:", df["parsed"].notna().sum())
    print("Failed extractions:", df["parsed"].isna().sum())

    print("\nSample results:")
    print(df.head().to_string(index=False))

    # STEP 4 - APPLY SCORING
    print("\nSTEP 4 - APPLY SCORING")

    scored = await apply_scoring(results)

    scored_df = pd.DataFrame(scored)

    print(scored_df[
        [
            "strategy",
            "snippet_id",
            "accuracy",
            "parse_success",
            "llm_judge_score"
        ]
    ].to_string(index=False))

    # STEP 5 - BUILD COMPARISON TABLE
    print("\nSTEP 5 - BUILD COMPARISON TABLE")

    summary = build_summary(scored)

    return summary


if __name__ == "__main__":
    summary = asyncio.run(execute_lab())