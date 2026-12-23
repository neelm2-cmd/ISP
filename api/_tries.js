// Who answers, in order: DeepSeek on the job's own key, DeepSeek on the other key, then Mistral in case DeepSeek itself is down.
// Mistral uses key 3 if there is one, because each key allows only one message every few seconds.
module.exports = function tries(first, second) {
  const {LITEROUTER_API_KEY: one, LITEROUTER_API_KEY_2: two, LITEROUTER_API_KEY_3: three, LITEROUTER_MODEL} = process.env, keys = {1: one, 2: two, 3: three};
  const deepseek = [first, second].map(n => ({n, by:'DeepSeek', model: LITEROUTER_MODEL || 'deepseek-v4.1-flash:free'}));
  const n = three ? 3 : one ? 1 : 2;
  return [...deepseek, {n, by:'Mistral', model:'mistral-5-nano:free'}].map(t => ({...t, key: keys[t.n]})).filter(t => t.key);
};
