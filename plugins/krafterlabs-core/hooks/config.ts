import type { EngineInterface } from 'claude-code'

import type { Mode } from '../types'

const MODES: readonly Mode[] = ['on', 'off']

export const isMode = (v: unknown): v is Mode => MODES.includes(v as Mode)

export async function initialMode($: EngineInterface, options: { enabled?: boolean }): Promise<Mode> {
  const saved = await $.store.get('mode')
  if (isMode(saved)) return saved
  if (saved === 'fold') return 'off'
  return options.enabled === false ? 'off' : 'on'
}

export async function saveMode($: EngineInterface, mode: Mode): Promise<void> {
  await $.store.set('mode', mode)
}
