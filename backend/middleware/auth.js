// auth.js – middleware that checks the login token sent by the browser ("Authorization: Bearer <token>").
// A middleware is a function that runs BEFORE the route; it can stop the request or let it continue with next().

const jwt = require('../utils/jwt');               // to verify tokens

let isAccountActive = async () => true;            // replaced in server.js by AuthService.isActive (keeps this file free of SQL)

function setAccountChecker(fn) {                   // server.js gives the function that checks if an account is still ACTIVE
  isAccountActive = fn;
}

async function requireAuth(req, res, next) {       // lets the request continue only if the user is logged in and active
  try {
    const header = req.headers.authorization || '';                       // reads the "Authorization" header
    const token = header.startsWith('Bearer ') ? header.slice(7) : null;  // keeps only the token
    const payload = jwt.verify(token);                                    // checks the signature and the expiry
    if (!payload) return res.status(401).json({ error: 'Please log in first' }); // 401 = not logged in
    if (!(await isAccountActive(payload.id))) {                           // blocked (or deleted) since the login
      return res.status(401).json({ error: 'Your account is not active any more' });
    }
    req.user = { id: payload.id, role: payload.role, name: payload.name }; // who is calling, for the next functions
    next();                                                               // continue to the route
  } catch (err) {
    next(err);                                                            // e.g. MySQL stopped → error handler
  }
}

function requireRole(...roles) {                   // e.g. requireRole('ADMIN')
  return (req, res, next) => {
    if (!req.user || !roles.includes(req.user.role)) {
      return res.status(403).json({ error: 'You do not have permission to do this' }); // 403 = forbidden
    }
    next();
  };
}

module.exports = { requireAuth, requireRole, setAccountChecker }; // exports the middlewares
