export const LOGO_GLYPH = '◈'

export const LOGO_SVG =
  '<svg xmlns="http://www.w3.org/2000/svg" viewBox="1.5 -0.75 29 29"><g stroke="#6b76e6" stroke-width="2.5" stroke-linecap="round" fill="#6b76e6"><path d="M16 16V6M16 16 7 22M16 16l9 6" fill="none"/><circle cx="16" cy="16" r="5" stroke="none"/><circle cx="16" cy="5.5" r="3" stroke="none"/><circle cx="6.5" cy="22" r="3" stroke="none"/><circle cx="25.5" cy="22" r="3" stroke="none"/></g></svg>'

const GLYPHS: Record<string, string> = { claude: '◆', grok: '▲', gemini: '✦', codex: '■', agy: '▼' }

export const providerGlyph = (name: string): string => GLYPHS[name] ?? '◇'
