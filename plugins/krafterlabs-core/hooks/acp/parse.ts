import type { Agent, Quota, State, Ticket } from '../../types'

type Json = Record<string, unknown>

const NOISE = /\x1b\[[0-?]*[ -\/]*[@-~]|[\u0000-\u001f\u007f-\u009f\u2028-\u202e\u2066-\u2069]/g
const MAX_TEXT = 80

export const clean = (v: unknown): string =>
  typeof v === 'string' ? v.replace(NOISE, ' ').replace(/ +/g, ' ').trim().slice(0, MAX_TEXT) : ''

const parse = (text: string): unknown => {
  try {
    return JSON.parse(text)
  } catch {
    return null
  }
}

const isObject = (v: unknown): v is Json => typeof v === 'object' && v !== null && !Array.isArray(v)

const objects = (v: unknown): Json[] => (Array.isArray(v) ? v.filter(isObject) : [])

const time = (v: unknown): string | undefined =>
  typeof v === 'string' && !Number.isNaN(Date.parse(v)) ? v : undefined

const ticket = (t: Json): Ticket[] => {
  const id = clean(t.id)
  const state = clean(t.state)
  if (!id || !state) return []
  const a = isObject(t.activity) ? t.activity : null
  return [{
    id,
    name: clean(t.name),
    role: clean(t.role),
    state,
    startedAt: time(t.started_at),
    activity: a
      ? { state: clean(a.state), tool: clean(a.tool), isHeuristic: a.heuristic === true, since: time(a.since) }
      : undefined,
  }]
}

const agent = (a: Json): Agent[] => {
  const state = clean(a.state)
  if (!state) return []
  return [{ provider: clean(a.provider), folder: clean(a.folder), state, tool: clean(a.tool), since: time(a.since) }]
}

const anonymous = (count: unknown): Agent[] =>
  Array.from({ length: typeof count === 'number' && count > 0 ? Math.min(Math.floor(count), 999) : 0 }, () => ({
    provider: '',
    folder: '',
    state: 'unknown',
    tool: '',
  }))

export const parseState = (stdout: string): State | null => {
  const s = parse(stdout)
  if (!isObject(s)) return null
  const power = isObject(s.power) ? s.power : null
  return {
    tickets: objects(s.tickets).flatMap(ticket),
    agents: Array.isArray(s.agents) ? objects(s.agents).flatMap(agent) : anonymous(s.running_agents),
    isPaused: s.queue_paused === true,
    trouble: clean(s.degraded) || (power?.warn === true ? clean(power.detail) : ''),
  }
}

export const parseQuota = (stdout: string): Quota[] | null => {
  const rows = parse(stdout)
  if (!Array.isArray(rows)) return null
  return objects(rows).flatMap(r =>
    typeof r.percent === 'number' && clean(r.provider)
      ? [{
          provider: clean(r.provider),
          pool: clean(r.pool),
          percent: Math.round(r.percent),
          ceiling: typeof r.ceiling_pct === 'number' ? r.ceiling_pct : 0,
        }]
      : [],
  )
}
