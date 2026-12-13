// opportunityController.js – presentation layer of the API for opportunities (listings).

const express = require('express');                // to create a Router
const handle = require('./handle');                // sends async errors to the error handler
const { requireAuth, requireRole } = require('../middleware/auth'); // login and role checks

module.exports = (opportunityService, applicationService) => { // server.js gives the services
  const router = express.Router();                 // a group of routes
  const canPublish = requireRole('CLUB_MEMBER', 'ADMIN'); // Admin inherits Club Member
  const adminOnly = requireRole('ADMIN');

  router.get('/opportunities', requireAuth, handle(async (req, res) => { // GET /api/opportunities?type=&field=... (Browse, Filter)
    const { type, field, location, deadline, q } = req.query;          // reads the filters from the address
    res.json(await opportunityService.search({ type, field, location, deadline, q }));
  }));

  router.get('/opportunities/mine', requireAuth, canPublish, handle(async (req, res) => { // View my listings
    res.json(await opportunityService.listMine(req.user));
  }));

  router.get('/opportunities/pending', requireAuth, adminOnly, handle(async (req, res) => { // admin: listings to review
    res.json(await opportunityService.listPending());
  }));

  router.get('/opportunities/:id', requireAuth, handle(async (req, res) => { // View opportunity details
    res.json(await opportunityService.getById(Number(req.params.id)));
  }));

  router.post('/opportunities', requireAuth, canPublish, handle(async (req, res) => { // Add listing
    const { type, ...data } = req.body;            // separates the type from the other fields
    res.status(201).json(await opportunityService.create(type, data, req.user)); // 201 = created
  }));

  router.put('/opportunities/:id', requireAuth, canPublish, handle(async (req, res) => { // Edit listing / Resubmit rejected listing
    const { type, ...data } = req.body;
    res.json(await opportunityService.update(Number(req.params.id), type, data, req.user));
  }));

  router.post('/opportunities/:id/close', requireAuth, canPublish, handle(async (req, res) => { // Close listing
    res.json(await opportunityService.close(Number(req.params.id), req.user));
  }));

  router.delete('/opportunities/:id', requireAuth, canPublish, handle(async (req, res) => { // Delete listing
    await opportunityService.delete(Number(req.params.id), req.user);
    res.status(204).end();                         // 204 = done, nothing to send back
  }));

  router.get('/opportunities/:id/applicants', requireAuth, canPublish, handle(async (req, res) => { // View applicants
    res.json(await applicationService.listApplicants(Number(req.params.id), req.user));
  }));

  router.post('/opportunities/:id/validate', requireAuth, adminOnly, handle(async (req, res) => { // Validate listing
    res.json(await opportunityService.validate(Number(req.params.id), req.user, req.body.comment));
  }));

  router.post('/opportunities/:id/reject', requireAuth, adminOnly, handle(async (req, res) => { // Reject listing (comment required)
    res.json(await opportunityService.reject(Number(req.params.id), req.user, req.body.comment));
  }));

  return router;                                   // gives the routes back to server.js
};
