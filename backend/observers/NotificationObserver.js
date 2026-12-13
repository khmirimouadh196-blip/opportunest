// NotificationObserver.js – the Observer "interface" of the Observer pattern (see Subject.js).
// JavaScript has no interfaces, so we use a class whose method must be redefined.

class NotificationObserver {
  update(event) {                                  // event = { userId, email, message }
    throw new Error('update() must be implemented by the concrete observer'); // forces subclasses to redefine it
  }
}

module.exports = NotificationObserver;             // exports the interface
