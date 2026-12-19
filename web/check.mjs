// Smoke-test the deployed client with synthetic documents only.
// npm test [-- --live] uses an installed Chromium browser, with no persistent profile.
import assert from 'node:assert/strict';
import {createServer} from 'node:http';
import {readFile} from 'node:fs/promises';
import {join,extname,resolve,sep} from 'node:path';
import {once} from 'node:events';
import {chromium} from 'playwright-core';
import {zipSync,strToU8} from 'fflate';

const live = process.argv.includes('--live');
const config = JSON.parse(await readFile('vercel.json','utf8'));
const output = resolve(config.outputDirectory);
const headers = Object.fromEntries(config.headers[0].headers.map(h=>[h.key,h.value]));
const server = createServer(async(req,res)=>{
  const {pathname} = new URL(req.url,'http://localhost');
  const name = join(output,pathname==='/'?'index.html':pathname);
  if (!name.startsWith(output+sep)) return res.writeHead(404).end();
  const types={'.mjs':'text/javascript','.html':'text/html','.css':'text/css','.json':'application/json',
               '.woff2':'font/woff2','.wasm':'application/wasm','.svg':'image/svg+xml','.txt':'text/plain'};
  try {
    const file=await readFile(name);
    res.writeHead(200,{'Content-Type':types[extname(name)]||'application/octet-stream',...headers});
    res.end(file);
  } catch {res.writeHead(404).end();}
});

function pdfFixture() {
  const stream='BT /F1 14 Tf 65 705 Td (Python and SQL) Tj ET';
  const objects=[
    '<< /Type /Catalog /Pages 2 0 R >>','<< /Type /Pages /Kids [3 0 R] /Count 1 >>',
    '<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>',
    '<< /Length '+stream.length+' >>\nstream\n'+stream+'\nendstream',
    '<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>'];
  let source='%PDF-1.4\n';
  let xref='xref\n0 6\n0000000000 65535 f \n';
  objects.forEach((item,i)=>{
    xref+=String(source.length).padStart(10,'0')+' 00000 n \n';
    source+=(i+1)+' 0 obj\n'+item+'\nendobj\n';
  });
  return Buffer.from(source+xref+'trailer\n<< /Root 1 0 R /Size 6 >>\nstartxref\n'+source.length+'\n%%EOF');
}

const expected=JSON.parse(await readFile('examples/sample_output.json','utf8'));
const comparison=JSON.parse(await readFile('examples/comparison_output.json','utf8'));
const screenshotDir = process.env.RR_TEST_SCREENSHOTS;
let browser;
try {
  if (!live) {
    server.listen(0,'127.0.0.1');
    await once(server,'listening');
  }
  const url=live?'https://rolerhyme.vercel.app':'http://127.0.0.1:'+server.address().port;
  const options=process.env.RR_CHROMIUM ? {executablePath:process.env.RR_CHROMIUM} :
    {channel:process.platform==='win32'?'msedge':'chrome'};
  browser=await chromium.launch({headless:true,...options});
  const page=await browser.newPage({viewport:{width:1440,height:920},acceptDownloads:true});
  page.setDefaultTimeout(15000);
  const errors=[],requests=[];
  page.on('pageerror',e=>{errors.push(e.message);console.error('Browser error',e.message);});
  page.on('console',m=>{if(['warning','error'].includes(m.type())) console.log(m.type(),m.text().slice(0,280));});
  page.on('request',r=>{requests.push([r.method(),r.url(),r.postData()]);});
  page.on('requestfailed',r=>console.error('Failed asset',r.url(),r.failure()));
  const $=sel=>page.locator(sel);
  async function snap(name) {
    await page.evaluate(()=>document.fonts.ready);
    const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>innerWidth);
    assert.equal(overflow,false,'Horizontal overflow on '+name);
    if (await $('#comparison table').isVisible()) {
      const fits = await $('#comparison .scroll').evaluate(el=>el.scrollWidth<=el.clientWidth);
      assert(fits,'Comparison table overflow on '+name);
    }
    if (screenshotDir) await page.screenshot({path:join(screenshotDir,name+'.png'),fullPage:true});
  }
  async function analyze() {
    await $('#analyze').click();
    await page.locator('#results:visible,#notice:visible').first().waitFor({timeout:65000});
    if (await $('#notice').isVisible()) throw new Error(await $('#notice').innerText());
  }
  async function jsonReport() {
    const pending=page.waitForEvent('download');
    await $('#download').click();
    const download=await pending;
    const output=JSON.parse(await readFile(await download.path(),'utf8'));
    await download.delete();
    return output;
  }
  const response=await page.goto(url,{waitUntil:'networkidle'});
  assert.equal(response.status(),200);
  await snap('desktop');
  await $('nav [data-help="privacy"]').click();
  assert.match(await $('#dialogBody').innerText(), /on your device/i);
  await $('#close').click();
  const choosing = page.waitForEvent('filechooser');
  await $('#browse').click();
  const chooser = await choosing;
  assert.equal(await chooser.element().getAttribute('id'), 'resumeFile');
  await page.setViewportSize({width:320,height:640});
  await snap('narrow');
  await page.setViewportSize({width:1440,height:920});
  await $('#analyze').click();
  assert.match(await $('#notice').innerText(),/resume/i);
  await $('nav [data-help="how"]').click();
  assert.equal(await $('#dialog').isVisible(),true);
  await page.keyboard.press('Escape');
  await $('#sample').click();
  await page.waitForFunction(()=>document.getElementById('resume').value.includes('FastAPI'));
  await snap('example');
  await analyze();
  assert.deepEqual(await jsonReport(),expected);
  console.log('PASS — reference JSON and sample report');
  await snap('results');
  await $('#another').click();
  await $('#job').fill(await readFile('examples/second_job_description.txt','utf8'));
  await analyze();
  assert.deepEqual(await jsonReport(),comparison);
  await $('tbody button').last().click();
  assert.equal(await $('.meter strong').innerText(),'11.7%');
  await snap('multiple');
  await page.setViewportSize({width:320,height:640});
  await snap('narrow-comparison');
  assert.equal(await $('tbody tr.selected td:last-child').innerText(),'3');
  await page.setViewportSize({width:768,height:1024});
  await snap('tablet-comparison');
  await page.setViewportSize({width:1440,height:920});
  console.log('PASS — two jobs and role selection');
  await $('#restart').click();
  await $('#confirm').click();
  assert.equal(await $('#resume').inputValue(),'');
  await $('#resumeFile').setInputFiles({name:'probe.pdf',mimeType:'application/pdf',buffer:pdfFixture()});
  await page.waitForFunction(()=>document.getElementById('resume').value||!document.getElementById('notice').hidden);
  assert.match(await $('#resume').inputValue(),/Python and SQL/,await $('#notice').innerText());
  const xml='<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>Required: Python and Docker</w:t></w:r></w:p></w:body></w:document>';
  const docx=zipSync({'word/document.xml': strToU8(xml)});
  await $('#jobFile').setInputFiles({name:'role.docx',mimeType:'application/vnd.openxmlformats-officedocument.wordprocessingml.document',buffer:Buffer.from(docx)});
  await page.waitForFunction(()=>document.getElementById('job').value||!document.getElementById('notice').hidden);
  assert.equal(await $('#job').inputValue(),'Required: Python and Docker');
  await analyze();
  assert.equal(await $('.meter strong').innerText(),'32.1%');
  console.log('PASS — PDF and DOCX extraction, manual score check');
  await $('#edit').click();
  await $('#resumeFile').setInputFiles({name:'test.txt',mimeType:'text/plain',buffer:Buffer.from('SQL PRIVATE_TEST_7819')});
  await page.waitForFunction(()=>document.getElementById('resume').value.includes('PRIVATE_TEST'));
  await $('#job').fill('SQL. Private text <script>alert(1)</script>');
  await analyze();
  const report=await jsonReport();
  assert.equal(report.results[0].skills.coverage,100);
  assert.equal(JSON.stringify(report).includes('PRIVATE_TEST'),false);
  await $('#edit').click();
  await $('#resumeFile').setInputFiles({name:'broken.pdf',mimeType:'application/pdf',buffer:Buffer.from('bad pdf')});
  await $('#notice').waitFor();
  assert.match(await $('#notice').textContent(),/unable|no readable/i);
  await $('#clear').click();
  await $('#confirm').click();
  await page.setViewportSize({width:390,height:844});
  await snap('mobile');
  await $('#toggleResume').click();
  await $('#resume').fill('JS Postgres K8s');
  await $('#job').fill('JavaScript PostgreSQL Kubernetes');
  await analyze();
  assert.equal(await $('.meter strong').innerText(),'100.0%');
  await snap('mobile-report');
  console.log('PASS — TXT, malformed file, clearing, mobile paste and aliases');
  await $('#edit').click();
  await page.setViewportSize({width:320,height:640});
  for (let i=2; i<=10; i++) {
    await $('#addJob').click();
    await $('#job').fill('SQL and Docker');
  }
  assert.equal(await $('#addJob').isVisible(),false);
  assert.equal(await $('#tabs [aria-pressed=true]').innerText(),'Job 10');
  const selectedVisible = await $('#tabs').evaluate(tabs=>{
    const active=tabs.querySelector('.selected');
    return active.offsetLeft >= tabs.scrollLeft &&
      active.offsetLeft + active.offsetWidth <= tabs.scrollLeft + tabs.clientWidth + 1;
  });
  assert(selectedVisible,'Active job should be visible in the tab strip');
  await snap('ten-jobs');
  await analyze();
  assert.equal(await $('tbody tr').count(),10);
  assert.equal(await $('#another').isVisible(),false);
  await snap('ten-results');
  console.log('PASS — small screens and ten-job comparison');
  for(const [method,urlString,body] of requests) {
    if (urlString.startsWith('blob:')||urlString.startsWith('data:')) continue;
    const target=new URL(urlString);
    assert.equal(method,'GET');
    assert.equal(body,null);
    assert.equal(target.origin,url);
    assert.equal(target.search,'');
    assert(!urlString.includes('PRIVATE_TEST'));
  }
  assert.deepEqual(errors,[]);
  console.log('PASS — document inputs stayed local. Requests observed:',requests.length);
} finally {
  if(browser) await browser.close();
  if(server.listening) server.close();
}
