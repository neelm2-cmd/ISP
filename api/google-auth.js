const {OAuth2Client} = require('google-auth-library');

module.exports = async function handler(req, res) {
  res.setHeader('Cache-Control', 'no-store');
  const clientId = process.env.GOOGLE_CLIENT_ID || '';
  if (req.method === 'GET') return res.status(200).json({clientId});
  if (req.method !== 'POST') return res.status(405).json({error:'Method not allowed'});
  if (!clientId) return res.status(503).json({error:'Google sign-in is not configured'});

  const credential = req.body?.credential;
  if (typeof credential !== 'string' || credential.length > 12000)
    return res.status(400).json({error:'Invalid Google credential'});
  try {
    const ticket = await new OAuth2Client(clientId).verifyIdToken({idToken:credential, audience:clientId});
    const p = ticket.getPayload();
    if (!p?.sub || !p.email || p.email_verified !== true)
      return res.status(401).json({error:'Google account could not be verified'});
    return res.status(200).json({user:{id:p.sub, name:p.name || p.given_name || 'MoneyTrail user', email:p.email}});
  } catch {
    return res.status(401).json({error:'Google sign-in could not be verified'});
  }
};
