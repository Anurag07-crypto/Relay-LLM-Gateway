# Relay · v1.1

Run one local chat endpoint for multiple LLM providers. Use the dashboard to choose which model gets the first request and which ones can take over if it fails.

**[Download v1.1](https://github.com/Anurag07-crypto/Relay-LLM-Gateway/raw/refs/heads/main/downloads/Relay-v1.1.zip)** · [Release history](CHANGELOG.md) · [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md)

Adds Groq key validation, updated request headers and persistent error diagnostics for provider access failures.

## Quick start

1. Install Python 3.10 or newer. Extract the ZIP before launching. The server uses the Python standard library.
2. Double-click **Start.bat** on Windows or run `python gateway.py` from the extracted folder. Keep the terminal open.
3. Visit [the local dashboard](http://127.0.0.1:8787/). Select **Add provider** and choose Groq, Gemini, OpenRouter, Ollama, OpenAI or Custom.
4. Enter an exact model ID and a provider key. For local Ollama, use an installed model and leave the key blank. Custom providers need an OpenAI-compatible chat completions URL.
5. Select **Test**, then send a prompt in the playground. Tests make real requests. Copy the **gateway key** for your own app.

To upgrade, stop the old terminal with Ctrl+C, extract the new version separately and start it under the same OS account. Settings are shared across versions. Back up the configuration privately before switching.

## Call Relay from Python

Set the `RELAY_KEY` environment variable to the dashboard key. This example needs no SDK.

```python
import json
import os
from urllib.request import Request, urlopen

request = Request(
    "http://127.0.0.1:8787/v1/chat/completions",
    headers={
        "Authorization": "Bearer " + os.environ["RELAY_KEY"],
        "Content-Type": "application/json",
    },
    data=json.dumps({
        "model": "auto",
        "messages": [{"role": "user", "content": "Explain binary search."}],
    }).encode(),
)
with urlopen(request) as response:
    result = json.load(response)
print(result["relay_provider"])
print(result["choices"][0]["message"]["content"])
```

For OpenAI SDK clients use base URL `http://127.0.0.1:8787/v1` and disable streaming. Relay substitutes each provider’s saved model ID. Priority mode starts at the top of the enabled list. Round robin rotates the starting provider. HTTP 400, 413 and 422 stop fallback.

## Privacy and troubleshooting

- Keep Relay local. Settings and keys are stored in plaintext at `~/.relay-llm.json`. Never commit or share it.
- Enabled providers can receive the same prompt during fallback. External tools receive lookup inputs when used. Provider fees, rate limits and data policies apply.
- **401** — Check the gateway key and provider credentials separately.
- **403** — Check model access, project permissions and network restrictions. Two keys for the same restricted model can both fail.
- **503** — Check enabled providers individually with **Test**.
- **Port in use** — Stop any older Relay process before restarting.

## Tests

Run `python check.py` with port 8776 free. Tests use local fixtures and temporary settings. They do not verify live provider credentials or browser behavior.
