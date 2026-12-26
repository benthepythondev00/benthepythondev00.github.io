import {defineConfig} from '@playwright/test'
import {mkdtempSync} from 'node:fs'
import {tmpdir} from 'node:os'
import {join} from 'node:path'
import {execFileSync} from 'node:child_process'
const port = process.env.MEDFEED_PORT ||= execFileSync('python3',['-c',
  'import socket; s=socket.socket(); s.bind(("127.0.0.1",0)); print(s.getsockname()[1])']).toString().trim()
const data = process.env.MEDFEED_TEST_ROOT ||= mkdtempSync(join(tmpdir(),'medfeed-qa-'))
const url = 'http://127.0.0.1:'+port
const live = process.env.PLAYWRIGHT_BASE_URL
export default defineConfig({
  testDir:'e2e',workers:1, timeout:90000, outputDir:join(data,'artifacts'),
  use:{baseURL:live || url,extraHTTPHeaders:{'X-IE-Probe':'1'},
    launchOptions:{executablePath:process.env.PW_CHROME,args:['--disable-dev-shm-usage']}},
  webServer:live ? undefined : {
    command:'python3 -m compileall -q app.py billing.py feed.py refresh.py && python3 -m gunicorn --no-control-socket --bind 127.0.0.1:'+port+' --workers 1 --threads 3 app:app',
    env:{MEDFEED_MODE:'qa',MEDFEED_DATA:data,IE_DISABLE_FUNNEL_FORWARD:'1',
      IE_FUNNEL_STEP_URL:'http://127.0.0.1:9/qa-isolated',IE_PUBLIC_CAPTURE_URL:'http://127.0.0.1:9/qa-isolated'},
    reuseExistingServer:false,url,timeout:60000}
})
