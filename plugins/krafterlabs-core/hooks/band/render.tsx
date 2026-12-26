import type { EngineInterface, RenderInput } from 'claude-code'

import type { Line, Model } from '../../types'
import { BRAND_AMBER, LOGO_GLYPH, LOGO_SIZE, LOGO_SVG } from './marks'

type Actions = { onDetails: () => void; onDashboard: () => void; onHide: () => void }
type Part = { text: string; color?: 'warning' | 'error'; dim?: boolean }

const GAP = 2
const INDENT = 3
const NAME_MAX = 24

export const headline = (m: Model | null, isShort: boolean): Part[] => {
  if (!m) return [{ text: 'ACP …', dim: true }]
  if (m.kind === 'missing') return [{ text: isShort ? '○ no acp' : '○ ACP not installed', dim: true }]
  if (m.kind === 'offline') {
    const last = m.offlineAge && (isShort ? ` ${m.offlineAge}` : ` · last data ${m.offlineAge} ago`)
    return [{ text: `○ ${isShort ? '' : 'ACP '}offline${last}`, dim: true }]
  }
  const parts: Part[] = []
  if (m.needs > 0)
    parts.push({ text: `! ${m.needs} ${isShort ? 'need' : m.needs === 1 ? 'needs you' : 'need you'}`, color: 'warning' })
  if (m.running > 0) parts.push({ text: `● ${m.running} ${isShort ? 'run' : 'running'}` })
  return parts.length ? parts : [{ text: isShort ? '○ idle' : '○ Nothing running', dim: true }]
}

const length = (texts: string[]): number => texts.reduce((sum, t) => sum + t.length, 0) + GAP * (texts.length - 1)

export const fit = (m: Model | null, isOpen: boolean, columns: number | undefined) => {
  const label = isOpen ? 'Details ▾' : 'Details'
  const at = (isShort: boolean, hasQuota: boolean, hasWarning = true, hasDetails = true, hasDashboard = true) => {
    const found = hasWarning && m?.warning && (hasQuota || !m.warning.isQuota) ? m.warning : null
    const warning = found ? { text: isShort ? found.short : found.text, color: found.tone } : null
    const dashboard = hasDashboard ? (isShort ? 'Dash ↗' : 'Dashboard ↗') : null
    return { parts: headline(m, isShort), warning, details: hasDetails ? label : null, dashboard }
  }
  const width = (row: ReturnType<typeof at>) =>
    length([
      LOGO_GLYPH,
      row.parts.map(p => p.text).join(' '.repeat(2 * GAP + 1)),
      ...(row.warning ? [row.warning.text] : []),
      '',
      ...[row.details, row.dashboard].filter(t => t !== null),
      '✕',
    ])
  const full = at(false, true)
  if (columns === undefined) return full
  const narrower = [at(false, false), at(true, false), at(true, false, false), at(true, false, false, false)]
  return [full, ...narrower].find(row => width(row) <= columns) ?? at(true, false, false, false, false)
}

export const layout = (lines: Line[], more: number, columns: number | undefined) => {
  const widest = (pick: (l: Line) => string) => Math.max(0, ...lines.map(l => pick(l).length))
  const name = Math.min(NAME_MAX, widest(l => l.name)) + 2
  const what = widest(l => l.what)
  const age = widest(l => l.age)
  const tail = more > 0 ? GAP + `+${more} more`.length : 0
  const total = INDENT + name + GAP + what + (age ? GAP + age : 0) + tail
  if (columns === undefined || total <= columns) return { name, what, age }
  const room = columns - INDENT - GAP - tail
  const short = Math.min(name, Math.max(8, Math.floor(room * 0.4)))
  return { name: short, what: Math.min(what, Math.max(6, room - short)), age: 0 }
}

export function view(
  $: EngineInterface,
  e: RenderInput<'AbovePrompt'>,
  m: Model | null,
  isOpen: boolean,
  act: Actions,
) {
  const { Box, Text, Button } = $.ui.resolve(e)
  const columns = e.surface === 'terminal' ? e.props.bodyColumns : undefined

  let logo = <Text color={BRAND_AMBER}>{LOGO_GLYPH}</Text>
  if (e.surface !== 'terminal') {
    const { Svg } = $.ui.resolve(e)
    logo = <Svg source={LOGO_SVG} alt="Krafterlabs" width={LOGO_SIZE} height={LOGO_SIZE} />
  }

  const row = fit(m, isOpen, columns)
  const lines = isOpen && m?.kind === 'ready' ? m.lines : []
  const cols = layout(lines, m?.more ?? 0, columns)

  return (
    <Box flexDirection="column">
      <Box flexDirection="row" alignItems="center" gap={GAP}>
        {logo}
        {row.parts.flatMap((p, i) => [
          i > 0 && <Text key={`dot-${i}`} dimColor>·</Text>,
          <Text key={`count-${i}`} wrap="truncate-end" bold={p.color !== undefined} color={p.color} dimColor={p.dim}>
            {p.text}
          </Text>,
        ])}
        {row.warning && (
          <Text key="warning" wrap="truncate-end" color={row.warning.color}>
            {row.warning.text}
          </Text>
        )}
        <Box flexGrow={1} />
        {row.details && <Button key="details" plain label={row.details} onPress={act.onDetails} />}
        {row.dashboard && <Button key="dashboard" plain label={row.dashboard} onPress={act.onDashboard} />}
        <Button key="hide" plain label="✕" onPress={act.onHide} />
      </Box>
      {lines.map((l, i) => (
        <Box key={`line-${i}`} flexDirection="row" gap={GAP} paddingLeft={INDENT}>
          <Box width={cols.name} flexShrink={0}>
            <Text wrap="truncate-end" color={l.isNeed ? 'warning' : undefined}>
              {l.mark} {l.name}
            </Text>
          </Box>
          <Box width={cols.what}>
            <Text wrap="truncate-end" color={l.isNeed ? 'warning' : undefined}>
              {l.what}
            </Text>
          </Box>
          {cols.age > 0 && (
            <Box width={cols.age} flexShrink={0}>
              <Text dimColor>{l.age}</Text>
            </Box>
          )}
          {i === lines.length - 1 && (m?.more ?? 0) > 0 && <Text dimColor>+{m?.more} more</Text>}
        </Box>
      ))}
    </Box>
  )
}
