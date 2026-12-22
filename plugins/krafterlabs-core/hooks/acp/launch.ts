import type { EngineInterface } from 'claude-code'

import { dashboardArgv } from './argv'

export const DASHBOARD_URL = 'http://localhost:6900'

const openers = (url: string): string[][] => [['xdg-open', url], ['open', url]]

export async function openDashboard($: EngineInterface): Promise<void> {
  try {
    if ((await $.process.run(dashboardArgv(), { timeoutMs: 8000 })).exitCode === 0) return
  } catch {
    // an older acp has no --ensure; fall back to opening the address
  }
  for (const argv of openers(DASHBOARD_URL)) {
    try {
      if ((await $.process.run(argv, { timeoutMs: 3000 })).exitCode === 0) {
        $.ui.toast('Start the dashboard with: acp dashboard --open (update acp to start it from here)')
        return
      }
    } catch {
      // try the next opener
    }
  }
  $.ui.toast(`Run in a terminal: acp dashboard --open (${DASHBOARD_URL})`)
}
