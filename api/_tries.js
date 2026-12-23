// Which AI answers each job, in order; the next one is tried when one fails.
// Groq is a separate company from LiteRouter, so one of them being down never stops a job.
const ORDER = {chat: ['deepseek1', 'deepseek2', 'mistral', 'groq'], sort: ['groq', 'deepseek2', 'deepseek1', 'mistral']};
module.exports = function tries(job) {
  const {LITEROUTER_API_KEY: one, LITEROUTER_API_KEY_2: two, LITEROUTER_API_KEY_3: three, LITEROUTER_MODEL, GROQ_API_KEY} = process.env;
  const router = {url:'https://api.literouter.com/v1/chat/completions', search:'web_search'}, deepseek = {...router, by:'DeepSeek', model: LITEROUTER_MODEL || 'deepseek-v4.1-flash:free'};
  const ai = {
    deepseek1: {...deepseek, n: 1, key: one},
    deepseek2: {...deepseek, n: 2, key: two},
    // Key 3 if there is one, because each key allows only one message every few seconds.
    mistral: {...router, by:'Mistral', model:'mistral-5-nano:free', n: three ? 3 : one ? 1 : 2, key: three || one || two},
    groq: {url:'https://api.groq.com/openai/v1/chat/completions', search:'browser_search', by:'GPT-OSS', model:'openai/gpt-oss-120b', n:'groq', key: GROQ_API_KEY}
  };
  return ORDER[job].map(k => ({...ai[k], key: ai[k].key?.trim()})).filter(t => t.key);
};
