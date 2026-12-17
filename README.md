# Week 02 — Multi-Model AI Chat Backend

**VisionSpark LMS | Sheet 5 – Mini-Lab & Weekly Deliverable**

A Python CLI backend demonstrating explicit provider selection, normalized responses, credential checks, fixture handling, isolated conversations and async streaming.

## Execution modes

- **Fixture mode:** deterministic local responses; no network and no API key required.
- **Live mode:** optional OpenAI or Gemini request, only after checking the relevant credential.

Tests use local fixtures and mocked network access. No live LLM inference is claimed for this evaluation.

## Structure

```text
week-02/
├── docs/architecture.md
├── fixtures/responses.json
├── samples/sample_cli_session.txt
├── src/
│   ├── __init__.py
│   ├── chat_backend.py
│   └── cli.py
├── tests/test_chat_backend.py
├── evaluation.csv
├── run_evaluation.py
├── requirements.txt
└── README.md
```

## Requirements and setup

- Python 3.9+
- pytest for tests
- Live adapters use standard-library `urllib`.

```powershell
python -m pip install -r requirements.txt
```

## Run CLI

```powershell
python -m src.cli
```

Choose `mock`, `openai`, or `gemini`. Type `exit` to quit. The default `CHAT_MODE` is `fixture`.

## Optional live mode

PowerShell:

```powershell
$env:CHAT_MODE = "live"
$env:OPENAI_API_KEY = "your-key"
$env:GEMINI_API_KEY = "your-key"
python -m src.cli
```

Set only the credential for the provider you intend to use. Never commit keys or `.env` files. Missing credentials raise a clear local configuration error before any network call.

## Tests and evaluation

```powershell
python -m pytest -v
python run_evaluation.py
```

The evaluation script executes each check and writes its **actual result** to `evaluation.csv`; it does not prefill pass statuses.

## Normalized result

```json
{
  "provider": "mock",
  "text": "Mock response: Hello",
  "finish_reason": "stop"
}
```

## Key observations

1. A normalized result contract keeps provider-specific response shapes out of the CLI.
2. API credentials belong on the backend/server, never in the client or public repository.
3. Separate conversation objects keep message histories isolated; interrupted streams must not be presented as complete responses.

## Limitations

- Fixture mode is deterministic and is the default evaluation path.
- Live mode requires valid credentials, network access, and provider account access.
- Conversation state is in memory only.
- Async streaming is simulated with a generator; provider-native streaming is not claimed to have been tested.
- Minimal text-only live adapters may need updates if provider APIs change.
