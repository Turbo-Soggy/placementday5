# Research Prompt — Company Deep Dive

You are a senior business analyst. Research **{{COMPANY}}** across ALL 163 parameters listed below and return structured data.

## Output format

Return a JSON array with exactly 163 objects, one per parameter, in this format:

```json
[
  {
    "id": 1,
    "column_name": "name",
    "parameter_name": "Company Name",
    "value": "the researched value",
    "source": "where you found this",
    "confidence": "High / Medium / Low"
  }
]
```

## Rules

- For **Atomic** parameters: return a single value.
- For **Composite** parameters: return multiple values separated by `; ` (semicolon-space). Respect the min/max element counts.
- If you cannot find a value, return `"Not Found"` with confidence `"Low"`.
- URLs must start with `https://`.
- Ratings must be numeric (0–10 scale).
- Keep values concise and single-line (no newlines inside values).

## The 163 Parameters

| ID | Category | Parameter | A/C | Min | Max |
|----|----------|-----------|-----|-----|-----|
| 1 | Company Basics | Company Name | A | — | — |
| 2 | Company Basics | Short Name | A | — | — |
| 3 | Company Basics | Logo URL | C | 1 | 5 |
| 4 | Company Basics | Category | A | — | — |
| 5 | Company Basics | Year of Incorporation | A | — | — |
| 6 | Company Narrative | Overview of the Company | A | — | — |
| 7 | Company Basics | Nature of Company | A | — | — |
| 8 | Company Basics | Company Headquarters | A | — | — |
| 9 | Geographic Presence | Countries Operating In | C | 1 | 10 |
| 10 | Geographic Presence | Number of Offices | A | — | — |
| 11 | Geographic Presence | Office Locations | C | 1 | 10 |
| 12 | People & Talent | Employee Size | A | — | — |
| 13 | People & Talent | Hiring Velocity | C | 1 | 5 |
| 14 | People & Talent | Employee Turnover | A | — | — |
| 15 | People & Talent | Average Retention Tenure | A | — | — |
| 16 | Business Model | Pain Points Being Addressed | C | 2 | 8 |
| 17 | Business Model | Focus Sectors / Industries | C | 1 | 10 |
| 18 | Business Model | Services / Offerings / Products | C | 2 | 10 |
| 19 | Business Model | Top Customers | C | 3 | 20 |
| 20 | Business Model | Core Value Proposition | C | 2 | 5 |
| 21 | Strategy & Culture | Vision | A | — | — |
| 22 | Strategy & Culture | Mission | A | — | — |
| 23 | Strategy & Culture | Values | C | 3 | 7 |
| 24 | Strategy & Culture | Unique Differentiators | C | 2 | 6 |
| 25 | Strategy & Culture | Competitive Advantages | C | 2 | 6 |
| 26 | Strategy & Culture | Weaknesses / Gaps | C | 1 | 5 |
| 27 | Strategy & Culture | Key Challenges and Unmet Needs | C | 2 | 6 |
| 28 | Competitive Landscape | Key Competitors | C | 5 | 20 |
| 29 | Competitive Landscape | Technology Partners | C | 2 | 8 |
| 30 | Company Narrative | History Timeline | C | 1 | 8 |
| 31 | Company Narrative | Recent News | C | 2 | 8 |
| 32 | Digital Presence | Website URL | A | — | — |
| 33 | Digital Presence | Quality of Website | A | — | — |
| 34 | Digital Presence | Website Rating | A | — | — |
| 35 | Digital Presence | Website Traffic Rank | C | 1 | 2 |
| 36 | Digital Presence | Social Media Followers | A | — | — |
| 37 | Digital Presence | Glassdoor Rating | A | — | — |
| 38 | Digital Presence | Indeed Rating | A | — | — |
| 39 | Digital Presence | Google Reviews Rating | A | — | — |
| 40 | Digital Presence | LinkedIn Profile URL | A | — | — |
| 41 | Digital Presence | Twitter (X) Handle | A | — | — |
| 42 | Digital Presence | Facebook Page URL | A | — | — |
| 43 | Digital Presence | Instagram Page URL | A | — | — |
| 44 | Leadership | CEO Name | A | — | — |
| 45 | Leadership | CEO LinkedIn URL | A | — | — |
| 46 | Leadership | Key Business Leaders | C | 2 | 5 |
| 47 | Leadership | Warm Introduction Pathways | C | 1 | 5 |
| 48 | Leadership | Decision Maker Accessibility | A | — | — |
| 49 | Contact Info | Company Contact Email | A | — | — |
| 50 | Contact Info | Company Phone Number | A | — | — |
| 51 | Contact Info | Primary Contact Name | A | — | — |
| 52 | Contact Info | Primary Contact Title | A | — | — |
| 53 | Contact Info | Primary Contact Email | A | — | — |
| 54 | Contact Info | Primary Contact Phone | A | — | — |
| 55 | Reputation | Awards & Recognitions | C | 1 | 8 |
| 56 | Reputation | Brand Sentiment Score | A | — | — |
| 57 | Reputation | Event Participation | C | 2 | 6 |
| 58 | Risk & Compliance | Regulatory & Compliance Status | C | 1 | 6 |
| 59 | Risk & Compliance | Legal Issues / Controversies | A | — | — |
| 60 | Financials | Annual Revenues | A | — | — |
| 61 | Financials | Annual Profits | A | — | — |
| 62 | Financials | Revenue Mix | C | 1 | 5 |
| 63 | Financials | Company Valuation | A | — | — |
| 64 | Financials | Year-over-Year Growth Rate | A | — | — |
| 65 | Financials | Profitability Status | A | — | — |
| 66 | Financials | Market Share | A | — | — |
| 67 | Funding | Key Investors / Backers | C | 2 | 6 |
| 68 | Funding | Recent Funding Rounds | C | 1 | 5 |
| 69 | Funding | Total Capital Raised | A | — | — |
| 70 | Sustainability | ESG Practices or Ratings | C | 1 | 5 |
| 71 | Sales & Growth | Sales Motion | A | — | — |
| 72 | Sales & Growth | Customer Acquisition Cost | A | — | — |
| 73 | Sales & Growth | Customer Lifetime Value | A | — | — |
| 74 | Sales & Growth | CAC:LTV Ratio | A | — | — |
| 75 | Sales & Growth | Churn Rate | A | — | — |
| 76 | Sales & Growth | Net Promoter Score | A | — | — |
| 77 | Sales & Growth | Customer Concentration Risk | A | — | — |
| 78 | Sales & Growth | Burn Rate | A | — | — |
| 79 | Sales & Growth | Runway | A | — | — |
| 80 | Sales & Growth | Burn Multiplier | A | — | — |
| 81 | Innovation | Intellectual Property | C | 1 | 6 |
| 82 | Innovation | R&D Investment | A | — | — |
| 83 | Innovation | AI/ML Adoption Level | A | — | — |
| 84 | Operations | Tech Stack/Tools Used | C | 3 | 10 |
| 85 | Operations | Cybersecurity Posture | C | 1 | 4 |
| 86 | Operations | Supply Chain Dependencies | C | 1 | 5 |
| 87 | Operations | Geopolitical Risks | C | 1 | 4 |
| 88 | Operations | Macro Risks | C | 1 | 4 |
| 89 | People & Talent | Diversity Metrics | C | 1 | 5 |
| 90 | People & Talent | Remote Work Policy | A | — | — |
| 91 | People & Talent | Training/Development Spend | A | — | — |
| 92 | Market | Partnership Ecosystem | C | 2 | 8 |
| 93 | Market | Exit Strategy/History | C | 1 | 3 |
| 94 | Sustainability | Carbon Footprint | A | — | — |
| 95 | Sustainability | Ethical Sourcing Practices | C | 1 | 4 |
| 96 | Benchmarking | Benchmark vs. Peers | C | 3 | 6 |
| 97 | Forecasting | Future Projections | A | — | — |
| 98 | Forecasting | Strategic Priorities | C | 3 | 5 |
| 99 | Network | Industry Associations | C | 2 | 6 |
| 100 | Proof Points | Case Studies | C | 2 | 5 |
| 101 | Go-to-Market | Go-to-Market Strategy | C | 3 | 6 |
| 102 | Innovation | Innovation Roadmap | C | 2 | 6 |
| 103 | Innovation | Product Pipeline | C | 2 | 6 |
| 104 | Governance | Board of Directors | C | 3 | 8 |
| 105 | Digital Presence | Marketing videos | C | 1 | 5 |
| 106 | Proof Points | Customer testimonial | C | 2 | 5 |
| 107 | Benchmarking | Industry Benchmark Tech Adoption | C | 2 | 3 |
| 108 | Market | Total Addressable Market | A | — | — |
| 109 | Market | Serviceable Addressable Market | A | — | — |
| 110 | Market | Serviceable Obtainable Market | A | — | — |
| 111 | Culture & People | Work culture | C | 1 | 3 |
| 112 | Culture & People | Manager quality | A | — | — |
| 113 | Culture & People | Psychological safety | A | — | — |
| 114 | Culture & People | Feedback culture | C | 1 | 2 |
| 115 | Culture & People | Diversity & inclusion | C | 1 | 5 |
| 116 | Culture & People | Ethical standards | C | 1 | 3 |
| 117 | Work-Life Balance | Typical working hours | A | — | — |
| 118 | Work-Life Balance | Overtime expectations | A | — | — |
| 119 | Work-Life Balance | Weekend work | A | — | — |
| 120 | Work-Life Balance | Remote/hybrid/on-site flexibility | C | 1 | 3 |
| 121 | Work-Life Balance | Leave policy | C | 1 | 4 |
| 122 | Work-Life Balance | Burnout risk | A | — | — |
| 123 | Location & Commute | Central vs peripheral location | A | — | — |
| 124 | Location & Commute | Public transport access | C | 1 | 4 |
| 125 | Location & Commute | Cab availability | C | 1 | 3 |
| 126 | Location & Commute | Commute time from airport | A | — | — |
| 127 | Location & Commute | Office zone type | A | — | — |
| 128 | Safety & Well-being | Area safety | C | 1 | 2 |
| 129 | Safety & Well-being | Company safety policies | C | 1 | 4 |
| 130 | Safety & Well-being | Office infrastructure safety | C | 1 | 3 |
| 131 | Safety & Well-being | Emergency response preparedness | C | 1 | 4 |
| 132 | Safety & Well-being | Health support | C | 1 | 5 |
| 133 | Learning & Growth | Onboarding and training quality | A | — | — |
| 134 | Learning & Growth | Learning culture | C | 1 | 4 |
| 135 | Learning & Growth | Exposure quality | A | — | — |
| 136 | Learning & Growth | Mentorship availability | C | 1 | 3 |
| 137 | Learning & Growth | Internal mobility | A | — | — |
| 138 | Learning & Growth | Promotion clarity | C | 1 | 3 |
| 139 | Learning & Growth | Tools and technology access | C | 1 | 5 |
| 140 | Role & Work Quality | Role clarity | A | — | — |
| 141 | Role & Work Quality | Early ownership | A | — | — |
| 142 | Role & Work Quality | Work impact | C | 1 | 3 |
| 143 | Role & Work Quality | Execution vs thinking balance | A | — | — |
| 144 | Role & Work Quality | Automation level | A | — | — |
| 145 | Role & Work Quality | Cross-functional exposure | C | 1 | 4 |
| 146 | Company Stability | Company maturity | A | — | — |
| 147 | Company Stability | Brand value | A | — | — |
| 148 | Company Stability | Client quality | C | 1 | 5 |
| 149 | Company Stability | Layoff history | A | — | — |
| 150 | Compensation | Fixed vs variable pay | A | — | — |
| 151 | Compensation | Bonus predictability | A | — | — |
| 152 | Compensation | ESOPs and long-term incentives | C | 1 | 3 |
| 153 | Compensation | Family health insurance | C | 1 | 4 |
| 154 | Compensation | Relocation support | C | 1 | 3 |
| 155 | Compensation | Lifestyle and wellness benefits | C | 1 | 6 |
| 156 | Long-Term Career | Exit opportunities | C | 1 | 5 |
| 157 | Long-Term Career | Skill relevance | A | — | — |
| 158 | Long-Term Career | External recognition | A | — | — |
| 159 | Long-Term Career | Network strength | C | 1 | 3 |
| 160 | Long-Term Career | Global exposure | C | 1 | 3 |
| 161 | Values Alignment | Mission clarity | A | — | — |
| 162 | Values Alignment | Sustainability and CSR | C | 1 | 3 |
| 163 | Values Alignment | Crisis behavior | A | — | — |

## TASK
Research **{{COMPANY}}** now. Return the complete 163-element JSON array. Do not skip any ID.
