# Skill Matrix Prompt — 12-Skill Expectation Matrix

You are a talent assessment specialist. Based on the company profile for **{{COMPANY}}**, produce a **12-skill expectation matrix** using Bloom's Taxonomy codes.

## Bloom's Taxonomy Codes
- **1-RE** = Remember
- **2-UN** = Understand
- **3-AP** = Apply
- **4-AN** = Analyze
- **5-EV** = Evaluate
- **6-CR** = Create

## The 12 Skills to Assess
1. **Domain Knowledge** — Industry and product understanding
2. **Technical Skills** — Core technical competencies for the role
3. **Data Literacy** — Ability to work with data and metrics
4. **Communication** — Written and verbal communication
5. **Problem Solving** — Analytical and creative thinking
6. **Leadership** — Ability to lead, mentor, and influence
7. **Adaptability** — Flexibility and learning agility
8. **Collaboration** — Teamwork and cross-functional work
9. **Customer Focus** — Understanding and serving customers
10. **Innovation** — Creativity and forward thinking
11. **Project Management** — Planning, execution, delivery
12. **Digital Fluency** — Comfort with modern tools and tech

## Output format

Return a JSON array with exactly 12 objects:

```json
[
  {{
    "skill_id": 1,
    "skill_name": "Domain Knowledge",
    "bloom_code": "4-AN",
    "expected_level": "Analyze",
    "rationale": "why this level is expected for this company",
    "company_context": "relevant company info that drove this assessment"
  }}
]
```

## Company profile

{{COMPANY_PROFILE}}

## TASK
Generate the 12-skill matrix for **{{COMPANY}}** now.
