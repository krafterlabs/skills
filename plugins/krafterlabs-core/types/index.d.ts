export type Mode = 'on' | 'off'

export type Ticket = {
  id: string
  name: string
  role: string
  state: string
  startedAt?: string
  activity?: { state: string; tool: string; isHeuristic: boolean; since?: string }
}
export type Agent = { provider: string; folder: string; state: string; tool: string; since?: string }
export type State = { tickets: Ticket[]; agents: Agent[]; isPaused: boolean; trouble: string }
export type Quota = { provider: string; pool: string; percent: number; ceiling: number }
export type Data = { answer: 'ok' | 'failed' | 'missing'; state: State | null; quota: Quota[]; at: number }

export type Line = { mark: string; name: string; what: string; age: string; isNeed: boolean }
export type Warning = { text: string; short: string; tone: 'warning' | 'error' | undefined; isQuota: boolean }
export type Model = {
  kind: 'ready' | 'offline' | 'missing'
  offlineAge: string
  needs: number
  running: number
  warning: Warning | null
  lines: Line[]
  more: number
}

declare module 'claude-code' {
  interface PluginState {
    'krafterlabs-core': { mode: Mode; details: boolean; data: Data | null; model: Model | null }
  }
}
