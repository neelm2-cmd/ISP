module.exports = async function handler(req, res) {
  if (req.method !== 'POST') return res.status(405).json({error:'POST required'});
  if (!process.env.AI_GATEWAY_API_KEY) return res.status(503).json({error:'Gateway not configured'});
  const {description, direction, categories} = req.body || {};
  if (typeof description !== 'string' || !Array.isArray(categories) ||
      categories.length < 2 || categories.length > 80 ||
      categories.some(c=>typeof c !== 'string' || c.length > 60))
    return res.status(400).json({error:'Invalid category request'});
  try {
    const criteria = Object.fromEntries(categories.map(c=>[c,c]));
    const response = await fetch('https://ai-gateway.vercel.sh/v1/evaluate',{
      method:'POST',
      headers:{Authorization:'Bearer '+process.env.AI_GATEWAY_API_KEY,'Content-Type':'application/json'},
      body:JSON.stringify({model:'typesafe-ai/jev',
        state:'Indian bank transaction. Merchant description: '+description.slice(0,120)+'; direction: '+(direction==='in'?'credit':'debit'),
        questions:{category:{type:'choice',instructions:'Choose the best spending or income category. Choose Other when unclear.',criteria}}}),
      signal:AbortSignal.timeout(12000)
    });
    if (!response.ok) throw new Error('Provider unavailable');
    const result = await response.json(), a = result.answers?.category;
    if (!a || !categories.includes(a.choice) || !Number.isFinite(a.confidence)) throw new Error('Invalid response');
    return res.status(200).json({category:a.choice,confidence:a.confidence});
  } catch { return res.status(502).json({error:'Category suggestion unavailable'}); }
};
