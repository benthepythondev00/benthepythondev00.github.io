import {test, expect, Page} from '@playwright/test'
import path from 'node:path'
import fs from 'node:fs'
const shots = process.env.SCREENSHOT_DIR || 'test-results/screens'
fs.mkdirSync(shots,{recursive:true})
const shot = (page:Page,name:string,width:number)=>page.screenshot({path:path.join(shots,name+'-'+width+'.png')})
for(const width of [1440,390]){
  const viewport={width,height:width===390?844:900}
  test('@live free sample '+width,async({page})=>{
    await page.setViewportSize(viewport)
    await page.goto('/')
    await expect(page.locator('h1')).toContainText('healthcare provider')
    await expect(page.getByText('2,525',{exact:true})).toBeVisible()
    await expect(page.getByText('734',{exact:true})).toBeVisible()
    await expect(page.getByText('$212,597.27',{exact:true})).toBeVisible()
    await expect(page.locator('.intro .primary')).toBeInViewport({ratio:1})
    await page.evaluate(()=>document.fonts.ready)
    await shot(page,'first-visit',width)
    await page.goto('/sample')
    await expect(page.locator('tbody tr')).toHaveCount(25)
    await shot(page,'sample-table',width)
    await page.getByText('Kristen Hawthorne').click()
    await expect(page.locator('#record')).toContainText('1003019092')
    await expect(page.locator('#record')).toContainText('Verify identity with OIG')
    await shot(page,'sample-lookup',width)
  })
  test('lookup, checkout and feed settings '+width,async({page,context})=>{
    await page.setViewportSize(viewport)
    const email='probe-'+width+'@example.com'
    const events:any[]=[]
    page.on('request',req=>{if(req.url().endsWith('/event'))events.push([req.headers()['x-ie-session'],req.postDataJSON()])})
    await page.goto('/?gclid=qa-test&utm_source=search&utm_medium=cpc&utm_campaign=feed&utm_term=npi&utm_content=one')
    const sid=await page.locator('body').getAttribute('data-session')
    await page.locator('#npi').fill('0000000000')
    await page.getByRole('button',{name:'Look up'}).click()
    await expect(page.locator('[role=alert]')).toContainText('No active provider')
    await page.locator('#npi').fill('1003026469')
    await page.getByRole('button',{name:'Look up'}).click()
    await expect(page.locator('#record')).toContainText('1,144')
    await page.reload()
    await expect(page.locator('#npi')).toHaveValue('1003026469')
    await page.getByRole('button',{name:'Annual'}).click()
    await expect(page.locator('[data-price=growth]')).toHaveText('$3,490/year')
    await context.clearCookies()
    await page.locator('.intro .primary').click()
    await expect(page.locator('h1')).toHaveText('MedFeed Starter')
    await expect(page.locator('.amount')).toHaveText('$149 per month')
    await expect(page.getByText('Continue to Stripe')).toBeInViewport({ratio:1})
    await shot(page,'subscribe-checkout',width)
    await page.fill('#email',email)
    await page.getByText('Continue to Stripe').click()
    await expect(page.getByText('Test payment for '+email)).toBeVisible()
    await expect(page.locator('.amount')).toHaveText('$149 per month')
    for(const event of ['pricing_view','checkout_start','signup']){
      expect(events.some(([id,data])=>id===sid && data.event===event && data.gclid==='qa-test' && data.utm_content==='one')).toBeTruthy()
    }
    await page.getByText('Simulate payment').click()
    await page.fill('#email',email)
    await page.getByText('Email my sign-in link').click()
    const link=await page.getByText('Open test email link').getAttribute('href')
    await context.clearCookies()
    await page.goto(link!)
    await expect(page.locator('h1')).toHaveText('Starter feed')
    await page.reload()
    await expect(page.getByText('Signed in as '+email)).toBeVisible()
    await shot(page,'subscriber-settings',width)
    await page.fill('#state','TX')
    await page.fill('#specialty','Ophthalmology')
    const download=page.waitForEvent('download')
    await page.getByText('Export CSV').click()
    expect(fs.readFileSync(await (await download).path(),'utf8')).toContain('1003019092')
    await page.getByText('Manage billing').click()
    await expect(page.getByText('Test billing portal')).toBeVisible()
    await page.getByText('Sign out').click()
    await page.goto(link!)
    await expect(page.getByText('This link has expired.',{exact:false})).toBeVisible()
  })
}

test('all displayed tiers, intervals and attribution through checkout', async({page,context})=>{
  await page.setViewportSize({width:390,height:844})
  const matrix = [
    ['starter','Starter',149,1490],
    ['growth','Growth',349,3490],
    ['pro','Pro',799,7990],
  ] as const
  for(const [code,name,monthly,annual] of matrix){
    for(const period of ['month','year']){
      await page.goto('/?gclid=qa-unique&utm_source=search&utm_medium=cpc&utm_campaign=feed&utm_term=npi&utm_content=one')
      const session=await page.locator('body').getAttribute('data-session')
      await context.clearCookies()
      if(period==='year') await page.getByRole('button',{name:'Annual'}).click()
      const price='$'+(period==='year'?annual:monthly).toLocaleString('en-US')
      await expect(page.locator('[data-price='+code+']')).toHaveText(price+'/'+period)
      await page.locator('[data-tier='+code+']').click()
      await expect(page.locator('h1')).toHaveText('MedFeed '+name)
      await expect(page.locator('.amount')).toHaveText(price+' per '+period)
      await expect(page.getByText('Continue to Stripe')).toBeInViewport({ratio:1})
      for(const [key,val] of Object.entries({sid:session!,gclid:'qa-unique',utm_source:'search',utm_medium:'cpc',utm_campaign:'feed',utm_term:'npi',utm_content:'one'})){
        await expect(page.locator('input[name="'+key+'"]')).toHaveValue(val)
      }
    }
  }
})

test('anonymous download, access gates and visible field definitions', async({page})=>{
  await page.goto('/export?state=TX')
  await expect(page.locator('h1')).toHaveText('Open your feed')
  await page.goto('/sample')
  const download=page.waitForEvent('download')
  await page.getByText('Download CSV').click()
  const records = fs.readFileSync(await (await download).path(),'utf8').trim().split(/\r?\n/)
  expect(records).toHaveLength(26)
  expect(records[0]).toContain('leie_checked,oig_flag')
  expect(records[1]).toContain('2024,2525,734,212597.27')
  await page.getByText('Read field definitions').click()
  await expect(page.getByText('What should I verify?')).toBeVisible()
  await expect(page.locator('main')).toContainText('A negative result does not establish eligibility')
})
