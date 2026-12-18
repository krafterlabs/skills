---
description: TypeScript hooks modules for Claude Code plugins
paths:
  - "plugins/*/hooks/**"
  - "plugins/*/types/**"
---

# Hooks modules for Claude Code plugins

A plugin that changes Claude Code's interface or behaviour does so through a hooks module that `hooks/hooks.json` lists under `modules`. The module exports a `register` function that subscribes to events with `on(event, matcher, hook)`. Every hook receives the engine interface `$`, the event `e` and a `next` function, and either calls `next` to let the rest of the chain run or answers for itself.

Keep all state that a drawing reads in `$.state` through `atom`, `read` and `update`, and declare each value in `types/index.d.ts` under the plugin's own name. Module-level variables are lost on hot reload, so use them only for handles such as timers. Never write state while rendering; write from a handler or another event. Anything that must survive across sessions, such as the band's on or off choice, goes in `$.store` as well.

Treat every external process as unreliable. Calls to the `acp` binary run with a short timeout, a failure keeps the last good values, and nothing in the module may throw into the render path. A feature that is switched off must make no external calls at all.

Tests sit beside the code as `*.test.ts` and `*.test.tsx` and run with `claude plugin test plugins/<name>`. Stub the engine calls the module makes, assert on the drawn tree through `ui.find`, and cover each surface the band supports. Run `claude plugin validate .` before pushing; it reads the module the way the engine will and reports every call the module makes.
