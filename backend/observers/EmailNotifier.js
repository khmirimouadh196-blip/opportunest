// EmailNotifier.js – concrete observer 2: the use case "Send email notification".
// It talks to the external actor "Email Service". For the demo the email is SIMULATED
// (printed in the terminal). Sending real emails needs an SMTP server (future work).

const NotificationObserver = require('./NotificationObserver'); // the Observer interface

class EmailNotifier extends NotificationObserver { // a concrete observer
  async update(event) {                            // called by a Subject when something happens
    if (!event.email) return;                      // no address → nothing to send
    console.log(`[Email Service] (simulated) To: ${event.email} | Subject: OpportuNest | ${event.message}`); // what the email would say
  }
}

module.exports = EmailNotifier;                    // exports the class
