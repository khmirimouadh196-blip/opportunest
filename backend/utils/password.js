// password.js – password hashing with scrypt (built into Node.js, no extra library needed).
// We store "salt:hash" in the database, never the password itself.

const crypto = require('crypto');                                   // Node.js built-in cryptography module

function hashPassword(password) {                                   // turns a password into "salt:hash"
  const salt = crypto.randomBytes(16).toString('hex');              // 16 random bytes = a different salt for every user
  const hash = crypto.scryptSync(password, salt, 64).toString('hex'); // scrypt mixes password + salt into a 64-byte hash
  return `${salt}:${hash}`;                                          // we keep the salt to check the password later
}

function checkPassword(password, stored) {                          // true if "password" matches the stored "salt:hash"
  const [salt, hash] = String(stored).split(':');                   // splits the stored text into its salt and its hash
  if (!salt || !hash) return false;                                 // badly formatted value → refuse
  const candidate = crypto.scryptSync(password, salt, 64);          // hashes the typed password with the SAME salt
  const expected = Buffer.from(hash, 'hex');                        // converts the stored hash from text to bytes
  return expected.length === candidate.length                       // both must have the same length...
    && crypto.timingSafeEqual(candidate, expected);                 // ...and the same bytes (compared in constant time against timing attacks)
}

module.exports = { hashPassword, checkPassword };                   // exports both functions
