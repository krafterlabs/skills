import type { Agent, Data, Line, Model, Quota, State, Ticket, Warning } from '../../types'

export const STALE_MS = 60_000
export const MAX_LINES = 3
const QUOTA_MARGIN = 10
const TROUBLE_MAX = 48
const NEEDS_STATES = ['reported', 'blocked', 'uncertain']
const POOLS: Record<string, string> = { five_hour: '5h', seven_day: 'week', seven_day_sonnet: 'week (Sonnet)' }

export const age = (ms: number): string => {
  const minutes = Math.floor(ms / 60_000)
  if (minutes < 1) return '<1m'
  if (minutes < 60) return `${minutes}m`
  const hours = Math.floor(minutes / 60)
  return hours < 48 ? `${hours}h` : `${Math.floor(hours / 24)}d`
}

const since = (at: string | undefined, now: number): string => (at ? age(now - Date.parse(at)) : '')

const asking = (tool: string, isHeuristic: boolean): string =>
  isHeuristic ? 'asking?' : tool ? `asks to use ${tool}` : 'asking for permission'

const isAsking = (t: Ticket): boolean => t.activity?.state === 'waiting_input'

const needsYou = (t: Ticket): boolean =>
  NEEDS_STATES.includes(t.state) || (t.state === 'running' && isAsking(t))

const ticketLine = (t: Ticket, now: number): Line => {
  const isNeed = needsYou(t)
  const what = isAsking(t)
    ? asking(t.activity!.tool, t.activity!.isHeuristic)
    : t.state === 'reported'
      ? 'report ready'
      : t.state === 'running'
        ? ({ working: 'working', idle: 'idle' }[t.activity?.state ?? ''] ?? 'running')
        : t.state
  return { mark: isNeed ? '!' : '●', name: t.name || t.role || t.id, what, age: since(t.activity?.since ?? (t.state === 'running' ? t.startedAt : undefined), now), isNeed }
}

const agentLine = (a: Agent, now: number): Line => {
  const isNeed = a.state === 'waiting_input'
  return {
    mark: isNeed ? '!' : '●',
    name: a.folder || a.provider,
    what: isNeed ? asking(a.tool, false) : a.state === 'unknown' ? 'no activity yet' : a.state,
    age: since(a.since, now),
    isNeed,
  }
}

const rows = (state: State, now: number) => {
  const tickets = state.tickets.filter(t => needsYou(t) || t.state === 'running')
  const agents = state.agents.filter(a => a.state !== 'idle')
  const isQuiet = (a: Agent) => a.state === 'unknown' && !a.folder
  const named = [...tickets.map(t => ticketLine(t, now)), ...agents.filter(a => !isQuiet(a)).map(a => agentLine(a, now))]
  named.sort((a, b) => Number(b.isNeed) - Number(a.isNeed))
  const quiet = agents.filter(isQuiet).length
  const needs = named.filter(l => l.isNeed).length
  const running = named.length - needs + quiet
  if (quiet > 0 && named.length < MAX_LINES) {
    named.push({ mark: '●', name: `${quiet} ${quiet === 1 ? 'session' : 'sessions'}`, what: 'no activity yet', age: '', isNeed: false })
    return { needs, running, lines: named, more: 0 }
  }
  return { needs, running, lines: named.slice(0, MAX_LINES), more: Math.max(0, named.length - MAX_LINES) + quiet }
}

const poolLabel = (pool: string): string => POOLS[pool] ?? pool

export const warningOf = (state: State, quota: Quota[]): Warning | null => {
  const [worst] = quota
    .filter(q => q.ceiling > 0 && q.percent >= q.ceiling - QUOTA_MARGIN)
    .sort((a, b) => b.percent - b.ceiling - (a.percent - a.ceiling))
  if (worst) {
    const text = `△ ${poolLabel(worst.pool)} ${worst.percent}%`
    return { text, short: text, tone: worst.percent >= worst.ceiling ? 'error' : 'warning', isQuota: true }
  }
  if (state.isPaused) return { text: '‖ Queue paused', short: '‖ paused', tone: 'warning', isQuota: false }
  if (!state.trouble) return null
  const head = state.trouble.split(/[:;]/)[0]!
  const text = head.length > TROUBLE_MAX ? `${head.slice(0, TROUBLE_MAX - 1)}…` : head
  return { text: `△ ${text}`, short: '△ degraded', tone: 'warning', isQuota: false }
}

export const modelOf = (data: Data, now: number): Model => {
  const empty = { offlineAge: '', needs: 0, running: 0, warning: null, lines: [], more: 0 }
  if (data.answer === 'missing') return { ...empty, kind: 'missing' }
  const isStale = data.answer !== 'ok' && now - data.at > STALE_MS
  if (!data.state || isStale) return { ...empty, kind: 'offline', offlineAge: data.state ? age(now - data.at) : '' }
  return { kind: 'ready', offlineAge: '', warning: warningOf(data.state, data.quota), ...rows(data.state, now) }
}

export const alertsOf = (data: Data): Map<string, string> => {
  const out = new Map<string, string>()
  for (const t of data.state?.tickets ?? []) {
    const name = t.name || t.role || t.id
    if (t.state === 'blocked') out.set(`blocked:${t.id}`, `${name} is blocked`)
    else if (needsYou(t) && isAsking(t))
      out.set(`asking:${t.id}`, `${name}: ${asking(t.activity!.tool, t.activity!.isHeuristic)}`)
  }
  for (const q of data.quota) {
    if (q.ceiling > 0 && q.percent >= q.ceiling)
      out.set(`quota:${q.provider}:${q.pool}`, `${q.provider} ${poolLabel(q.pool)} quota at ${q.percent}%, at its ceiling`)
  }
  return out
}
