Setup complete.
Loaded 10 snippets, 10 golden entries.
Sample snippet: {'id': 'j01', 'snippet': 'Acme Corp is hiring a Senior Software Engineer to join our platform team. The ideal candidate has 5+ years of backend development experience and strong skills in Python and distributed systems.'}
Four prompt strategies registered.
Scoring functions implemented successfully.

STEP 3 - ASYNC BATCHING
Running 40 LLM calls in parallel...
All calls completed!

Total calls: 40
Total cost: $0.002035

Calls per strategy:
strategy
cot           10
few_shot      10
structured    10
zero_shot     10
dtype: int64

Successful extractions: 40
Failed extractions: 0

Sample results:
 strategy snippet_id                                                                                                                                      raw_response                                                                                                               parsed  cost_usd  latency_s
zero_shot        j01            ```json\n{\n  "id": "j01",\n  "company": "Acme Corp",\n  "role": "Senior Software Engineer",\n  "years_experience_required": 5\n}\n```            {'id': 'j01', 'company': 'Acme Corp', 'role': 'Senior Software Engineer', 'years_experience_required': 5}  0.000042   2.162204
zero_shot        j02                   ```json\n{\n  "id": "j02",\n  "company": "Northwind Ltd.",\n  "role": "Data Analyst",\n  "years_experience_required": 2\n}\n```                   {'id': 'j02', 'company': 'Northwind Ltd.', 'role': 'Data Analyst', 'years_experience_required': 2}  0.000041   1.528496
zero_shot        j03 ```json\n{\n  "id": "j03",\n  "company": "Globex International",\n  "role": "Product Manager - Growth",\n  "years_experience_required": 4\n}\n``` {'id': 'j03', 'company': 'Globex International', 'role': 'Product Manager - Growth', 'years_experience_required': 4}  0.000043   1.982468
zero_shot        j04                  ```json\n{\n  "id": "j04",\n  "company": "Initech",\n  "role": "Lead DevOps Engineer",\n  "years_experience_required": 6\n}\n```                  {'id': 'j04', 'company': 'Initech', 'role': 'Lead DevOps Engineer', 'years_experience_required': 6}  0.000043   1.882963
zero_shot        j05               ```json\n{\n  "id": "j05",\n  "company": "Hooli",\n  "role": "Junior Frontend Developer",\n  "years_experience_required": 0\n}\n```               {'id': 'j05', 'company': 'Hooli', 'role': 'Junior Frontend Developer', 'years_experience_required': 0}  0.000043   1.802413

STEP 4 - APPLY SCORING
Scored 40 results.
  strategy snippet_id  accuracy  parse_success  llm_judge_score
 zero_shot        j01         3           True                4
 zero_shot        j02         2           True                4
 zero_shot        j03         3           True                4
 zero_shot        j04         3           True                4
 zero_shot        j05         3           True                4
 zero_shot        j06         3           True                4
 zero_shot        j07         3           True                4
 zero_shot        j08         2           True                4
 zero_shot        j09         3           True                4
 zero_shot        j10         2           True                4
  few_shot        j01         3           True                4
  few_shot        j02         3           True                4
  few_shot        j03         3           True                4
  few_shot        j04         3           True                4
  few_shot        j05         3           True                4
  few_shot        j06         3           True                4
  few_shot        j07         3           True                4
  few_shot        j08         3           True                4
  few_shot        j09         3           True                4
  few_shot        j10         3           True                4
structured        j01         3           True                4
structured        j02         2           True                4
structured        j03         3           True                4
structured        j04         3           True                4
structured        j05         3           True                4
structured        j06         3           True                4
structured        j07         3           True                4
structured        j08         2           True                4
structured        j09         3           True                4
structured        j10         3           True                4
       cot        j01         3           True                4
       cot        j02         2           True                4
       cot        j03         3           True                4
       cot        j04         3           True                4
       cot        j05         3           True                4
       cot        j06         3           True                4
       cot        j07         3           True                4
       cot        j08         2           True                4
       cot        j09         3           True                4
       cot        j10         3           True                4

STEP 5 - BUILD COMPARISON TABLE

Comparison Table:
            Accuracy (mean of 3)  Parse rate  Judge score  Total cost ($)  Latency p50 (s)
strategy                                                                                  
cot                          2.8         1.0          4.0        0.000539         1.868395
few_shot                     3.0         1.0          4.0        0.000606         1.625674
structured                   2.8         1.0          4.0        0.000458         1.830046
zero_shot                    2.7         1.0          4.0        0.000431         1.939343
