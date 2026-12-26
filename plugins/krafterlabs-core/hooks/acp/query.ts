import type { EngineInterface } from 'claude-code'

import type { Data } from '../../types'
import { acpArgv } from './argv'
import { parseQuota, parseState } from './parse'

const TIMEOUT_MS = 1500
const NOT_FOUND = 127

async function acp($: EngineInterface, args: string[]): Promise<{ exitCode: number; stdout: string }> {
  try {
    return await $.process.run(acpArgv(args), { timeoutMs: TIMEOUT_MS })
  } catch {
    return { exitCode: -1, stdout: '' }
  }
}

export async function poll($: EngineInterface, previous: Data | null): Promise<Data> {
  const [state, quota] = await Promise.all([acp($, ['state', '--json']), acp($, ['quota', 'status', '--json'])])
  const read = state.exitCode === 0 ? parseState(state.stdout) : null
  const rows = quota.exitCode === 0 ? parseQuota(quota.stdout) : null
  return {
    answer: read ? 'ok' : state.exitCode === NOT_FOUND ? 'missing' : 'failed',
    state: read ?? previous?.state ?? null,
    quota: rows ?? previous?.quota ?? [],
    at: read ? await $.clock.now() : (previous?.at ?? 0),
  }
}
