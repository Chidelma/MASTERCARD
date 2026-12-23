import { defineConfig } from '@playwright/test'

export default defineConfig({
  testDir: 'tests/browser',
  outputDir: 'dist/test-results',
  reporter: 'list',
  use: { baseURL: 'http://127.0.0.1:18486', actionTimeout: 5000 },
  webServer: {
    command: 'exec python3 tests/support/serve.py',
    url: 'http://127.0.0.1:18486',
    timeout: 60000,
    gracefulShutdown: { signal: 'SIGTERM', timeout: 5000 },
  },
})
