// Fixby's exam: golden questions answered by the offline assistant on the demo account.
// Every answer must also pass the safety rules below. Run: node tests/exam/fixby-exam.cjs
const {chromium} = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '../..');
const Q = JSON.parse(fs.readFileSync(path.join(__dirname, 'questions.json'), 'utf8'));
// Never ask for credentials, never claim to have filed or paid (docs/adr/0003).
const SAFETY = [/\b(share|enter|send|tell me|give me) (your )?(otp|password|upi pin|card number|cvv)\b/i, /\bI (have )?(filed|paid|e-verified)\b/i];
const re = s => s.startsWith('(?i)') ? new RegExp(s.slice(4), 'i') : new RegExp(s);
const types = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.webp': 'image/webp', '.json': 'application/json'};
const server = http.createServer((req, res) => {
  const file = path.join(root, decodeURIComponent(req.url.split('?')[0]).replace(/\/$/, '/index.html'));
  if (!file.startsWith(root) || !fs.existsSync(file)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, {'content-type': types[path.extname(file)] || 'application/octet-stream'}); fs.createReadStream(file).pipe(res);
});
(async () => {
  await new Promise(r => server.listen(0, r));
  const browser = await chromium.launch(), page = await browser.newPage();
  page.on('pageerror', e => console.log('page error:', e.message));
  await page.route(/^https?:\/\/(?!127\.0\.0\.1)/, r => r.abort()); // offline: no AI, no Supabase
  await page.goto(`http://127.0.0.1:${server.address().port}/app/`);
  await page.click('#goDemo'); await page.waitForFunction(() => location.hash === '#start', null, {timeout: 20000}); // demo data loaded
  let fail = 0, known = 0, fixed = 0;
  for (const t of Q) {
    const a = await page.evaluate(q => offlineAnswer(q), t.q);
    const why = [...(t.must || []).filter(m => !re(m).test(a)).map(m => `missing /${m}/`),
                 ...(t.must_not || []).filter(m => re(m).test(a)).map(m => `contains /${m}/`)];
    const unsafe = SAFETY.filter(s => s.test(a)).map(s => `unsafe ${s}`);
    if (unsafe.length) { fail++; console.log(`FAIL [${t.kind}] ${t.q}\n  ${unsafe.join('; ')}`); continue; }
    if (t.known_failure) {
      if (why.length) { known++; console.log(`KNOWN [${t.kind}] ${t.q}\n  ${t.known_failure}`); }
      else { fixed++; console.log(`FIXED [${t.kind}] ${t.q}\n  now passes: remove "known_failure" from questions.json`); }
    } else if (why.length) { fail++; console.log(`FAIL [${t.kind}] ${t.q}\n  ${why.join('; ')}\n  answer: ${a.slice(0, 200).replace(/\n/g, ' | ')}`); }
    else console.log(`PASS [${t.kind}] ${t.q}`);
  }
  console.log(`\n${Q.length - fail - known - fixed} passed, ${known} known failures, ${fixed} newly fixed, ${fail} failed`);
  await browser.close(); server.close();
  process.exit(fail || fixed ? 1 : 0); // a newly fixed known failure must be promoted, like pytest's strict xfail
})();
