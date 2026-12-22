const test = require('node:test');
const assert = require('node:assert');
const {failureReason} = require('./agent.js');

test('agent failures get a short reason for the app', () => {
  assert.equal(failureReason({name:'GatewayAuthenticationError', message:'Unauthenticated request to AI Gateway.'}), 'not_configured');
  assert.equal(failureReason({name:'GatewayAuthenticationError', statusCode:403, message:'AI Gateway requires a valid credit card on file'}), 'credit_or_tier');
  assert.equal(failureReason({name:'TimeoutError', message:'The operation was aborted due to timeout'}), 'timeout');
  assert.equal(failureReason({name:'GatewayInternalServerError', statusCode:500, message:'oops'}), 'error');
});
