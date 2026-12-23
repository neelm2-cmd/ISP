// Which AI answers each job, in order; the next one is tried when one fails.
// Groq is a separate company from LiteRouter, so one of them being down never stops a job.
const ORDER = {chat: ['deepseek1', 'deepseek2', 'gptoss', 'qwen'], sort: ['gptoss', 'deepseek2', 'deepseek1', 'qwen']};
module.exports = function tries(job) {
  const {LITEROUTER_API_KEY: one, LITEROUTER_API_KEY_2: two, LITEROUTER_MODEL, GROQ_API_KEY} = process.env;
  const deepseek = {url:'https://api.literouter.com/v1/chat/completions', search:'web_search', by:'DeepSeek', model: LITEROUTER_MODEL || 'deepseek-v4.1-flash:free'};
  const groq = {url:'https://api.groq.com/openai/v1/chat/completions', n:'groq', key: GROQ_API_KEY};
  const ai = {
    deepseek1: {...deepseek, n: 1, key: one},
    deepseek2: {...deepseek, n: 2, key: two},
    gptoss: {...groq, search:'browser_search', by:'GPT-OSS', model:'openai/gpt-oss-120b'},
    // Groq counts each model's daily limit separately. Qwen has no web search there.
    qwen: {...groq, by:'Qwen', model:'qwen/qwen3.8-27b'}
  };
  return ORDER[job].map(k => ({...ai[k], key: ai[k].key?.trim()})).filter(t => t.key);
};
