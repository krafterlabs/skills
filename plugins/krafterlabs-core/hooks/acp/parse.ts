import type { Reading } from '../band/severity'

type Json = Record<string, unknown>

const parse = (text: string): Json | Json[] | null => {
  try {
    return JSON.parse(text)
  } catch {
    return null
  }
}

export const counts = (stdout: string): { tasks: number; sessions: number } | null => {
  const state = parse(stdout) as Json | null
  if (!state || Array.isArray(state)) return null
  const tickets = Array.isArray(state.tickets) ? (state.tickets as Json[]) : []
  return {
    tasks: tickets.filter(t => t.state === 'running').length,
    sessions: typeof state.running_agents === 'number' ? state.running_agents : 0,
  }
}

export const ceilings = (stdout: string): Record<string, { ceiling: number; isOff: boolean }> => {
  const cfg = parse(stdout) as Json | null
  const providers = (cfg && !Array.isArray(cfg) ? cfg.providers : null) as Record<string, Json> | null
  const out: Record<string, { ceiling: number; isOff: boolean }> = {}
  for (const [name, p] of Object.entries(providers ?? {})) {
    out[name] = {
      ceiling: typeof p.quota_ceiling_pct === 'number' ? p.quota_ceiling_pct : 0,
      isOff: p.enabled === false,
    }
  }
  return out
}

export const readings = (
  stdout: string,
  known: Record<string, { ceiling: number; isOff: boolean }>,
): Reading[] | null => {
  const rows = parse(stdout)
  if (!Array.isArray(rows)) return null
  const top = new Map<string, number>()
  for (const r of rows as Json[]) {
    if (typeof r.provider !== 'string' || typeof r.percent !== 'number') continue
    top.set(r.provider, Math.max(top.get(r.provider) ?? 0, r.percent))
  }
  return [...top].map(([name, percent]) => ({
    name,
    percent,
    ceiling: known[name]?.ceiling ?? 0,
    isOff: known[name]?.isOff ?? false,
  }))
}
