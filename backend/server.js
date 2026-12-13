// server.js – the entry point of the backend (started by "npm start").
// It builds the layers (repositories → services → controllers), connects the observers,
// serves the frontend pages and starts the web server.

const path = require('path');                      // built-in module to build file paths
const express = require('express');                // the Express library: creates the web server and the REST API
const config = require('./config');               // our settings (port, database, ...)

// ---------- Persistence layer: classes that run SQL ----------
const UserRepository = require('./repositories/UserRepository');                     // users (Student, ClubMember, Admin)
const CvRepository = require('./repositories/CvRepository');                         // CVs of students
const OpportunityRepository = require('./repositories/OpportunityRepository');       // opportunities (listings)
const ReviewDecisionRepository = require('./repositories/ReviewDecisionRepository'); // admin decisions on listings
const ListingReportRepository = require('./repositories/ListingReportRepository');   // reported listings
const BookmarkRepository = require('./repositories/BookmarkRepository');             // saved opportunities
const ApplicationRepository = require('./repositories/ApplicationRepository');       // applications and their notes
const NotificationRepository = require('./repositories/NotificationRepository');     // notifications of the bell

// ---------- Business layer: classes with the rules of the app ----------
const AuthService = require('./services/AuthService');                 // register, request club account, login, profile
const CvService = require('./services/CvService');                     // upload CV, view applicant CV
const OpportunityService = require('./services/OpportunityService');   // listings + review (Factory Method; Subject of the Observer)
const BookmarkService = require('./services/BookmarkService');         // bookmarks
const ApplicationService = require('./services/ApplicationService');   // applications (Subject of the Observer)
const AdminService = require('./services/AdminService');               // verify club accounts, handle reports
const NotificationService = require('./services/NotificationService'); // notifications of the bell

// ---------- Observers (Observer pattern) ----------
const InAppNotifier = require('./observers/InAppNotifier');  // observer that saves a notification in the database
const EmailNotifier = require('./observers/EmailNotifier');  // observer that sends the email through the Email Service (simulated)

// Create one object of each repository (they all share the Database Singleton)
const userRepo = new UserRepository();
const cvRepo = new CvRepository();
const opportunityRepo = new OpportunityRepository();
const reviewRepo = new ReviewDecisionRepository();
const reportRepo = new ListingReportRepository();
const bookmarkRepo = new BookmarkRepository();
const applicationRepo = new ApplicationRepository();
const notificationRepo = new NotificationRepository();

// Create the services and give each one the repositories it needs (dependency injection)
const authService = new AuthService(userRepo, cvRepo);
const cvService = new CvService(cvRepo, applicationRepo, path.join(__dirname, 'uploads', 'cvs'));
const opportunityService = new OpportunityService(opportunityRepo, reviewRepo);
const bookmarkService = new BookmarkService(bookmarkRepo, opportunityRepo);
const applicationService = new ApplicationService(applicationRepo, opportunityRepo, userRepo);
const adminService = new AdminService(userRepo, reportRepo, opportunityService);
const notificationService = new NotificationService(notificationRepo);

// Observer pattern: subscribe (attach) the same two observers to both subjects
const inApp = new InAppNotifier(notificationRepo); // observer 1: in-app notification (bell)
const email = new EmailNotifier();                 // observer 2: email (Email Service, simulated)
for (const subject of [applicationService, opportunityService]) {
  subject.attach(inApp);
  subject.attach(email);
}

const app = express();                             // creates the Express web application
app.use(express.json({ limit: '4mb' }));           // reads JSON sent by the browser (req.body); 4 MB so a 2 MB CV fits (base64)

// REST API: every route of each controller starts with /api
app.use('/api', require('./controllers/authController')(authService));                       // /api/auth/... and /api/users/me
app.use('/api', require('./controllers/cvController')(cvService));                           // /api/users/me/cv, /api/applications/:id/cv
app.use('/api', require('./controllers/opportunityController')(opportunityService, applicationService)); // /api/opportunities...
app.use('/api', require('./controllers/bookmarkController')(bookmarkService));               // /api/bookmarks...
app.use('/api', require('./controllers/applicationController')(applicationService));         // /api/applications...
app.use('/api', require('./controllers/adminController')(adminService));                     // /api/admin/...
app.use('/api', require('./controllers/notificationController')(notificationService));       // /api/notifications...
app.use('/api', (req, res) => res.status(404).json({ error: 'Unknown API route' }));         // any other /api address → 404 error

// Frontend: send the HTML, CSS and JS files of the "frontend" folder to the browser
app.use(express.static(path.join(__dirname, '..', 'frontend'))); // http://localhost:3000/ → frontend/index.html

// Error handler: Express calls it when a route throws an error (it has 4 parameters)
app.use((err, req, res, next) => {
  if (err.status && err.status < 500) return res.status(err.status).json({ error: err.message }); // our AppError (or "body too large"): keep its status and message
  if (err.code === 'ECONNREFUSED') {               // MySQL refused the connection = MySQL is not started
    return res.status(500).json({ error: 'Cannot reach MySQL. Start MySQL in the XAMPP Control Panel.' }); // clear message
  }
  console.error(err);                              // unexpected error: print it in the terminal to debug
  res.status(500).json({ error: 'Something went wrong on the server' }); // generic message for the user
});

app.listen(config.port, () => {                    // starts the server on port 3000
  console.log(`OpportuNest is running: open http://localhost:${config.port} in your browser`); // printed once it is ready
});
