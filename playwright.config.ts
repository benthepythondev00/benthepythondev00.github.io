import { defineConfig } from '@playwright/test'

// Test mode: the static site served as-is from this checkout. No keys, no backend, nothing live.
// Per-checkout port so two worktrees on the shared host never collide on the webServer; a hash, not a pid,
// because the config is loaded again in every worker process.
const PORT = Number(process.env.PW_PORT || 44000 + ([...process.cwd()].reduce((sum, ch) => sum + ch.charCodeAt(0), 0) % 500))

export default defineConfig({
  testDir: 'e2e',
  // local-crawl.spec.ts loads the unchanged QA kit with the local network hook.
  // Discover it only through that entry point so every route runs exactly once.
  testIgnore: '**/e2e/crawl.spec.ts',
  fullyParallel: true,
  workers: 1,
  // Retry a transient failure (a popup or external request that missed its window on a loaded shared host);
  // deterministic dead controls still fail every attempt.
  retries: 2,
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
