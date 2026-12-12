// NotificationObserver.js – the OBSERVER interface of the Observer pattern.
// JavaScript has no interfaces, so we use a class whose method must be redefined.

class NotificationObserver {
  update(event) {                                  // event = { userId, email, message }
    throw new Error('update() must be implemented by the concrete observer'); // forces subclasses to redefine it
  }
}

module.exports = NotificationObserver;             // exports the interface
