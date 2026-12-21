const test = require('node:test');
const assert = require('node:assert/strict');
const agent = require('./agent');

test('RAG retrieves relevant Indian finance notes and their official links', () => {
  const results = agent.retrieve('How does the RBI repo rate affect my home loan EMI?');
  assert.ok(results.length > 0);
  assert.match(results[0].title.toLowerCase(), /repo rate/);
  assert.match(results[0].url, /^https:\/\//);
});

test('explicit online search and current-fact questions require web search', () => {
  assert.equal(agent.explicitlyRequestsSearch('Please search the internet for RBI rules'), true);
  assert.equal(agent.asksForCurrentFacts('What is the latest repo rate today?'), true);
  assert.equal(agent.asksForCurrentFacts('Explain compound interest simply'), false);
});

test('public web query strips personal transaction details and amounts', () => {
  const query = agent.safeSearchQuery('What is the latest rule for payment to Blue Lotus Clinic for ₹22,450?', {
    search_transactions:[{description:'Blue Lotus Clinic', amount:22450, account:'Personal Savings'}]
  });
  assert.doesNotMatch(query, /Blue Lotus Clinic|22,?450|Personal Savings/i);
  assert.match(query, /latest rule/i);
});
