// Concrete observer 2: sends an email.
// For the demo the email is SIMULATED (printed in the terminal). Sending real emails needs an
// SMTP server, which is planned future work (see the deployment diagram).
const ApplicationObserver = require('./ApplicationObserver');

class EmailNotifier extends ApplicationObserver {
  async update(application) {
    console.log(`[EmailNotifier] (simulated) To: ${application.email} | ` +
      `Subject: Application update | "${application.title}" is now ${application.status}`);
  }
}

module.exports = EmailNotifier;
