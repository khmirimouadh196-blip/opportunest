// applicationController.js – presentation layer of the API for applications.

const express = require('express');                // to create a Router
const handle = require('./handle');                // sends async errors to the error handler
const { requireAuth, requireRole } = require('../middleware/auth'); // login and role checks

module.exports = (applicationService) => {         // server.js gives the service
  const router = express.Router();                 // a group of routes
  const student = [requireAuth, requireRole('STUDENT')];             // Student only
  const owner = [requireAuth, requireRole('CLUB_MEMBER', 'ADMIN')];  // owner of a listing (Admin inherits Club Member)

  router.get('/applications', ...student, handle(async (req, res) => {          // GET /api/applications (Track applications)
    res.json(await applicationService.list(req.user.id));
  }));

  router.post('/applications', ...student, handle(async (req, res) => {         // POST {opportunityId, message} (Apply to opportunity)
    res.status(201).json(await applicationService.apply(req.user.id, Number(req.body.opportunityId), req.body.message));
  }));

  router.post('/applications/:id/notes', ...student, handle(async (req, res) => { // POST {text} (Add notes to an application)
    res.status(201).json(await applicationService.addNote(Number(req.params.id), req.user.id, req.body.text));
  }));

  router.patch('/applications/:id/status', ...owner, handle(async (req, res) => { // PATCH {status} (Update application status)
    res.json(await applicationService.updateStatus(Number(req.params.id), req.user, req.body.status)); // triggers the Observer
  }));

  return router;                                   // gives the routes back to server.js
};
