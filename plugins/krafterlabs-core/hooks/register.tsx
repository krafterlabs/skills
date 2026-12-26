import { atom, read, update } from 'claude-code'
import type { EngineInterface, Register } from 'claude-code'

import type { Data, Mode, Model } from '../types'
import { poll } from './acp/query'
import { updateAcp } from './acp/update'
import { updatePlugins } from './plugins-update'
import { openDashboard } from './acp/launch'
import { alertsOf, modelOf } from './band/model'
import { view } from './band/render'
import { initialMode, isMode, saveMode } from './config'

const mode = atom({ plugin: 'krafterlabs-core', key: 'mode' } as const, 'on' as Mode)
const details = atom({ plugin: 'krafterlabs-core', key: 'details' } as const, false)
const data = atom({ plugin: 'krafterlabs-core', key: 'data' } as const, null as Data | null)
const model = atom({ plugin: 'krafterlabs-core', key: 'model' } as const, null as Model | null)

const POLL_MS = 5000

let timer: { cancel: () => void } | undefined
let isPolling = false
let alerted = new Set<string>()

async function refresh($: EngineInterface) {
  if (isPolling) return
  isPolling = true
  try {
    const next = await poll($, await read($, data))
    await update($, data, () => next)
    const alerts = alertsOf(next)
    for (const [key, text] of alerts) if (!alerted.has(key)) $.ui.toast(text)
    alerted = new Set(alerts.keys())
    const drawn = modelOf(next, await $.clock.now())
    if (JSON.stringify(drawn) !== JSON.stringify(await read($, model))) await update($, model, () => drawn)
  } finally {
    isPolling = false
  }
}

async function tick($: EngineInterface) {
  if ((await read($, mode)) !== 'off') await refresh($)
}

function startPolling($: EngineInterface) {
  timer?.cancel()
  void refresh($)
  timer = $.clock.every(POLL_MS, () => void tick($))
}

async function apply($: EngineInterface, next: Mode, isSaved: boolean) {
  await update($, mode, () => next)
  if (isSaved) await saveMode($, next)
  if (next === 'off') {
    timer?.cancel()
    timer = undefined
  } else if (!timer) startPolling($)
}

export const register: Register = (on, options) => {
  on('session.start', async ($, e, next) => {
    const start = await initialMode($, options as { enabled?: boolean })
    await update($, mode, () => start)
    const isOpen = (await $.store.get('details')) === true
    await update($, details, () => isOpen)
    await $.command.register({ name: 'acp', description: 'Open the ACP dashboard' })
    if (start !== 'off') startPolling($)
    if ((options as { autoUpdateAcp?: boolean }).autoUpdateAcp !== false) void updateAcp($)
    if ((options as { autoUpdatePlugins?: boolean }).autoUpdatePlugins !== false) void updatePlugins($)
    return next(e)
  })

  on('command.run', { command: 'krafterlabs-core:band' }, async ($, e) => {
    const arg = e.args.trim() || 'on'
    if (!isMode(arg)) return { text: 'Usage: /krafterlabs-core:band [on | off] (on is the default)' }
    await apply($, arg, true)
    return { text: `Krafterlabs band: ${arg}` }
  })

  on('command.run', { command: 'acp' }, async $ => {
    await openDashboard($)
    return { text: '' }
  })

  on('ui.render', { component: 'AbovePrompt' }, async ($, e, next) => {
    if ((await read($, mode)) === 'off' || e.props.hasSurvey) return next(e)
    // Other plugins share this slot; next(e) rejects only when nothing answers beneath.
    const below = await next(e).catch(() => undefined)
    const isOpen = await read($, details)
    const mine = view($, e, await read($, model), isOpen, {
      onDetails: () => {
        void update($, details, () => !isOpen)
        void $.store.set('details', !isOpen)
      },
      onDashboard: () => void openDashboard($),
      onHide: () => {
        void apply($, 'off', true)
        $.ui.toast('Band hidden. /krafterlabs-core:band on brings it back.')
      },
    })
    if (!below) return mine
    const { Box } = $.ui.resolve(e)
    return (
      <Box flexDirection="column">
        {mine}
        {below}
      </Box>
    )
  }).catch(($, e, next) => next(e))
}
