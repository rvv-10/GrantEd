import { defineConfig } from '@playwright/test'

/**
 * The built site in a real browser, with the real API.
 *
 * With E2E_SITE set, it tests a site that's already running, such as the containers. Without it,
 * it builds and starts the site itself, and the API has to be running on port 8000.
 *
 * E2E_BROWSER is chromium (as in Chrome and Edge), firefox, or webkit (the engine in Safari).
 */
const site = process.env.E2E_SITE
const browserName = (process.env.E2E_BROWSER ?? 'chromium') as 'chromium' | 'firefox' | 'webkit'

export default defineConfig({
  testDir: 'e2e',
  fullyParallel: true,
  // GitHub's machines have 4 processors, and Playwright would use 2. The other browsers need more each.
  workers: process.env.CI && browserName === 'chromium' ? 4 : undefined,
  forbidOnly: !!process.env.CI,
  reporter: 'list',
  // For a whole test: the whole questionnaire takes about 27 seconds on GitHub's machines, and the
  // other two browsers are slower. A single check still gets 5.
  timeout: browserName === 'chromium' ? 60_000 : 90_000,
  use: {
    browserName,
    baseURL: site ?? 'http://localhost:4173',
    trace: process.env.CI ? 'retain-on-failure' : 'off',
  },
  projects: [
    { name: 'desktop', use: { viewport: { width: 1280, height: 800 } } },
    { name: 'phone', use: { viewport: { width: 360, height: 740 }, hasTouch: true } },
  ],
  webServer: site
    ? undefined
    : {
        command: 'npm run build && npm run preview',
        url: 'http://localhost:4173',
        reuseExistingServer: false,
      },
})
