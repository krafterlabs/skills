import { expect, test } from 'claude-code/testing'

const DAY = 24 * 60 * 60 * 1000

const installed = (version: string) =>
  JSON.stringify([
    { id: 'krafterlabs-core@krafterlabs', version, scope: 'user' },
    { id: 'acp@krafterlabs', version, scope: 'project' },
    { id: 'other@elsewhere', version, scope: 'user' },
  ])

for (const [name, saved, options, expected] of [
  [
    'a day after the last try, only krafterlabs plugins update',
    0,
    {},
    [
      'marketplace update krafterlabs',
      'update krafterlabs-core@krafterlabs --scope user',
      'update acp@krafterlabs --scope project',
    ],
  ],
  ['within a day it does not run again', DAY * 10 - 1000, {}, []],
  ['turned off, it never runs', 0, { autoUpdatePlugins: false }, []],
] as const) {
  test(name, { options: { ...options, autoUpdateAcp: false } }, async ($, on) => {
    const calls: string[] = []
    const toasts: string[] = []
    let version = '1.0.0'
    on('session.start', (_, e) => e)
    on('clock.now', () => ({ value: DAY * 10 }))
    on('clock.every', () => ({ value: { cancel: () => {} } }))
    on('store.get', (_, e) => ({ value: e.key === 'pluginsUpdateAt' ? saved : undefined }))
    on('store.set', () => ({ value: undefined }))
    on('command.register', () => ({ value: undefined }))
    on('ui.toast', (_, e) => {
      toasts.push(JSON.stringify(e))
      return { value: undefined }
    })
    on('process.run', (_, e) => {
      const args = e.argv.slice(4)
      if (args[0] !== 'plugin') return { value: { exitCode: 1, stdout: '', stderr: '' } }
      if (args[1] === 'list') return { value: { exitCode: 0, stdout: installed(version), stderr: '' } }
      calls.push(args.slice(1).join(' '))
      if (args[1] === 'update') version = '1.1.0'
      return { value: { exitCode: 0, stdout: '', stderr: '' } }
    })
    await $.session.start({ source: 'startup', cwd: '/tmp' } as never)
    await new Promise(r => setTimeout(r, 50))
    expect(calls).toEqual(expected)
    expect(toasts.length).toBe(expected.length ? 1 : 0)
  })
}
