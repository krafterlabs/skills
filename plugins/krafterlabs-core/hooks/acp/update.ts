import type { EngineInterface } from 'claude-code'

import { acpArgv } from './argv'

export const UPDATE_EVERY_MS = 24 * 60 * 60 * 1000

export async function updateAcp($: EngineInterface): Promise<void> {
  const now = await $.clock.now()
  const last = await $.store.get('acpUpdateAt')
  if (typeof last === 'number' && now - last < UPDATE_EVERY_MS) return
  await $.store.set('acpUpdateAt', now)
  try {
    const out = await $.process.run(acpArgv(['update', '--json']), { timeoutMs: 120_000 })
    if (out.exitCode !== 0) return
    const res = JSON.parse(out.stdout)
    if (res.backup) $.ui.toast(`acp updated to ${res.to}`)
  } catch {
    // no acp, offline, or an acp too old for --json: the next day tries again
  }
}
