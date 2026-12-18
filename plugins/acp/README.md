# acp

The `acp-driver` skill for Claude Code. It teaches an agent to take part in ACP (agent control plane) work: enroll as a driver or orchestrator, read a brief, report with evidence, delegate with `acp launch`, and read the exit codes.

Installed for you by `acp setup -g` when `claude` is on your `PATH`. By hand:

```
claude plugin marketplace add krafterlabs/skills
claude plugin install acp@krafterlabs
```

The skill is `/acp:acp-driver`. The `acp` binary comes from [agent-control-plane](https://github.com/krafterlabs/agent-control-plane). The same text is embedded in `acp` for Gemini, Cursor and Codex; when you change one, change both.
