# Reporting security issues

Keep this single-user service on 127.0.0.1. Anyone who can access the local dashboard can manage connections and copy the gateway key. Never forward port 8787 or expose it through a public tunnel.

Keep ~/.relay-llm.json private. It contains plaintext secrets. If exposed, revoke affected provider credentials and replace them. Stop Relay and remove the configuration file to regenerate the gateway key on restart. This also clears all saved settings.

Do not post credentials, private prompts or configuration files in issues. Use a private vulnerability report if enabled, or request a private contact channel without disclosing the vulnerability.
