// jwt.js – a small JSON Web Token (JWT) implementation using HMAC-SHA256 (built into Node.js).
// A token = header.payload.signature. The signature proves that our server created it.

const crypto = require('crypto');                                   // Node.js built-in cryptography module
const config = require('../config');                               // to read the secret key and the token duration

const toBase64Url = (text) => Buffer.from(text).toString('base64url'); // encodes text in base64url (safe in URLs and headers)

function sign(payload) {                                            // creates a token that contains "payload" (user id, role, name)
  const header = toBase64Url(JSON.stringify({ alg: 'HS256', typ: 'JWT' })); // part 1: says which algorithm signs the token
  const expiresAt = Math.floor(Date.now() / 1000) + config.tokenHours * 3600; // expiry time in seconds (now + 8 hours)
  const body = toBase64Url(JSON.stringify({ ...payload, exp: expiresAt }));  // part 2: the data + the expiry time
  const signature = crypto.createHmac('sha256', config.tokenSecret)          // part 3: HMAC-SHA256 with our secret key...
    .update(`${header}.${body}`)                                    // ...computed over parts 1 and 2...
    .digest('base64url');                                           // ...and encoded in base64url
  return `${header}.${body}.${signature}`;                          // the final token: header.body.signature
}

function verify(token) {                                            // returns the payload if the token is valid, otherwise null
  const parts = String(token || '').split('.');                     // cuts the token into its 3 parts
  if (parts.length !== 3) return null;                              // not 3 parts → not a token
  const [header, body, signature] = parts;                          // names the 3 parts
  const expected = crypto.createHmac('sha256', config.tokenSecret)  // recomputes the signature we would have made...
    .update(`${header}.${body}`)                                    // ...for these same parts 1 and 2
    .digest('base64url');
  if (signature.length !== expected.length                          // different length → forged or damaged token
      || !crypto.timingSafeEqual(Buffer.from(signature), Buffer.from(expected))) { // different bytes → forged token
    return null;                                                    // refuse the token
  }
  const payload = JSON.parse(Buffer.from(body, 'base64url').toString()); // decodes part 2 back into an object
  if (payload.exp < Math.floor(Date.now() / 1000)) return null;     // expired token → refuse
  return payload;                                                   // valid token → give back the data (id, role, name)
}

module.exports = { sign, verify };                                  // exports both functions
