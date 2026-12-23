import { test } from '@playwright/test'
import { installLocalNetwork } from './local-network'

// Register the hook on the same suite as every test defined by the shared crawler.
test.beforeEach(installLocalNetwork)
require('./crawl.spec')
