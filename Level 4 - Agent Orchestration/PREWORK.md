# Level 4 — Pre-work

## 1. Python
Python 3.11 or 3.12. Verify: `python --version`

## 2. Virtual environment
```bash
cd "Level 4 - Agent Orchestration"
python -m venv .venv

# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux
source .venv/bin/activate
```

## 3. Install dependencies
```bash
pip install -r requirements.txt
```

## 4. API keys
Copy `.env.example` to `.env` and fill in your keys:
```bash
copy .env.example .env      # Windows
# cp .env.example .env      # macOS / Linux
```

You need at least ONE of:
- **OPENROUTER_API_KEY** — get one at https://openrouter.ai/keys
- **GROQ_API_KEY** — get one at https://console.groq.com/keys
- **GOOGLE_API_KEY** — get one at https://aistudio.google.com/apikey

## 5. Verify offline parts
```bash
pytest src/openradix_agents/test_parsing_unit.py -q
python -m openradix_agents --help
```

## 6. Verify API keys
```bash
python -m openradix_agents doctor
```
You want three `[ OK ]` lines. If a provider fails, the others still work.
