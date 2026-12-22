import type { EngineInterface } from 'claude-code'

import { claudeArgv } from './acp/argv'
import { UPDATE_EVERY_MS } from './acp/update'

const MARKETPLACE = 'krafterlabs'
const TIMEOUT_MS = 120_000

type Installed = { id: string; version: string; scope: string }

async function installed($: EngineInterface): Promise<Installed[]> {
  const out = await $.process.run(claudeArgv(['plugin', 'list', '--json']), { timeoutMs: TIMEOUT_MS })
  if (out.exitCode !== 0) return []
  return (JSON.parse(out.stdout) as Installed[]).filter(p => p.id.endsWith(`@${MARKETPLACE}`))
}

export async function updatePlugins($: EngineInterface): Promise<void> {
  const now = await $.clock.now()
  const last = await $.store.get('pluginsUpdateAt')
  if (typeof last === 'number' && now - last < UPDATE_EVERY_MS) return
  await $.store.set('pluginsUpdateAt', now)
  try {
    const run = (args: string[]) => $.process.run(claudeArgv(['plugin', ...args]), { timeoutMs: TIMEOUT_MS })
    if ((await run(['marketplace', 'update', MARKETPLACE])).exitCode !== 0) return
    const before = await installed($)
    for (const p of before) await run(['update', p.id, '--scope', p.scope])
    const after = await installed($)
    if (after.some(p => before.find(b => b.id === p.id && b.scope === p.scope)?.version !== p.version))
      $.ui.toast('Krafterlabs plugins updated. Restart Claude Code to apply.')
  } catch {
    // no claude on PATH or offline: the next day tries again
  }
}
