import { expect, test } from 'claude-code/testing'

const DAY = 24 * 60 * 60 * 1000

for (const [name, saved, options, runs] of [
  ['a day after the last try, acp update runs', 0, {}, 1],
  ['within a day it does not run again', DAY * 10 - 1000, {}, 0],
  ['turned off, it never runs', 0, { autoUpdateAcp: false }, 0],
] as const) {
  test(name, { options }, async ($, on) => {
    const calls: string[][] = []
    on('session.start', (_, e) => e)
    on('clock.now', () => ({ value: DAY * 10 }))
    on('clock.every', () => ({ value: { cancel: () => {} } }))
    on('store.get', (_, e) => ({ value: e.key === 'acpUpdateAt' ? saved : undefined }))
    on('store.set', () => ({ value: undefined }))
    on('command.register', () => ({ value: undefined }))
    on('process.run', (_, e) => {
      calls.push(e.argv)
      return { value: { exitCode: 1, stdout: '', stderr: '' } }
    })
    await $.session.start({ source: 'startup', cwd: '/tmp' } as never)
    await new Promise(r => setTimeout(r, 50))
    expect(calls.filter(a => a[4] === 'update').length).toBe(runs)
  })
}
