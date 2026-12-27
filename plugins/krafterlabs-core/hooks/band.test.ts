import { expect, test } from 'claude-code/testing'

import type { Data, State, Ticket } from '../types'
import { acpArgv, dashboardArgv } from './acp/argv'
import { clean, parseQuota, parseState } from './acp/parse'
import { age, alertsOf, modelOf, warningOf } from './band/model'
import { fit, layout } from './band/render'

const NOW = Date.parse('2026-12-26T12:00:00Z')
const ago = (minutes: number) => new Date(NOW - minutes * 60_000).toISOString()
const run = (id: string, extra: Partial<Ticket> = {}): Ticket => ({ id, name: id, role: '', state: 'running', ...extra })
const asking = (tool = '', isHeuristic = false) => ({ state: 'waiting_input', tool, isHeuristic, since: ago(4) })
const state = (extra: Partial<State> = {}): State => ({ tickets: [], agents: [], isPaused: false, trouble: '', ...extra })
const data = (extra: Partial<State> = {}, more: Partial<Data> = {}): Data => ({
  answer: 'ok', state: state(extra), quota: [], at: NOW, ...more,
})
const agent = (stateName: string, folder = '') => ({ provider: 'claude', folder, state: stateName, tool: '' })
const quota = (percent: number, pool = 'five_hour', ceiling = 90) => ({ provider: 'claude', pool, percent, ceiling })

test('needs-you is asking, reported, blocked and uncertain; failed and stale do not count', () => {
  const m = modelOf(data({ tickets: [
    run('a', { activity: asking('Bash') }),
    { id: 'b', name: '', role: '', state: 'reported' },
    { id: 'c', name: 'c', role: '', state: 'blocked', startedAt: ago(130) },
    { id: 'd', name: 'd', role: '', state: 'uncertain' },
    { id: 'e', name: 'e', role: '', state: 'failed' },
    { id: 'f', name: 'f', role: '', state: 'stale' },
    run('g'),
  ] }), NOW)
  expect([m.needs, m.running, m.more]).toEqual([4, 1, 2])
  expect(m.lines.map(l => `${l.mark} ${l.name} ${l.what} ${l.age}`)).toEqual([
    '! a asks to use Bash 4m', '! b report ready ', '! c blocked ',
  ])
})

test('asking says what ACP knows: the tool, permission, or a guess', () => {
  const what = (a: ReturnType<typeof asking>) => modelOf(data({ tickets: [run('a', { activity: a })] }), NOW).lines[0]!.what
  expect(what(asking('Bash'))).toBe('asks to use Bash')
  expect(what(asking())).toBe('asking for permission')
  expect(what(asking('', true))).toBe('asking?')
})

test('agents count with tickets: waiting needs you, working and unknown run, idle does not', () => {
  const m = modelOf(data({
    tickets: [run('t', { startedAt: ago(12), activity: { state: 'working', tool: '', isHeuristic: false } })],
    agents: [agent('idle', 'z'), agent('working', 'web'), agent('unknown'), agent('unknown'), agent('waiting_input', 'api')],
  }), NOW)
  expect([m.needs, m.running]).toEqual([1, 4])
  expect(m.lines.map(l => `${l.name}:${l.what}:${l.age}`)).toEqual([
    'api:asking for permission:', 't:working:12m', 'web:working:',
  ])
  expect(m.more).toBe(2)
})

test('agents with no activity and no folder fold into one line', () => {
  const m = modelOf(data({ agents: [agent('unknown'), agent('unknown')] }), NOW)
  expect(m.lines).toEqual([{ mark: '●', name: '2 sessions', what: 'no activity yet', age: '', isNeed: false }])
  expect([m.running, m.more]).toEqual([2, 0])
})

test('an older acp without agents counts running_agents', () => {
  const parsed = parseState(JSON.stringify({ tickets: [], running_agents: 2 }))!
  expect(modelOf(data(parsed), NOW).running).toBe(2)
})

test('one warning: quota near the ceiling, else paused queue, else degraded or power', () => {
  const bad = state({ isPaused: true, trouble: 'activity unavailable: disk' })
  expect(warningOf(bad, [quota(79)])?.text).toBe('‖ Queue paused')
  expect(warningOf(bad, [quota(80)])).toMatchObject({ text: '△ 5h 80%', tone: 'warning' })
  expect(warningOf(bad, [quota(85), quota(92, 'seven_day')])).toMatchObject({ text: '△ week 92%', tone: 'error' })
  expect(warningOf(state({ trouble: bad.trouble }), [quota(99, 'five_hour', 0)])?.text).toBe('△ activity unavailable')
  expect(warningOf(state(), [])).toBeNull()
  const power = parseState(JSON.stringify({ degraded: '', power: { warn: true, detail: 'on battery with keep_awake auto: sleep pauses' } }))!
  expect(warningOf(power, [])?.text).toBe('△ on battery with keep_awake auto')
  expect(parseState(JSON.stringify({ power: { warn: false, detail: 'on AC power' } }))!.trouble).toBe('')
})

test('not installed, offline with no data, and stale after a minute', () => {
  expect(modelOf(data({}, { answer: 'missing' }), NOW).kind).toBe('missing')
  expect(modelOf({ answer: 'failed', state: null, quota: [], at: 0 }, NOW)).toMatchObject({ kind: 'offline', offlineAge: '' })
  expect(modelOf(data({}, { answer: 'failed', at: NOW - 59_000 }), NOW).kind).toBe('ready')
  expect(modelOf(data({}, { answer: 'failed', at: NOW - 120_000 }), NOW)).toMatchObject({ kind: 'offline', offlineAge: '2m' })
})

test('ages are short', () => {
  expect([age(-5), age(59_000), age(4 * 60_000), age(2 * 3_600_000), age(72 * 3_600_000)]).toEqual(['<1m', '<1m', '4m', '2h', '3d'])
})

test('bad data is skipped, unknown states show as text, control characters are stripped', () => {
  const parsed = parseState(JSON.stringify({
    tickets: [null, 5, { state: 'running' }, { id: 'x' }, { id: 'ok', state: 'running', name: '\u001b[31mred\u001b[0m\nname', started_at: 'soon', activity: 7 }],
    agents: ['no', {}, { state: 'thinking', folder: 'f' }],
  }))!
  expect(parsed.tickets.map(t => [t.name, t.startedAt, t.activity])).toEqual([['red name', undefined, undefined]])
  expect(modelOf(data(parsed), NOW).lines.map(l => l.what)).toEqual(['running', 'thinking'])
  expect(parseState('nope')).toBeNull()
  expect(parseState('[]')).toBeNull()
  expect(parseQuota('{}')).toBeNull()
  expect(parseQuota(JSON.stringify([1, { provider: 'claude' }, { provider: 'claude', percent: 71, pool: 'seven_day', ceiling_pct: 90 }]))).toEqual([quota(71, 'seven_day')])
  expect(clean('a\u202eb\u0007c')).toBe('a b c')
})

test('alerts: a ticket asking or blocked, and quota at the ceiling', () => {
  const alerts = alertsOf(data({ tickets: [run('a', { activity: asking('Bash') }), { id: 'b', name: 'b', state: 'blocked' }, run('c')] }, { quota: [quota(90), quota(89, 'seven_day')] }))
  expect([...alerts.values()]).toEqual(['a: asks to use Bash', 'b is blocked', 'claude 5h quota at 90%, at its ceiling'])
})

test('narrow terminals drop the quota warning, then shorten the words', () => {
  const m = modelOf(data({ tickets: [run('a', { activity: asking() }), run('b'), run('c'), run('d'), run('e')] }, { quota: [quota(91)] }), NOW)
  const text = (columns: number) => {
    const row = fit(m, false, columns)
    return [...row.parts.map(p => p.text), row.warning?.text ?? '-', row.dashboard].join('|')
  }
  expect(text(105)).toBe('! 1 needs you|● 4 running|△ 5h 91%|Dashboard ↗')
  expect(text(60)).toBe('! 1 needs you|● 4 running|-|Dashboard ↗')
  expect(text(55)).toBe('! 1 need|● 4 run|-|Dash ↗')
  const paused = modelOf(data({ isPaused: true }), NOW)
  expect(fit(paused, false, 100).warning?.text).toBe('‖ Queue paused')
  expect(fit(paused, false, 45).warning?.text).toBe('‖ paused')
})

test('narrow details drop the time, then shorten the text', () => {
  const lines = modelOf(data({ tickets: [run('a-rather-long-ticket-name', { startedAt: ago(4), activity: asking() })] }), NOW).lines
  expect(layout(lines, 2, undefined).age).toBe(2)
  expect(layout(lines, 2, 100).age).toBe(2)
  const narrow = layout(lines, 2, 40)
  expect(narrow.age).toBe(0)
  expect(3 + narrow.name + 2 + narrow.what + 2 + '+2 more'.length <= 40).toBe(true)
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

test('a reported ticket shows no time, because ACP sends none for that state', () => {
  const started = new Date(0).toISOString()
  const state = parseState(JSON.stringify({ tickets: [{ id: 't', state: 'reported', started_at: started }] }))
  const m = modelOf({ answer: 'ok', state, quota: [], at: 0 }, 3_600_000)
  expect(m.lines[0]?.age).toBe('')
})

test('at any width the row drops words and then buttons, keeping the counts', () => {
  const paused = modelOf(data({ isPaused: true, tickets: [run('a', { activity: asking() }), run('b')] }), NOW)
  const at40 = fit(paused, false, 40)
  expect([at40.parts.length, at40.warning, at40.details]).toEqual([2, null, null])
  expect(fit(paused, false, 30).dashboard).toBe(null)
})
