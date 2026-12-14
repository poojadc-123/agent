# crewai-assistant

A small CrewAI agent for testing the NHI Registry. Its model calls go through the AI Gateway
with the identity that the registry issues.

## Run

1. Register the agent in the NHI Registry and download the identity JSON and private key.
2. Create `nht.ini` with an `[agent.crewai_assistant]` section that points to both files.
3. Run:

```bash
pip install -e .
PTY_NHT_CONFIG=/abs/path/to/nht.ini crewai-assistant "What is the status of claim 1001?"
```

`PTY_MODEL` selects the gateway model (default `claude-haiku-4-5`).
