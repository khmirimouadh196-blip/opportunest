// EmailNotifier.js – concrete observer 2: sends an email through the external Email Service.
// For the demo the email is SIMULATED (printed in the terminal). Sending real emails needs an
// SMTP server, which is planned future work (see the deployment diagram).

const NotificationObserver = require('./NotificationObserver'); // the Observer interface

class EmailNotifier extends NotificationObserver {
  async update(event) {                            // called by a Subject
    console.log(`[EmailNotifier] (simulated) To: ${event.email} | ${event.message}`); // what the email would say
  }
}

module.exports = EmailNotifier;                    // exports the class
