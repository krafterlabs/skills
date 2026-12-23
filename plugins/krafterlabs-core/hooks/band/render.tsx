import type { EngineInterface, RenderInput } from 'claude-code'

import type { Level, Snapshot } from '../../types'
import { BRAND_AMBER, LOGO_GLYPH, LOGO_SIZE, LOGO_SVG, providerGlyph } from './marks'
import { isStale, MARK } from './severity'

const COLOR = { calm: undefined, warning: 'warning', alarm: 'error' } as const
const FILL: Record<Level, string> = { calm: BRAND_AMBER, warning: 'warning', alarm: 'error' }

export const METER_MIN_COLUMNS = 90
export const METER_CELLS = 8

type Actions = { onDashboard: () => void; onFold: () => void }

export function view($: EngineInterface, e: RenderInput<'AbovePrompt'>, snap: Snapshot | null, now: number, act: Actions) {
  const { Box, Text, Button } = $.ui.resolve(e)
  const isTerminal = e.surface === 'terminal'

  let logo = <Text color={BRAND_AMBER}>{LOGO_GLYPH}</Text>
  if (e.surface !== 'terminal') {
    const { Svg } = $.ui.resolve(e)
    logo = <Svg source={LOGO_SVG} alt="Krafterlabs" width={LOGO_SIZE} height={LOGO_SIZE} />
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
    <Box gap="sm" alignItems="center">
      <Text color={BRAND_AMBER}>●</Text>
      <Text bold>{busy.join(' · ')}</Text>
    </Box>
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
