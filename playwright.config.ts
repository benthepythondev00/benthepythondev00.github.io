import { defineConfig } from '@playwright/test'

// Test mode: the static site served as-is from this checkout. No keys, no backend, nothing live.
const PORT = Number(process.env.PW_PORT || 4317)

export default defineConfig({
  testDir: 'e2e',
  workers: 1,
  timeout: 120_000,
  // A full-page screenshot of a long page fails on a container with a 64 MB /dev/shm ("Unable to capture
  // screenshot"); the flag makes Chromium use /tmp instead, which is what the screenshot tests need.
  use: {
    baseURL: `http://127.0.0.1:${PORT}`,
    // PW_CHROME points the suite at a Chromium that is already on the box (no download needed).
    launchOptions: {
      args: ['--disable-dev-shm-usage'],
      ...(process.env.PW_CHROME ? { executablePath: process.env.PW_CHROME } : {}),
    },
  },
  webServer: {
    command: `python3 -m http.server ${PORT} --bind 127.0.0.1`,
    url: `http://127.0.0.1:${PORT}/jobs-in-germany/`,
    reuseExistingServer: false,
    timeout: 30_000,
    stdout: 'ignore',
    stderr: 'ignore',
  },
})
