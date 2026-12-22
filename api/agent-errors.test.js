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
