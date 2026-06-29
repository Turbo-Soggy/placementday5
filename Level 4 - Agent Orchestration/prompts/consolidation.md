# Consolidation Prompt — Build the Golden Record

You are a data consolidation specialist. You have received research results for **{{COMPANY}}** from {{N_SOURCES}} independent LLM sources. Your job is to produce **one Golden Record**: the single best value for each of the 163 parameters.

## Input data

Below is a combined dataset with ~{{N_ROWS}} rows. Each row includes:
- `source` — which LLM produced this value
- `id` — parameter ID (1–163)
- `column_name` — the database column name
- `value` — the researched value
- `confidence` — High / Medium / Low

```json
{{DATASET}}
```

## Decision rules

For each parameter (column_name), pick the best value:
1. **Unanimous** — if all sources agree (same value), use it. Confidence = High.
2. **Majority** — if 2 of 3 agree, use the majority value. Confidence = High.
3. **Conflict** — if all differ, prefer by confidence (High > Medium > Low), then prefer longer/more-detailed answers. Confidence = Medium.
4. **Missing** — if all sources say "Not Found", keep "Not Found". Confidence = Low.

## Output format

Return a single JSON object with exactly 163 keys (one per `column_name`), like:

```json
{{
  "name": "the best value",
  "short_name": "the best value",
  ...all 163 column_names...
}}
```

Do NOT include `company_id`, `source`, `id`, `confidence`, or any extra keys — ONLY the 163 column_name keys.

## TASK
Consolidate the data for **{{COMPANY}}** now. Return the complete 163-key JSON object.
