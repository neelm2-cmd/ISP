const test = require('node:test');
const assert = require('node:assert');
const {failureReason} = require('./agent.js');

test('agent failures get a short reason for the app', () => {
  assert.equal(failureReason({name:'GatewayAuthenticationError', message:'Unauthenticated request to AI Gateway.'}), 'not_configured');
  assert.equal(failureReason({name:'GatewayAuthenticationError', statusCode:403, message:'AI Gateway requires a valid credit card on file'}), 'credit_or_tier');
  assert.equal(failureReason({name:'TimeoutError', message:'The operation was aborted due to timeout'}), 'timeout');
  assert.equal(failureReason({name:'GatewayInternalServerError', statusCode:500, message:'oops'}), 'error');
});

const handler = require('./agent.js'), categorise = require('./categorise.js');
const call = async (body, reply) => {
  const sent = [], res = {setHeader() {}, status(c) { this.code = c; return this; }, json(b) { this.body = b; return this; }};
  const realFetch = global.fetch, realKey = process.env.LITEROUTER_API_KEY;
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
  delete process.env.LITEROUTER_API_KEY; delete process.env.LITEROUTER_API_KEY_2; delete process.env.LITEROUTER_API_KEY_3; delete process.env.GROQ_API_KEY; delete process.env.AI_GATEWAY_API_KEY;
  Object.assign(process.env, keys); global.fetch = fetchStub;
  try { return await run(); } finally { global.fetch = realFetch; process.env = old; }
};
const reply = () => ({setHeader() {}, status(c) { this.code = c; return this; }, json(b) { this.body = b; return this; }});
const answer = content => ({ok:true, status:200, json: async () => ({choices:[{message:{content}}]})});

test('passwords, OTPs and card numbers are refused; safety questions are not', async () => {
  for (const q of ['my otp is 482913', 'password: Test@123', '4829 is my pin', 'card 4111 1111 1111 1111'])
    assert.equal(handler.hasSecret(q), true, q);
  for (const q of ['Should I share my OTP with you?', 'what is a UPI PIN', 'pin code 380009 bank', 'tax on 1250000'])
    assert.equal(handler.hasSecret(q), false, q);
});

test('categories outside the list are dropped, never guessed', async () => {
  const stub = async () => answer('{"results":[{"category":"Food","confidence":0.9},{"category":"Nonsense","confidence":1}]}');
  await withKeys({LITEROUTER_API_KEY:'a'}, stub, async () => {
    const res = reply();
    await categorise({method:'POST', body:{items:[{description:'x cafe', direction:'out'}, {description:'y', direction:'out'}], categories:['Food','Other']}}, res);
    assert.deepEqual(res.body, {by:'DeepSeek', key:1, results:[{category:'Food', confidence:0.9}, null]});
  });
});

test('the chat uses key 1 and Categorise key 2; each is the other\'s backup', async () => {
  const used = [];
  const stub = failing => async (url, o) => { const key = o.headers.Authorization.slice(7); used.push(key);
    return failing.includes(key) ? {ok:false, status:429, json: async () => ({error:{message:'Rate limit exceeded'}})} : answer('{"results":[{"category":"Food","confidence":0.9}]}'); };
  const ask = async (run, body, failing) => { const res = reply(); used.length = 0;
    await withKeys({LITEROUTER_API_KEY:'one', LITEROUTER_API_KEY_2:'two'}, stub(failing), () => run({method:'POST', body}, res)); return res; };
  const sort = {items:[{description:'x cafe', direction:'out'}], categories:['Food','Other']};
  for (const [run, body, first, second] of [[handler, {question:'What is PPF?'}, 'one', 'two'], [categorise, sort, 'two', 'one']]) {
    const number = {one:1, two:2};
    assert.equal((await ask(run, body, [])).body.key, number[first]); assert.deepEqual(used, [first]);
    assert.equal((await ask(run, body, [first])).body.key, number[second]); assert.deepEqual(used, [first, second]);
    assert.equal((await ask(run, body, ['one', 'two'])).code, 502);
  }
});

test('Mistral answers on key 3 when DeepSeek is down', async () => {
  const stub = async (url, o) => JSON.parse(o.body).model.startsWith('deepseek') ? {ok:false, status:503, json: async () => ({})}
    : answer(`{"results":[{"category":"Food","confidence":0.9}],"seen":"${o.headers.Authorization}"}`);
  for (const [run, body] of [[handler, {question:'What is PPF?'}], [categorise, {items:[{description:'x cafe', direction:'out'}], categories:['Food','Other']}]]) {
    const three = reply(), none = reply();
    await withKeys({LITEROUTER_API_KEY:'one', LITEROUTER_API_KEY_2:'two', LITEROUTER_API_KEY_3:'three'}, stub, () => run({method:'POST', body}, three));
    assert.deepEqual([three.body.by, three.body.key], ['Mistral', 3]);
    await withKeys({LITEROUTER_API_KEY:'one', LITEROUTER_API_KEY_2:'two'}, stub, () => run({method:'POST', body}, none));
    assert.deepEqual([none.body.by, none.body.key], ['Mistral', 1]);
  }
});

test('Groq answers when LiteRouter is down, with its page links and without its source marks', async () => {
  const stub = async (url, o) => { if (url.includes('literouter')) throw new TypeError('fetch failed');
    assert.equal(o.headers.Authorization, 'Bearer g');
    const isSort = o.body.includes('You sort Indian bank'), opened = title => ({name:'browser.open', search_results:{results:[{title, url:'https://www.rbi.org.in/x'}]}});
    return {ok:true, status:200, json: async () => ({choices:[{message:{content: isSort ? '{"results":[{"category":"Food","confidence":0.9}]}' : 'It is 6.00%【1†L18-L20】.', executed_tools: [opened('RBI - viewing lines [0 - 9] of 9'), opened('RBI again')]}}]})}; };
  const chat = reply(), sort = reply(), keys = {LITEROUTER_API_KEY:'one', LITEROUTER_API_KEY_2:'two', GROQ_API_KEY:'g'};
  await withKeys(keys, stub, () => handler({method:'POST', body:{question:'What is the repo rate?'}}, chat));
  await withKeys(keys, stub, () => categorise({method:'POST', body:{items:[{description:'x cafe', direction:'out'}], categories:['Food','Other']}}, sort));
  assert.deepEqual(chat.body, {answer:'It is 6.00%.', sources:[{url:'https://www.rbi.org.in/x', title:'RBI'}], key:'groq', by:'GPT-OSS'});
  assert.deepEqual(sort.body, {by:'GPT-OSS', key:'groq', results:[{category:'Food', confidence:0.9}]});
});

test('a failed chat names what each AI replied, never the key, and pasted spaces are ignored', async () => {
  const res = reply(), sent = [];
  const stub = async (url, o) => { sent.push(o.headers.Authorization); return {ok:false, status: url.includes('groq') ? 401 : 429, json: async () => ({})}; };
  await withKeys({LITEROUTER_API_KEY:' one ', GROQ_API_KEY:'g\n'}, stub, () => handler({method:'POST', body:{question:'What is PPF?'}}, res));
  assert.deepEqual(res.body.tried, ['DeepSeek 1: 429', 'Mistral 1: 429', 'GPT-OSS groq: 401']);
  assert.deepEqual(sent, ['Bearer one', 'Bearer one', 'Bearer g']);
});

test('Categorise asks Groq first, then DeepSeek; the chat asks DeepSeek first', async () => {
  const keys = {LITEROUTER_API_KEY:'one', LITEROUTER_API_KEY_2:'two', GROQ_API_KEY:'g'}, sort = {items:[{description:'x cafe', direction:'out'}], categories:['Food','Other']};
  const stub = groqWorks => async url => url.includes('groq') && !groqWorks ? {ok:false, status:429, json: async () => ({})} : answer('{"results":[{"category":"Food","confidence":0.9}]}');
  const ask = async (run, body, groqWorks) => { const res = reply(); await withKeys(keys, stub(groqWorks), () => run({method:'POST', body}, res)); return [res.body.by, res.body.key]; };
  assert.deepEqual(await ask(categorise, sort, true), ['GPT-OSS', 'groq']);
  assert.deepEqual(await ask(categorise, sort, false), ['DeepSeek', 2]);
  assert.deepEqual(await ask(handler, {question:'What is PPF?'}, true), ['DeepSeek', 1]);
});
