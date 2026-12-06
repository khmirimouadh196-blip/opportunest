// An error with an HTTP status code (400 = bad input, 401 = not logged in, 403 = forbidden, 404 = not found).
class AppError extends Error {
  constructor(status, message) {
    super(message);
    this.status = status;
  }
}

module.exports = AppError;
