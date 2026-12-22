import type { EngineInterface } from 'claude-code'

import type { Snapshot } from '../../types'
import { nearest } from '../band/severity'
import { acpArgv } from './argv'
import { ceilings, counts, readings } from './parse'

const TIMEOUT_MS = 1500
const CONFIG_EVERY_MS = 60_000

let known: ReturnType<typeof ceilings> = {}
let knownAt = 0

async function acp($: EngineInterface, args: string[]): Promise<string | null> {
  try {
    const out = await $.process.run(acpArgv(args), { timeoutMs: TIMEOUT_MS })
    return out.exitCode === 0 ? out.stdout : null
  } catch {
    return null
  }
}

export async function poll($: EngineInterface, previous: Snapshot | null): Promise<Snapshot> {
  const now = await $.clock.now()
  if (now - knownAt > CONFIG_EVERY_MS) {
    const cfg = await acp($, ['config', 'show', '--effective', '--json'])
    if (cfg) {
      known = ceilings(cfg)
      knownAt = now
    }
  }
  const [state, quota] = await Promise.all([
    acp($, ['state', '--json']),
    acp($, ['quota', 'status', '--json']),
  ])
  const running = state === null ? null : counts(state)
  const list = quota === null ? null : readings(quota, known)
  if (running === null && list === null) {
    return { tasks: previous?.tasks ?? 0, sessions: previous?.sessions ?? 0, rows: previous?.rows ?? [], at: previous?.at ?? 0, isOk: false }
  }
  return {
    tasks: running?.tasks ?? previous?.tasks ?? 0,
    sessions: running?.sessions ?? previous?.sessions ?? 0,
    rows: list === null ? (previous?.rows ?? []) : nearest(list),
    at: now,
    isOk: true,
  }
}
