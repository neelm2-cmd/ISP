// Who answers, in order: DeepSeek on the job's own key, DeepSeek on the other key, Mistral in case DeepSeek is down, then GPT-OSS on Groq in case LiteRouter is down.
// Mistral uses key 3 if there is one, because each key allows only one message every few seconds.
module.exports = function tries(first, second) {
  const {LITEROUTER_API_KEY: one, LITEROUTER_API_KEY_2: two, LITEROUTER_API_KEY_3: three, LITEROUTER_MODEL, GROQ_API_KEY: groq} = process.env, keys = {1: one, 2: two, 3: three, groq};
  const router = {url:'https://api.literouter.com/v1/chat/completions', search:'web_search'};
  const deepseek = [first, second].map(n => ({...router, n, by:'DeepSeek', model: LITEROUTER_MODEL || 'deepseek-v4.1-flash:free'}));
  return [...deepseek, {...router, n: three ? 3 : one ? 1 : 2, by:'Mistral', model:'mistral-5-nano:free'},
    {url:'https://api.groq.com/openai/v1/chat/completions', search:'browser_search', n:'groq', by:'GPT-OSS', model:'openai/gpt-oss-120b'}]
    .map(t => ({...t, key: keys[t.n]?.trim()})).filter(t => t.key);
};
