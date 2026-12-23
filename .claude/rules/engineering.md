---
paths:
  - "**"
---

# Engineering

One reason to change per module. Extend by adding a module, not by adding branches to an existing one. Depend on small interfaces owned by the caller. Keep I/O at the edges. Change behaviour with a test that fails without the change, following `.claude/rules/python-tooling-and-tests.md`.

Never add comments that restate the code. Intent lives in names, types and these rules. Never add a dependency without need. Never skip, disable or loosen a check to get CI green.

Never commit secrets.
