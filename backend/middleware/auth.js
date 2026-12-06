// Checks the login token sent by the browser ("Authorization: Bearer <token>").
const jwt = require('../utils/jwt');

function requireAuth(req, res, next) {
  const header = req.headers.authorization || '';
  const token = header.startsWith('Bearer ') ? header.slice(7) : null;
  const payload = jwt.verify(token);
  if (!payload) {
    return res.status(401).json({ error: 'Please log in first' });
  }
  req.user = { id: payload.id, role: payload.role, name: payload.name };
  next();
}

// Only lets the listed roles continue, e.g. requireRole('CLUB_MEMBER', 'ADMIN').
function requireRole(...roles) {
  return (req, res, next) => {
    if (!req.user || !roles.includes(req.user.role)) {
      return res.status(403).json({ error: 'You do not have permission to do this' });
    }
    next();
  };
}

module.exports = { requireAuth, requireRole };
