// A small JSON Web Token (JWT) implementation using HMAC-SHA256 (built into Node.js).
// A token = header.payload.signature. The signature proves the server created it.
const crypto = require('crypto');
const config = require('../config');

const toBase64Url = (text) => Buffer.from(text).toString('base64url');

function sign(payload) {
  const header = toBase64Url(JSON.stringify({ alg: 'HS256', typ: 'JWT' }));
  const expiresAt = Math.floor(Date.now() / 1000) + config.tokenHours * 3600;
  const body = toBase64Url(JSON.stringify({ ...payload, exp: expiresAt }));
  const signature = crypto.createHmac('sha256', config.tokenSecret).update(`${header}.${body}`).digest('base64url');
  return `${header}.${body}.${signature}`;
}

// Returns the payload if the token is valid and not expired, otherwise null.
function verify(token) {
  const parts = String(token || '').split('.');
  if (parts.length !== 3) return null;
  const [header, body, signature] = parts;
  const expected = crypto.createHmac('sha256', config.tokenSecret).update(`${header}.${body}`).digest('base64url');
  if (signature.length !== expected.length ||
      !crypto.timingSafeEqual(Buffer.from(signature), Buffer.from(expected))) {
    return null;
  }
  const payload = JSON.parse(Buffer.from(body, 'base64url').toString());
  if (payload.exp < Math.floor(Date.now() / 1000)) return null;
  return payload;
}

module.exports = { sign, verify };
