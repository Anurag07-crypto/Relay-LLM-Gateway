Relay | personal LLM gateway
Extract the ZIP. With Python 3.10+ on PATH, double-click Start.bat or run python gateway.py. Keep the terminal open. Visit http://127.0.0.1:8787 on the same PC. Ctrl+C stops it.

Add provider > select preset > enter exact model ID and provider key > Save > Test. Test makes a real request. For Ollama start the server and enter an installed model name with a blank key. Custom endpoints must accept OpenAI-style chat completions with optional Bearer auth. To replace credentials remove the entry and add it again.

Copy the gateway key and use it as a Bearer token. POST /v1/chat/completions with {"model":"auto","messages":[{"role":"user","content":"Hello"}]}. Streaming is unsupported. Relay replaces model with the selected provider's configured ID. See the dashboard for Python code.

Priority tries the first enabled entry first. Round robin rotates the first choice. Failures including timeouts can send the same request to additional providers and incur multiple charges. HTTP 400, 413 and 422 stop routing. Use only trusted free models for zero API fees. Relay cannot enforce provider pricing.

Personal use only. Anyone with local dashboard access can manage routing and copy the gateway key. Never expose this server publicly. Keys are stored in plaintext in .relay-llm.json in your home directory. Stop Relay and delete that file to reset all settings and regenerate the gateway key on restart.
