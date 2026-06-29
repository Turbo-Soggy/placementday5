# Level 5 — PREWORK

1.  **Dependencies**: Create a virtual environment and install the required packages.
    ```bash
    python -m venv .venv
    .venv\Scripts\python.exe -m pip install -r requirements.txt
    ```

2.  **Environment Variables**: Copy `.env.example` to `.env` and fill in your API keys and your Supabase connection string.
    ```bash
    cp .env.example .env
    ```

3.  **Run the Offline Tests**: Ensure all schemas and offline logic work without credentials.
    ```bash
    .venv\Scripts\python.exe -m pytest src/openradix_graph -q
    ```

4.  **Doctor Check**: Ensure your API keys are valid.
    ```bash
    $env:PYTHONPATH = "src"; .venv\Scripts\python.exe -m openradix_graph doctor
    ```
