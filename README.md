# Relay · v2.0

Run one local chat endpoint for multiple LLM providers. Use the dashboard to choose which model gets the first request and which ones can take over if it fails.

**[Download v2.0](https://github.com/Anurag07-crypto/Relay-LLM-Gateway/raw/refs/heads/main/downloads/Relay-v2.0.zip)** · [Release history](CHANGELOG.md) · [Security](SECURITY.md) · [Contributing](CONTRIBUTING.md)

Adds live context from Open-Meteo, Tavily, NewsAPI and explicitly invoked read-only MCP tools.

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

## Live context

Enable **Auto lookup** to match keywords in the last user message. Explicit commands work even when automatic matching is off. Only one tool runs per turn.

| Prompt | Connection |
| --- | --- |
| `/weather Ghaziabad` | [Open-Meteo](https://open-meteo.com/) without a key |
| `/web latest Python release` | [Tavily](https://app.tavily.com/) |
| `/news Indian startups` | [NewsAPI](https://newsapi.org/) or Tavily |
| `/docs FastAPI routing` | A configured MCP alias named docs |
| `/off Explain recursion` | Skip retrieval |

For MCP, register a trusted Streamable HTTP endpoint, the exact tool name, and a text parameter such as `query`. You can also send `/docs {"query":"FastAPI"}`. Use read-only credentials. Tool annotations cannot guarantee safety. Anyone with the gateway key can invoke configured tools.

Look for `relay_context` in enriched responses. Verify dates and linked sources. Failed lookups return HTTP 424. See the [tool guide](Guide.txt) for limits and configuration.

## Privacy and troubleshooting

- Keep Relay local. Settings and keys are stored in plaintext at `~/.relay-llm.json`. Never commit or share it.
- Enabled providers can receive the same prompt during fallback. External tools receive lookup inputs when used. Provider fees, rate limits and data policies apply.
- **401** — Check the gateway key and provider credentials separately.
- **403** — Check model access, project permissions and network restrictions. Two keys for the same restricted model can both fail.
- **503** — Check enabled providers individually with **Test**.
- **Port in use** — Stop any older Relay process before restarting.

## Tests

Run `python check.py` with port 8776 free. Tests use local fixtures and temporary settings. They do not verify live provider credentials or browser behavior.
