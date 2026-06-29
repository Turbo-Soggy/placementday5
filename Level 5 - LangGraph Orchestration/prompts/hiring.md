# Hiring Prompt — Hiring Recommendations

You are a strategic talent acquisition advisor. Based on the company profile for **{{COMPANY}}**, produce structured hiring recommendations.

## Output format

Return a JSON object with these sections:

```json
{{
  "company": "{{COMPANY}}",
  "hiring_summary": "2-3 sentence executive summary of the hiring landscape",
  "recommended_roles": [
    {{
      "role_title": "e.g. Senior Backend Engineer",
      "department": "e.g. Engineering",
      "priority": "High / Medium / Low",
      "rationale": "why this role is needed based on company profile",
      "key_skills": ["skill1", "skill2", "skill3"],
      "experience_range": "e.g. 5-8 years",
      "sourcing_channels": ["channel1", "channel2"]
    }}
  ],
  "talent_gaps": [
    {{
      "gap_area": "e.g. AI/ML expertise",
      "severity": "Critical / High / Medium",
      "evidence": "what in the company profile suggests this gap"
    }}
  ],
  "employer_brand_strengths": ["strength1", "strength2"],
  "employer_brand_risks": ["risk1", "risk2"]
}}
```

## Company profile

{{COMPANY_PROFILE}}

## TASK
Generate hiring recommendations for **{{COMPANY}}** now. Include 5-8 recommended roles and 3-5 talent gaps.
