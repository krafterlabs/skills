import type { EngineInterface, RenderInput } from 'claude-code'

import type { Level, Mode, Snapshot } from '../../types'
import { LOGO_GLYPH, LOGO_SVG, providerGlyph } from './marks'
import { isStale, MARK } from './severity'

const COLOR = { calm: undefined, warning: 'warning', alarm: 'error' } as const
const FILL: Record<Level, 'success' | 'warning' | 'error'> = { calm: 'success', warning: 'warning', alarm: 'error' }

export const METER_MIN_COLUMNS = 90
export const METER_CELLS = 8

type Actions = { onDashboard: () => void; onFold: () => void; onUnfold: () => void }

export function view($: EngineInterface, e: RenderInput<'AbovePrompt'>, mode: Mode, snap: Snapshot | null, now: number, act: Actions) {
  const { Box, Text, Button } = $.ui.resolve(e)
  const isTerminal = e.surface === 'terminal'

  let logo = <Text color="suggestion">{LOGO_GLYPH}</Text>
  if (e.surface !== 'terminal') {
    const { Svg } = $.ui.resolve(e)
    logo = <Svg source={LOGO_SVG} alt="Krafterlabs" width={16} height={16} />
  }

  if (mode === 'fold') {
    return (
      <Box gap="sm" alignItems="center">
        {logo}
        <Button key="unfold" label="Krafterlabs ▸" onPress={act.onUnfold} />
      </Box>
    )
  }

  const open = <Button key="dashboard" label="ACP Dashboard ↗" onPress={act.onDashboard} />
  const fold = <Button key="fold" label="▾" onPress={act.onFold} />

  if (snap === null) {
    return (
      <Box gap="md" alignItems="center">
        {logo}
        <Text dimColor>ACP …</Text>
        <Box flexGrow={1} />
        {open}
        {fold}
      </Box>
    )
  }

  const stale = !snap.isOk || isStale(snap.at, now)
  const hasMeter = e.props.bodyColumns >= METER_MIN_COLUMNS
  const busy = [
    snap.tasks > 0 && `${snap.tasks} ${snap.tasks === 1 ? 'task' : 'tasks'} running`,
    snap.sessions > 0 && `${snap.sessions} ${snap.sessions === 1 ? 'session' : 'sessions'}`,
  ].filter(Boolean)
  const left = busy.length > 0 ? (
    <Text color="success">● {busy.join(' · ')}</Text>
  ) : (
    <Text dimColor>○ idle</Text>
  )
  const middle = !snap.isOk && snap.at === 0 ? (
    <Text dimColor>ACP offline</Text>
  ) : snap.rows.length === 0 ? (
    <Text dimColor>no quota data</Text>
  ) : (
    <Box gap="md" alignItems="center">
      {snap.rows.map(r => (
        <Box key={r.name} gap="sm" alignItems="center">
          <Text dimColor={stale} color={stale ? undefined : COLOR[r.level]}>
            {providerGlyph(r.name)} {r.name} {stale ? '~' : ''}<Text bold>{r.percent}%</Text>{MARK[r.level]}
          </Text>
          {hasMeter && (
            <Box key={`meter-${r.name}`} width={METER_CELLS} height={isTerminal ? 1 : 0.3} backgroundColor={isTerminal ? 'userMessageBackground' : 'promptBorder'}>
              <Box width={`${Math.min(100, Math.max(0, Math.round(r.percent)))}%`} backgroundColor={stale ? 'inactive' : FILL[r.level]} />
            </Box>
          )}
        </Box>
      ))}
    </Box>
  )

  return (
    <Box gap="md" alignItems="center">
      {logo}
      {left}
      {middle}
      <Box flexGrow={1} />
      {open}
      {fold}
    </Box>
  )
}
