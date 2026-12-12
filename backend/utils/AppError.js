// AppError.js – an error that also carries an HTTP status code.
// 400 = bad input, 401 = not logged in, 403 = forbidden, 404 = not found.

class AppError extends Error {         // our class inherits from JavaScript's built-in Error class
  constructor(status, message) {      // called with: new AppError(404, 'Opportunity not found')
    super(message);                    // gives the message to the parent Error class
    this.status = status;              // stores the HTTP status, read by the error handler in server.js
  }
}

module.exports = AppError;             // makes the class available to other files
