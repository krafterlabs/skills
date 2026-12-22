export type Mode = 'on' | 'off' | 'fold'
export type Level = 'calm' | 'warning' | 'alarm'
export type Row = { name: string; percent: number; level: Level }
export type Snapshot = { tasks: number; sessions: number; rows: Row[]; at: number; isOk: boolean }

declare module 'claude-code' {
  interface PluginState {
    'krafterlabs-core': { mode: Mode; snapshot: Snapshot | null }
  }
}
