# Commercial LLM API architecture and credential boundary

```text
+-----------------------+
| Client / CLI          |
| collects input        |
| displays result       |
| holds no API secret   |
+-----------+-----------+
            | user message / normalized result
            v
+-------------------------------+
| Application Server / Backend  |
| provider selector             |
| conversation state            |
| validation and normalization  |
| API key loaded from env       |
+---------------+---------------+
                | authenticated request
                v
+-------------------------------+
| Provider boundary             |
| OpenAI API OR Gemini API      |
| model inference / response    |
+-------------------------------+
```

**API key location:** the application server/backend process, loaded from `OPENAI_API_KEY` or `GEMINI_API_KEY`. Never embed keys in the client, source code, logs, or Git commits.

**Authentication sequence:** select provider → validate provider name → check credential locally in live mode → if missing, raise a local `ConfigurationError` without network access → send request only after validation → normalize provider response.

Fixture mode is local and does not call a network endpoint.
