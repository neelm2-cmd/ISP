const test = require('node:test');
const assert = require('node:assert');
const {failureReason} = require('./agent.js');

test('agent failures get a short reason for the app', () => {
  assert.equal(failureReason({name:'GatewayAuthenticationError', message:'Unauthenticated request to AI Gateway.'}), 'not_configured');
  assert.equal(failureReason({name:'GatewayAuthenticationError', statusCode:403, message:'AI Gateway requires a valid credit card on file'}), 'credit_or_tier');
  assert.equal(failureReason({name:'TimeoutError', message:'The operation was aborted due to timeout'}), 'timeout');
  assert.equal(failureReason({name:'GatewayInternalServerError', statusCode:500, message:'oops'}), 'error');
});

const handler = require('./agent.js');
const call = async (body, reply) => {
  const sent = [], res = {setHeader() {}, status(c) { this.code = c; return this; }, json(b) { this.body = b; return this; }};
  const realFetch = global.fetch, realKey = process.env.LITEROUTER_API_KEY;
  delete process.env.GEMINI_API_KEY;
  process.env.LITEROUTER_API_KEY = 'test';
  global.fetch = async (url, o) => { sent.push(JSON.parse(o.body)); return {ok:true, status:200, json: async () => ({choices:[{message:{content:reply}}]})}; };
  try { await handler({method:'POST', body}, res); } finally { global.fetch = realFetch; if (realKey === undefined) delete process.env.LITEROUTER_API_KEY; else process.env.LITEROUTER_API_KEY = realKey; }
  return {res, sent};
};

test('LiteRouter searches only when no personal data is in the request', async () => {
  const general = await call({question:'What is the latest repo rate?'}, 'It is in [RBI](https://www.rbi.org.in/a).');
  assert.equal(general.sent[0].tools[0].type, 'web_search');
  assert.deepEqual(general.res.body.sources, [{url:'https://www.rbi.org.in/a', title:'RBI'}]);
  const personal = await call({question:'What did I spend?', context:{total:5}}, 'ok');
  assert.equal(personal.sent[0].tools, undefined);
  for (const q of ['tax on Rs 1250000', 'is ABCDE1234F valid', 'who is a@b.com', 'aadhaar 1234 5678 9012'])
    assert.equal(handler.maySearch(q, ''), false, q);
});

test('a LiteRouter setup notice is an error, not an answer', async () => {
  const {res} = await call({question:'hello'}, '**Chat memory setup required for this model**\n\n[LiteRouter] Please log in.');
  assert.equal(res.code, 502);
});

const withKeys = async (keys, fetchStub, run) => {
  const realFetch = global.fetch, old = {...process.env};
  delete process.env.LITEROUTER_API_KEY; delete process.env.GEMINI_API_KEY; delete process.env.AI_GATEWAY_API_KEY;
  Object.assign(process.env, keys); global.fetch = fetchStub;
  try { return await run(); } finally { global.fetch = realFetch; process.env = old; }
};
const reply = () => ({setHeader() {}, status(c) { this.code = c; return this; }, json(b) { this.body = b; return this; }});
const answer = content => ({ok:true, status:200, json: async () => ({choices:[{message:{content}}]})});

const google = (text, uri) => ({ok:true, status:200, json: async () => ({candidates:[{content:{parts:[{text}]}, groundingMetadata: uri && {groundingChunks:[{web:{uri, title:'rbi.org.in'}}]}}]})});
const askAgent = async (body, stub) => { const res = reply(); await withKeys({LITEROUTER_API_KEY:'a', GEMINI_API_KEY:'b'}, stub, () => handler({method:'POST', body}, res)); return res.body; };

test('Gemini answers first and searches Google; DeepSeek takes over when it fails', async () => {
  const latest = {question:'What is the latest repo rate?'};
  const good = await askAgent(latest, async url => url.includes(':generateContent') ? google('6%', 'https://vertexaisearch.cloud.google.com/x') : answer('deepseek'));
  assert.deepEqual(good, {answer:'6%', sources:[{url:'https://vertexaisearch.cloud.google.com/x', title:'rbi.org.in'}], by:'Gemini'});
  const unsearched = await askAgent(latest, async url => url.includes(':generateContent') ? google('from memory') : answer('deepseek'));
  assert.equal(unsearched.by, 'DeepSeek');
});

test('a wrong amount from Gemini is never shown, and real records never reach it', async () => {
  const body = demo_data => ({question:'What is my tax?', context:{demo_data, tax:144578.4}}), called = [];
  const stub = text => async url => { called.push(url); return answer(url.includes('literouter') ? 'deepseek' : text); };
  assert.equal((await askAgent(body(true), stub('Tax is ₹1,44,578'))).by, 'Gemini');
  assert.equal((await askAgent(body(true), stub('Tax is ₹1,44,780'))).by, 'DeepSeek');
  called.length = 0;
  assert.equal((await askAgent(body(false), stub('Tax is ₹1,44,578'))).by, 'DeepSeek');
  assert.ok(called.every(u => !u.includes('googleapis')));
});

test('passwords, OTPs and card numbers are refused; safety questions are not', async () => {
  for (const q of ['my otp is 482913', 'password: Test@123', '4829 is my pin', 'card 4111 1111 1111 1111'])
    assert.equal(handler.hasSecret(q), true, q);
  for (const q of ['Should I share my OTP with you?', 'what is a UPI PIN', 'pin code 380009 bank', 'tax on 1250000'])
    assert.equal(handler.hasSecret(q), false, q);
});

test('categories: Gemini takes over when Jev fails', async () => {
  const jev = require('./jev.js');
  const stub = async url => url.includes('ai-gateway') ? {ok:false, status:403} : answer('{"results":[{"category":"Food","confidence":0.9},{"category":"Nonsense","confidence":1}]}');
  await withKeys({AI_GATEWAY_API_KEY:'a', GEMINI_API_KEY:'b'}, stub, async () => {
    const res = reply();
    await jev({method:'POST', body:{items:[{description:'x cafe', direction:'out'}, {description:'y', direction:'out'}], categories:['Food','Other']}}, res);
    assert.deepEqual(res.body, {by:'Gemini', results:[{category:'Food', confidence:0.9}, null]});
  });
});
