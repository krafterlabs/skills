import { expect, test } from 'claude-code/testing'

const NOW = Date.parse('2026-12-26T12:00:00Z')

type World = {
  now: number
  state?: object | string
  quota?: object[]
  code: number
  saved: Record<string, unknown>
  toasts: string[]
  argvs: string[][]
}

const world = (extra: Partial<World> = {}): World => ({ now: NOW, code: 0, saved: {}, toasts: [], argvs: [], ...extra })

const stubs = (on: any, w: World) => {
  on('session.start', (_: unknown, e: unknown) => e)
  on('clock.now', () => ({ value: w.now }))
  on('clock.every', () => ({ value: { cancel: () => {} } }))
  on('store.get', (_: unknown, e: { key: string }) => ({ value: w.saved[e.key] }))
  on('store.set', (_: unknown, e: { key: string; value: unknown }) => {
    w.saved[e.key] = e.value
    return { value: undefined }
  })
  on('command.register', () => ({ value: undefined }))
  on('ui.toast', (_: unknown, e: { text: string }) => {
    w.toasts.push(e.text)
    return { value: undefined }
  })
  on('process.run', (_: unknown, e: { argv: string[] }) => {
    w.argvs.push(e.argv.slice(4))
    const answer = e.argv[4] === 'state' ? w.state : e.argv[4] === 'quota' ? w.quota : undefined
    const stdout = typeof answer === 'string' ? answer : answer ? JSON.stringify(answer) : ''
    return { value: { exitCode: w.code || (answer ? 0 : 1), stdout, stderr: '' } }
  })
}

const settle = () => new Promise(r => setTimeout(r, 50))

const start = async ($: any) => {
  await $.session.start({ source: 'startup', cwd: '/tmp' } as never)
  await settle()
}

const poll = async ($: any) => {
  await $.command.run({ command: 'krafterlabs-core:band', args: 'off' })
  await $.command.run({ command: 'krafterlabs-core:band', args: 'on' })
  await settle()
}

const stop = async ($: any, ui: any) => {
  await $.command.run({ command: 'krafterlabs-core:band', args: 'off' })
  await ui.unmount()
}

const band = (surface: string, bodyColumns = 120) =>
  ({ plugin: 'krafterlabs-core', surface, component: 'AbovePrompt', props: { hasSurvey: false, bodyColumns } }) as never

const BUSY = {
  running_agents: 1,
  queue_paused: false,
  agents: [{ provider: 'claude', folder: 'docs', state: 'working', since: '2026-12-26T11:58:00Z' }],
  tickets: [
    { id: 't1', name: 'add-tests', state: 'running', started_at: '2026-12-26T11:48:00Z', activity: { state: 'working' } },
    { id: 't2', name: 'fix-ui', state: 'running', activity: { state: 'waiting_input', tool: 'Bash', since: '2026-12-26T11:56:00Z' } },
  ],
}

const text = async (ui: any, pattern: RegExp) => ui.find({ type: 'Text', text: pattern })

for (const surface of ['terminal', 'desktop'] as const) {
  test(`${surface}: one closed row with counts and Details, Dashboard, hide`, async ($, on) => {
    const w = world({ state: BUSY, quota: [{ provider: 'claude', pool: 'five_hour', percent: 40, ceiling_pct: 90 }] })
    stubs(on, w)
    await start($)
    const ui = await $.ui.mount(band(surface))
    expect(await text(ui, /^! 1 needs you$/)).toBeDefined()
    expect(await text(ui, /^● 2 running$/)).toBeDefined()
    expect(await text(ui, /%|fix-ui/)).toBeUndefined()
    expect((await ui.findAll({ type: 'Button' })).map((b: any) => b.props.label)).toEqual(['Details', 'Dashboard ↗', '✕'])
    expect(w.argvs.some(a => a[0] === 'config')).toBe(false)
    await stop($, ui)
  })

  test(`${surface}: Details opens at most three lines and is remembered`, async ($, on) => {
    const w = world({ state: BUSY })
    stubs(on, w)
    await start($)
    const ui = await $.ui.mount(band(surface))
    await ui.press({ type: 'Button', key: 'details' })
    expect(w.saved.details).toBe(true)
    expect(await text(ui, /! fix-ui/)).toBeDefined()
    expect(await text(ui, /^asks to use Bash$/)).toBeDefined()
    expect(await text(ui, /● add-tests/)).toBeDefined()
    expect(await text(ui, /● docs/)).toBeDefined()
    expect(await text(ui, /^12m$/)).toBeDefined()
    await ui.press({ type: 'Button', key: 'details' })
    expect(w.saved.details).toBe(false)
    expect(await text(ui, /fix-ui/)).toBeUndefined()
    await stop($, ui)
  })

  test(`${surface}: Details saved open starts open`, async ($, on) => {
    stubs(on, world({ state: BUSY, saved: { details: true } }))
    await start($)
    const ui = await $.ui.mount(band(surface))
    expect(await text(ui, /! fix-ui/)).toBeDefined()
    await stop($, ui)
  })

  for (const [name, extra, expected] of [
    ['nothing running', { state: { tickets: [], agents: [] } }, /^○ Nothing running$/],
    ['acp not installed', { code: 127 }, /^○ ACP not installed$/],
    ['no answer', {}, /^○ ACP offline$/],
    ['paused queue', { state: { tickets: [], agents: [], queue_paused: true } }, /^‖ Queue paused$/],
    ['degraded', { state: { tickets: [], agents: [], degraded: 'terminal inventory unavailable: tmux' } }, /^△ terminal inventory unavailable$/],
    ['quota near', { state: { tickets: [], agents: [] }, quota: [{ provider: 'claude', pool: 'seven_day', percent: 92, ceiling_pct: 90 }] }, /^△ week 92%$/],
  ] as const) {
    test(`${surface}: ${name}`, async ($, on) => {
      stubs(on, world(extra as Partial<World>))
      await start($)
      const ui = await $.ui.mount(band(surface))
      expect(await text(ui, expected)).toBeDefined()
      await stop($, ui)
    })
  }

  test(`${surface}: last good data holds for a minute, then offline says how old`, async ($, on) => {
    const w = world({ state: BUSY })
    stubs(on, w)
    await start($)
    const ui = await $.ui.mount(band(surface))
    w.state = undefined
    w.now = NOW + 30_000
    await poll($)
    expect(await text(ui, /needs you/)).toBeDefined()
    w.now = NOW + 120_000
    await poll($)
    expect(await text(ui, /^○ ACP offline · last data 2m ago$/)).toBeDefined()
    expect(await text(ui, /needs you/)).toBeUndefined()
    await stop($, ui)
  })

  test(`${surface}: toasts once when a worker asks or is blocked`, async ($, on) => {
    const w = world({ state: BUSY })
    stubs(on, w)
    await start($)
    await poll($)
    expect(w.toasts).toEqual(['fix-ui: asks to use Bash'])
    w.state = { tickets: [{ id: 't2', name: 'fix-ui', state: 'blocked' }] }
    await poll($)
    await poll($)
    expect(w.toasts).toEqual(['fix-ui: asks to use Bash', 'fix-ui is blocked'])
    await $.command.run({ command: 'krafterlabs-core:band', args: 'off' })
  })

  test(`${surface}: another band beneath is drawn too`, async ($, on) => {
    stubs(on, world({ state: BUSY }))
    on('ui.render', { component: 'AbovePrompt' }, ($: any, e: any) => {
      const { Text } = $.ui.resolve(e)
      return <Text>other band</Text>
    })
    await start($)
    const ui = await $.ui.mount(band(surface))
    expect(await text(ui, /needs you/)).toBeDefined()
    expect(await text(ui, /^other band$/)).toBeDefined()
    await ui.press({ type: 'Button', key: 'hide' })
    expect(await text(ui, /needs you/)).toBeUndefined()
    expect(await text(ui, /^other band$/)).toBeDefined()
    await ui.unmount()
  })

  test(`${surface}: hide removes the band, /band on brings it back`, async ($, on) => {
    const w = world()
    stubs(on, w)
    await $.command.run({ command: 'krafterlabs-core:band', args: 'on' })
    const ui = await $.ui.mount(band(surface))
    await ui.press({ type: 'Button', key: 'hide' })
    expect(await ui.find({ type: 'Button' })).toBeUndefined()
    expect(await ui.find({ type: 'Text' })).toBeUndefined()
    expect(w.toasts.join()).toContain('/krafterlabs-core:band on')
    await $.command.run({ command: 'krafterlabs-core:band', args: 'on' })
    expect(await ui.find({ type: 'Button', key: 'dashboard' })).toBeDefined()
    await stop($, ui)
  })

  test(`${surface}: a fold saved by an earlier version stays hidden`, async ($, on) => {
    stubs(on, world({ saved: { mode: 'fold' } }))
    await $.session.start({ source: 'startup', cwd: '/tmp' } as never)
    const ui = await $.ui.mount(band(surface))
    expect(await ui.find({ type: 'Button' })).toBeUndefined()
    await ui.unmount()
  })

  test(`${surface}: band with no argument turns it on`, async ($, on) => {
    stubs(on, world())
    const out = await $.command.run({ command: 'krafterlabs-core:band', args: '' })
    expect(JSON.stringify(out)).toContain('Krafterlabs band: on')
    await $.command.run({ command: 'krafterlabs-core:band', args: 'off' })
    await settle()
  })

  test(`${surface}: disabled draws nothing and calls nothing`, { options: { enabled: false, autoUpdateAcp: false, autoUpdatePlugins: false } }, async ($, on) => {
    const w = world()
    stubs(on, w)
    await start($)
    const ui = await $.ui.mount(band(surface))
    expect(await ui.find({ type: 'Button' })).toBeUndefined()
    expect(w.argvs).toEqual([])
    await ui.unmount()
  })
}

test('terminal: 60 columns drop the quota warning', async ($, on) => {
  stubs(on, world({ state: BUSY, quota: [{ provider: 'claude', pool: 'five_hour', percent: 91, ceiling_pct: 90 }] }))
  await start($)
  const ui = await $.ui.mount(band('terminal', 60))
  expect(await text(ui, /91%/)).toBeUndefined()
  expect(await text(ui, /needs you/)).toBeDefined()
  await stop($, ui)
})

test('desktop: a 20px logo, default buttons, and bodyColumns does not size the row', async ($, on) => {
  stubs(on, world({ state: BUSY, quota: [{ provider: 'claude', pool: 'five_hour', percent: 91, ceiling_pct: 90 }] }))
  await start($)
  const ui = await $.ui.mount(band('desktop', 40))
  expect(await ui.find({ type: 'Svg' })).toMatchObject({ props: { width: 20, height: 20 } })
  expect(await text(ui, /^△ 5h 91%$/)).toBeDefined()
  expect((await ui.find({ type: 'Button', key: 'dashboard' }))?.props.variant).toBeUndefined()
  await stop($, ui)
})
