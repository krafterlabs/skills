export const LOGO_GLYPH = '◈'
export const LOGO_SIZE = 28
export const BRAND_AMBER = '#F2A93B'

export const LOGO_SVG =
  '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="7" fill="#14161F"/><path d="M6.25 7h5v18h-5zM13.25 16 20.25 7h5.5l-9 11.5z" fill="#fff"/><path d="M15.75 14.5 25.75 25h-6.5l-6-6.5z" fill="#F2A93B"/></svg>'

const GLYPHS: Record<string, string> = { claude: '◆', grok: '▲', gemini: '✦', codex: '■', agy: '▼' }

export const providerGlyph = (name: string): string => GLYPHS[name] ?? '◇'
