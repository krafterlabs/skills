import { expect, test } from 'claude-code/testing'

const stubs = (on: any, run?: (argv: string[]) => string | undefined) => {
  on('session.start', (_, e) => e)
  on('clock.now', () => ({ value: 1000 }))
  on('clock.every', () => ({ value: { cancel: () => {} } }))
  on('store.get', () => ({ value: undefined }))
  on('store.set', () => ({ value: undefined }))
  on('command.register', () => ({ value: undefined }))
  on('process.run', (_: unknown, e: { argv: string[] }) => {
    const stdout = run?.(e.argv)
    return { value: { exitCode: stdout === undefined ? 1 : 0, stdout: stdout ?? '', stderr: '' } }
  })
}

for (const surface of ['terminal', 'desktop'] as const) {
  const BAND = { plugin: 'krafterlabs-core', surface, component: 'AbovePrompt', props: { hasSurvey: false } } as const

  test(`${surface}: the band draws the Dashboard button, and /krafterlabs-core:band fold swaps it for a chip`, async ($, on) => {
    stubs(on)
    const ui = await $.ui.mount(BAND)
    expect(await ui.find({ type: 'Button', key: 'dashboard' })).toBeDefined()
    await $.command.run({ command: 'krafterlabs-core:band', args: 'fold' })
    expect(await ui.find({ type: 'Button', key: 'unfold' })).toBeDefined()
    expect(await ui.find({ type: 'Button', key: 'dashboard' })).toBeUndefined()
    await ui.unmount()
  })

  test(`${surface}: the collapse button folds the band and unfold restores it`, async ($, on) => {
    stubs(on)
    await $.command.run({ command: 'krafterlabs-core:band', args: 'on' })
    const ui = await $.ui.mount(BAND)
    await ui.press({ type: 'Button', key: 'fold' })
    expect(await ui.find({ type: 'Button', key: 'dashboard' })).toBeUndefined()
    await ui.press({ type: 'Button', key: 'unfold' })
    expect(await ui.find({ type: 'Button', key: 'dashboard' })).toBeDefined()
    await $.command.run({ command: 'krafterlabs-core:band', args: 'off' })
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
