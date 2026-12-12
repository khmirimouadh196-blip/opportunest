// server.js – the entry point of the backend (started by "npm start").
// It builds the layers (repositories → services → controllers), connects the observers,
// serves the frontend pages and starts the web server.

const path = require('path');                      // built-in module to build file paths
const express = require('express');                // the Express library: web server and REST API
const config = require('./config');               // our settings (port, database, ...)
const { setAccountChecker } = require('./middleware/auth'); // lets the middleware ask if an account is still active

// ---------- Persistence layer: one repository per table ----------
const UserRepository = require('./repositories/UserRepository');
const OpportunityRepository = require('./repositories/OpportunityRepository');
const BookmarkRepository = require('./repositories/BookmarkRepository');
const ApplicationRepository = require('./repositories/ApplicationRepository');
const NoteRepository = require('./repositories/NoteRepository');
const CvRepository = require('./repositories/CvRepository');
const ReportRepository = require('./repositories/ReportRepository');
const ReviewDecisionRepository = require('./repositories/ReviewDecisionRepository');
const NotificationRepository = require('./repositories/NotificationRepository');

// ---------- Business layer: the rules of the app ----------
const AuthService = require('./services/AuthService');
const OpportunityService = require('./services/OpportunityService');   // uses the Factory Method
const BookmarkService = require('./services/BookmarkService');
const ApplicationService = require('./services/ApplicationService');   // Subject (Observer)
const AdminService = require('./services/AdminService');               // Subject (Observer)
const CvService = require('./services/CvService');
const ReportService = require('./services/ReportService');
const NotificationService = require('./services/NotificationService');

// ---------- Observers (Observer pattern) ----------
const InAppNotifier = require('./observers/InAppNotifier');  // saves a notification for the bell
const EmailNotifier = require('./observers/EmailNotifier');  // "sends" an email (simulated)

// Create one object of each repository (they all share the Database Singleton)
const userRepo = new UserRepository();
const opportunityRepo = new OpportunityRepository();
const bookmarkRepo = new BookmarkRepository();
const applicationRepo = new ApplicationRepository();
const noteRepo = new NoteRepository();
const cvRepo = new CvRepository();
const reportRepo = new ReportRepository();
const decisionRepo = new ReviewDecisionRepository();
const notificationRepo = new NotificationRepository();

// Create the services and give each one what it needs (dependency injection)
const authService = new AuthService(userRepo);
const opportunityService = new OpportunityService(opportunityRepo);
const bookmarkService = new BookmarkService(bookmarkRepo, opportunityRepo);
const applicationService = new ApplicationService(applicationRepo, opportunityRepo, userRepo, noteRepo, cvRepo);
const adminService = new AdminService(opportunityRepo, decisionRepo, reportRepo, userRepo);
const cvService = new CvService(cvRepo);
const reportService = new ReportService(reportRepo, opportunityRepo);
const notificationService = new NotificationService(notificationRepo);

// Observer pattern: subscribe the same two observers to both subjects
const inApp = new InAppNotifier(notificationRepo);
const email = new EmailNotifier();
for (const subject of [applicationService, adminService]) {
  subject.attach(inApp);                           // observer 1: in-app notification
  subject.attach(email);                           // observer 2: email (simulated)
}

setAccountChecker((userId) => authService.isActive(userId)); // a blocked user is refused on the next request

const app = express();
app.use(express.json({ limit: '5mb' }));          // reads JSON bodies (5 MB allows a 2 MB PDF sent as base64)

// REST API: every route starts with /api
app.use('/api', require('./controllers/authController')(authService));
app.use('/api', require('./controllers/opportunityController')(opportunityService, applicationService, reportService));
app.use('/api', require('./controllers/applicationController')(applicationService));
app.use('/api', require('./controllers/bookmarkController')(bookmarkService));
app.use('/api', require('./controllers/cvController')(cvService));
app.use('/api', require('./controllers/adminController')(adminService));
app.use('/api', require('./controllers/notificationController')(notificationService));
app.use('/api', (req, res) => res.status(404).json({ error: 'Unknown API route' })); // any other /api address

// Frontend: the HTML, CSS and JS files of the "frontend" folder
app.use(express.static(path.join(__dirname, '..', 'frontend')));

// Error handler: Express calls it when a route throws an error
app.use((err, req, res, next) => {
  if (err.status) return res.status(err.status).json({ error: err.message }); // our AppError
  if (err.type === 'entity.too.large') return res.status(400).json({ error: 'The file is too big' });
  if (err.code === 'ECONNREFUSED') {
    return res.status(500).json({ error: 'Cannot reach MySQL. Start MySQL in the XAMPP Control Panel.' });
  }
  console.error(err);                              // unexpected error: print it to debug
  res.status(500).json({ error: 'Something went wrong on the server' });
});

app.listen(config.port, () => {
  console.log(`OpportuNest is running: open http://localhost:${config.port} in your browser`);
});
