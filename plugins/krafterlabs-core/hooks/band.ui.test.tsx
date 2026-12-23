import { expect, test } from 'claude-code/testing'

const stubs = (on: any, run?: (argv: string[]) => string | undefined, saved?: string) => {
  on('session.start', (_, e) => e)
  on('clock.now', () => ({ value: 1000 }))
  on('clock.every', () => ({ value: { cancel: () => {} } }))
  on('store.get', () => ({ value: saved }))
  on('store.set', () => ({ value: undefined }))
  on('command.register', () => ({ value: undefined }))
  on('process.run', (_: unknown, e: { argv: string[] }) => {
    const stdout = run?.(e.argv)
    return { value: { exitCode: stdout === undefined ? 1 : 0, stdout: stdout ?? '', stderr: '' } }
  })
}

for (const surface of ['terminal', 'desktop'] as const) {
  const BAND = { plugin: 'krafterlabs-core', surface, component: 'AbovePrompt', props: { hasSurvey: false } } as const

  test(`${surface}: the collapse button removes the whole band, and /band on brings it back`, async ($, on) => {
    const toasts: string[] = []
    stubs(on)
    on('ui.toast', (_: unknown, e: { text: string }) => {
      toasts.push(e.text)
      return { value: undefined }
    })
    await $.command.run({ command: 'krafterlabs-core:band', args: 'on' })
    const ui = await $.ui.mount(BAND)
    await ui.press({ type: 'Button', key: 'fold' })
    expect(await ui.find({ type: 'Button' })).toBeUndefined()
    expect(await ui.find({ type: 'Text' })).toBeUndefined()
    expect(toasts.join()).toContain('/krafterlabs-core:band on')
    await $.command.run({ command: 'krafterlabs-core:band', args: 'on' })
    expect(await ui.find({ type: 'Button', key: 'dashboard' })).toBeDefined()
    await $.command.run({ command: 'krafterlabs-core:band', args: 'off' })
    await ui.unmount()
  })

  test(`${surface}: a fold saved by an earlier version stays hidden`, async ($, on) => {
    stubs(on, undefined, 'fold')
    await $.session.start({ source: 'startup', cwd: '/tmp' } as never)
    const ui = await $.ui.mount(BAND)
    expect(await ui.find({ type: 'Button' })).toBeUndefined()
    await ui.unmount()
  })

  test(`${surface}: band with no argument turns it on`, async ($, on) => {
    stubs(on)
    const out = await $.command.run({ command: 'krafterlabs-core:band', args: '' })
    expect(JSON.stringify(out)).toContain('Krafterlabs band: on')
    await $.command.run({ command: 'krafterlabs-core:band', args: 'off' })
    await new Promise(r => setTimeout(r, 50))
  })

  test(`${surface}: disabled draws nothing`, { options: { enabled: false } }, async ($, on) => {
    stubs(on)
    await $.session.start({ source: 'startup', cwd: '/tmp' } as never)
    const ui = await $.ui.mount(BAND)
    expect(await ui.find({ type: 'Button' })).toBeUndefined()
    await ui.unmount()
  })

  const answers: Record<string, string> = {
    state: JSON.stringify({ running_agents: 2, tickets: [{ state: 'running' }] }),
    quota: JSON.stringify([{ provider: 'claude', percent: 71, ceiling_pct: 90 }]),
    config: JSON.stringify({ providers: { claude: { quota_ceiling_pct: 90, enabled: null } } }),
  }

  for (const [width, meters] of [[120, true], [60, false]] as const) {
    test(`${surface}: acp answers are drawn at ${width} columns`, async ($, on) => {
      stubs(on, argv => answers[argv[4]])
      await $.session.start({ source: 'startup', cwd: '/tmp' } as never)
      await new Promise(r => setTimeout(r, 50))
      const ui = await $.ui.mount({ ...BAND, props: { hasSurvey: false, bodyColumns: width } } as never)
      expect(await ui.find({ type: 'Text', text: /1 task running · 2 sessions/ })).toBeDefined()
      expect(await ui.find({ type: 'Text', text: /◆ claude.*71%/ })).toBeDefined()
      expect((await ui.find({ type: 'Box', key: 'meter-claude' })) !== undefined).toBe(meters)
      await $.command.run({ command: 'krafterlabs-core:band', args: 'off' })
      await ui.unmount()
    })
  }
}

test('desktop: nothing in the row is taller than a button: a 20px logo, flat text, default buttons', async ($, on) => {
  stubs(on, argv => (argv[4] === 'state' ? JSON.stringify({ running_agents: 2, tickets: [] }) : undefined))
  await $.session.start({ source: 'startup', cwd: '/tmp' } as never)
  await new Promise(r => setTimeout(r, 50))
  const ui = await $.ui.mount({ plugin: 'krafterlabs-core', surface: 'desktop', component: 'AbovePrompt', props: { hasSurvey: false, bodyColumns: 120 } } as never)
  expect(await ui.find({ type: 'Svg' })).toMatchObject({ props: { width: 20, height: 20 } })
  expect(await ui.find({ type: 'Text', text: /^2 sessions$/ })).toMatchObject({ children: ['2 sessions'] })
  expect((await ui.find({ type: 'Button', key: 'dashboard' }))?.props.variant).toBeUndefined()
  await $.command.run({ command: 'krafterlabs-core:band', args: 'off' })
  await ui.unmount()
})
