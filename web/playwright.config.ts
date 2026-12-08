import { defineConfig, devices } from '@playwright/test';

/** Runs the real Python bot and the built Next.js app together. */
export default defineConfig({
  testDir: './e2e',
  retries: process.env.CI ? 1 : 0,
  reporter: process.env.CI ? [['list'], ['html', { open: 'never' }]] : 'list',
  use: { baseURL: 'http://localhost:3002', trace: 'retain-on-failure' },
  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'], ...(process.env.PW_CHANNEL ? { channel: process.env.PW_CHANNEL } : {}) },
    },
  ],
  webServer: [
    {
      command: 'uv run uvicorn helpbot.main:app --port 8100',
      cwd: '../api',
      url: 'http://localhost:8100/health',
      reuseExistingServer: !process.env.CI,
      env: { ANTHROPIC_API_KEY: '' },
    },
    {
      command: 'npx next start -p 3002',
      url: 'http://localhost:3002',
      reuseExistingServer: !process.env.CI,
      env: { BOT_URL: 'http://localhost:8100' },
    },
  ],
});
