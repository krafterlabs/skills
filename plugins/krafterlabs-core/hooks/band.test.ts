import { expect, test } from 'claude-code/testing'

import { acpArgv, dashboardArgv } from './acp/argv'
import { counts, ceilings, readings } from './acp/parse'
import { isStale, levelOf, nearest } from './band/severity'

test('severity follows the ceiling', () => {
  expect(levelOf(50, 80)).toBe('calm')
  expect(levelOf(56, 80)).toBe('warning')
  expect(levelOf(80, 80)).toBe('alarm')
  expect(levelOf(99, 0)).toBe('warning')
})

test('nearest picks the two closest to their ceilings, skipping off providers', () => {
  const rows = nearest([
    { name: 'claude', percent: 70, ceiling: 80, isOff: false },
    { name: 'codex', percent: 60, ceiling: 100, isOff: false },
    { name: 'gemini', percent: 90, ceiling: 0, isOff: false },
    { name: 'agy', percent: 99, ceiling: 100, isOff: true },
  ])
  expect(rows.map(r => r.name)).toEqual(['gemini', 'claude'])
  expect(nearest([])).toEqual([])
})

test('counts splits running tasks from other sessions; bad json is null', () => {
  const state = JSON.stringify({
    tickets: [{ state: 'running' }, { state: 'closed' }, { state: 'running' }],
    running_agents: 1,
  })
  expect(counts(state)).toEqual({ tasks: 2, sessions: 1 })
  expect(counts(JSON.stringify({ tickets: [] }))).toEqual({ tasks: 0, sessions: 0 })
  expect(counts('nope')).toBeNull()
})

test('readings take the highest pool per provider and join ceilings', () => {
  const known = ceilings(JSON.stringify({ providers: { claude: { quota_ceiling_pct: 80, enabled: null }, agy: { enabled: false } } }))
  const list = readings(JSON.stringify([
    { provider: 'claude', percent: 40, pool: 'a' },
    { provider: 'claude', percent: 70, pool: 'b' },
  ]), known)
  expect(list).toEqual([{ name: 'claude', percent: 70, ceiling: 80, isOff: false }])
  expect(known.agy?.isOff).toBe(true)
  expect(readings('x', known)).toBeNull()
})

test('stale after a minute', () => {
  expect(isStale(0, 59_000)).toBe(false)
  expect(isStale(0, 61_000)).toBe(true)
})

test('real acp output (captured 2026-12-17): claude week 71% of a 90 ceiling is a warning', () => {
  const cfg = JSON.stringify({ providers: { agy: { quota_ceiling_pct: 0, enabled: null }, claude: { quota_ceiling_pct: 90, enabled: null }, codex: { quota_ceiling_pct: 90, enabled: null }, gemini: { quota_ceiling_pct: 0, enabled: false } } })
  const quota = JSON.stringify([
    { percent: 4, pool: 'five_hour', provider: 'claude' },
    { percent: 71, pool: 'seven_day', provider: 'claude' },
  ])
  const rows = nearest(readings(quota, ceilings(cfg)) ?? [])
  expect(rows).toEqual([{ name: 'claude', percent: 71, level: 'warning' }])
  const state = JSON.stringify({ tickets: [{ state: 'closed' }, { state: 'dropped' }], native: [{ running: 0 }], terminals: [] })
  expect(counts(state)).toEqual({ tasks: 0, sessions: 0 })
})

test('acp runs with ~/.local/bin on PATH and its args passed as words', () => {
  const argv = acpArgv(['state', '--json'])
  expect(argv.slice(0, 2)).toEqual(['sh', '-c'])
  expect(argv[2]).toContain('$HOME/.local/bin')
  expect(argv.slice(3)).toEqual(['acp', 'state', '--json'])
})

test('the dashboard button asks acp to start the dashboard and open it', () => {
  expect(dashboardArgv()).toEqual([...acpArgv(['dashboard', '--ensure', '--open'])])
  expect(dashboardArgv().at(-3)).toBe('dashboard')
})
