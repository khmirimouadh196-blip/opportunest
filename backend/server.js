// OpportuNest backend – entry point.
// Builds the layers (repositories → services → controllers), connects the observers,
// serves the frontend pages and starts the web server.
const path = require('path');
const express = require('express');
const config = require('./config');

// Persistence layer
const UserRepository = require('./repositories/UserRepository');
const OpportunityRepository = require('./repositories/OpportunityRepository');
const BookmarkRepository = require('./repositories/BookmarkRepository');
const ApplicationRepository = require('./repositories/ApplicationRepository');
const NotificationRepository = require('./repositories/NotificationRepository');
// Business layer
const AuthService = require('./services/AuthService');
const OpportunityService = require('./services/OpportunityService');
const BookmarkService = require('./services/BookmarkService');
const ApplicationService = require('./services/ApplicationService');
const NotificationService = require('./services/NotificationService');
// Observers
const InAppNotifier = require('./observers/InAppNotifier');
const EmailNotifier = require('./observers/EmailNotifier');

const userRepo = new UserRepository();
const opportunityRepo = new OpportunityRepository();
const bookmarkRepo = new BookmarkRepository();
const applicationRepo = new ApplicationRepository();
const notificationRepo = new NotificationRepository();

const authService = new AuthService(userRepo);
const opportunityService = new OpportunityService(opportunityRepo);
const bookmarkService = new BookmarkService(bookmarkRepo, opportunityRepo);
const applicationService = new ApplicationService(applicationRepo, opportunityRepo);
const notificationService = new NotificationService(notificationRepo);

// Observer pattern: subscribe the observers to the subject.
applicationService.attach(new InAppNotifier(notificationRepo));
applicationService.attach(new EmailNotifier());

const app = express();
app.use(express.json());

// REST API
app.use('/api', require('./controllers/authController')(authService));
app.use('/api', require('./controllers/opportunityController')(opportunityService));
app.use('/api', require('./controllers/bookmarkController')(bookmarkService));
app.use('/api', require('./controllers/applicationController')(applicationService));
app.use('/api', require('./controllers/notificationController')(notificationService));
app.use('/api', (req, res) => res.status(404).json({ error: 'Unknown API route' }));

// Frontend (HTML / CSS / JS pages)
app.use(express.static(path.join(__dirname, '..', 'frontend')));

// Error handler: known errors keep their status, others become 500.
app.use((err, req, res, next) => {
  if (err.status) return res.status(err.status).json({ error: err.message });
  if (err.code === 'ECONNREFUSED') {
    return res.status(500).json({ error: 'Cannot reach MySQL. Start MySQL in the XAMPP Control Panel.' });
  }
  console.error(err);
  res.status(500).json({ error: 'Something went wrong on the server' });
});

app.listen(config.port, () => {
  console.log(`OpportuNest is running: open http://localhost:${config.port} in your browser`);
});
