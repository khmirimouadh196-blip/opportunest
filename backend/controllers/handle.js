// Wraps an async route so any error is sent to the error handler in server.js.
module.exports = (fn) => (req, res, next) => Promise.resolve(fn(req, res, next)).catch(next);
