---
name: example-skill
description: Greets a user and demonstrates the repo's skill layout (references, scripts, evals). Use when the user asks for a hello-world skill example, wants to see how skills in this repo are structured, or asks to run the example greeting script.
license: MIT
metadata:
  version: "0.1.0"
  author: krafterlabs
---

# Example skill

Demonstrates the standard skill layout.

## When to use
- The user asks for a hello-world skill example or wants the repo's skill structure explained.
- The user asks to run the example greeting script.

## Steps
1. Read [the reference](references/REFERENCE.md) for the layout conventions.
2. Run `python3 scripts/example.py --name "<user name>"` to print a greeting.
3. Report the script output to the user.

## Output
The greeting line printed by the script, plus a one-line pointer to the reference.

Bundled paths are relative to this skill's root.
