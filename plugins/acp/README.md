# <img src=".claude-plugin/icon.png" alt="" width="28"> acp

Two skills for Claude Code that teach an agent to take part in ACP (agent control plane) work. `acp-orchestrator` delegates with `acp launch` and reads the exit codes. `acp-worker` enrolls, reads a brief and reports with evidence.

Installed for you by `acp setup -g` when `claude` is on your `PATH`. By hand:

```
claude plugin marketplace add krafterlabs/skills
claude plugin install acp@krafterlabs
```

The skills are `/acp:acp-orchestrator` and `/acp:acp-worker`. The `acp` binary comes from [agent-control-plane](https://github.com/krafterlabs/agent-control-plane). The same text is embedded in `acp` for Gemini, Cursor and Codex; when you change one, change both.
