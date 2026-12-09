# claims-assistant (NHI Registry POC test agent)

A LangGraph workflow (`triage -> customer/refund specialist -> respond`) with two nested specialist
agents built with `create_agent` and two `@tool` tools. Every LLM call and every tool call goes
through Federated Guardrails (FG) with a short-lived access token.

The agent proves its identity with `private_key_jwt`: it signs a client assertion with its own
private key. The NHI Registry stores only the public key. No shared secret exists.

1. Scan the repository and register the agent in the NHI Registry.
2. Issue the identity (upload your public JWK, or let the registry generate a key pair once).
3. Save `pty-nhi-<NHI ID>.json` (not secret) and `pty-nhi-<NHI ID>-key.pem` (secret) in this folder.
   Never commit the key. In Kubernetes, mount both from a Secret.
4. `uv sync`
5. `uv run claims-assistant "Customer C-1001 wants a refund of 40 dollars for order O-77"`

Environment:

- `SSL_CERT_FILE`: CA bundle that trusts the PPC gateway certificate.
- `PTY_PPC_URL`: optional base URL override, for example `https://<fqdn>:9443` through an SSH tunnel.
- `PTY_AGENT_CONFIG`, `PTY_AGENT_KEY_FILE`: optional file locations. Without them, the SDK uses the one
  `pty-nhi-*.json` in the current folder or a parent folder. If there are several, set `PTY_AGENT_CONFIG`.
  The key default is `pty-nhi-<NHI ID>-key.pem` next to the config file.
