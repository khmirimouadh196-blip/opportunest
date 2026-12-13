# app_error.py – an error that also carries an HTTP status code.
# 400 = bad input, 401 = not logged in, 403 = forbidden, 404 = not found.


class AppError(Exception):               # our class inherits from Python's built-in Exception class
    def __init__(self, status, message):  # called with: AppError(404, "Opportunity not found")
        super().__init__(message)        # gives the message to the parent Exception class
        self.status = status             # the HTTP status, read by the error handler in app.py
        self.message = message
