// auth.js – middleware that checks the login token sent by the browser ("Authorization: Bearer <token>").
// A middleware is a function that runs BEFORE the route; it can stop the request or let it continue with next().

const jwt = require('../utils/jwt');               // to verify tokens

function requireAuth(req, res, next) {             // lets the request continue only if the user is logged in
  const header = req.headers.authorization || '';  // reads the "Authorization" header ('' if missing)
  const token = header.startsWith('Bearer ') ? header.slice(7) : null; // removes the word "Bearer " to keep only the token
  const payload = jwt.verify(token);               // checks the signature and the expiry
  if (!payload) {                                  // no token, fake token or expired token
    return res.status(401).json({ error: 'Please log in first' }); // 401 = not logged in; the route does not run
  }
  req.user = { id: payload.id, role: payload.role, name: payload.name }; // stores who is calling, for the next functions
  next();                                          // continue to the route
}

function requireRole(...roles) {                   // creates a middleware that accepts only some roles, e.g. requireRole('ADMIN')
  return (req, res, next) => {                     // the middleware itself
    if (!req.user || !roles.includes(req.user.role)) { // not logged in, or role not in the allowed list
      return res.status(403).json({ error: 'You do not have permission to do this' }); // 403 = forbidden
    }
    next();                                        // role is allowed: continue
  };
}

module.exports = { requireAuth, requireRole };     // exports both middlewares
