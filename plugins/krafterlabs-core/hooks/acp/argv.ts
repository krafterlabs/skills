const WITH_BIN = 'PATH="$HOME/.local/bin:$PATH"'

export const acpArgv = (args: string[]): string[] => ['sh', '-c', `${WITH_BIN} exec acp "$@"`, 'acp', ...args]

export const claudeArgv = (args: string[]): string[] => ['sh', '-c', `${WITH_BIN} exec claude "$@"`, 'claude', ...args]

export const dashboardArgv = (): string[] => acpArgv(['dashboard', '--ensure', '--open'])
