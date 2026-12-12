// opportunityController.js – presentation layer of the API: browsing and the club member's listings.

const express = require('express');
const handle = require('./handle');
const { requireAuth, requireRole } = require('../middleware/auth');

module.exports = (opportunityService, applicationService, reportService) => {
  const router = express.Router();
  const club = requireRole('CLUB_MEMBER');         // only club members publish listings

  router.get('/opportunities', requireAuth, handle(async (req, res) => { // "Browse / Filter opportunities"
    const { type, field, location, deadline, q } = req.query;
    res.json(await opportunityService.search({ type, field, location, deadline, q }));
  }));

  router.get('/opportunities/mine', requireAuth, club, handle(async (req, res) => { // "View my listings"
    res.json(await opportunityService.listMine(req.user));
  }));

  router.get('/opportunities/:id', requireAuth, handle(async (req, res) => { // "View opportunity details"
    res.json(await opportunityService.getForViewer(Number(req.params.id), req.user));
  }));

  router.post('/opportunities', requireAuth, club, handle(async (req, res) => { // "Add listing" (Factory Method)
    const { type, ...data } = req.body;
    res.status(201).json(await opportunityService.create(type, data, req.user));
  }));

  router.put('/opportunities/:id', requireAuth, club, handle(async (req, res) => { // "Edit listing" / "Resubmit rejected listing"
    const { type, ...data } = req.body;
    res.json(await opportunityService.update(Number(req.params.id), type, data, req.user));
  }));

  router.patch('/opportunities/:id/close', requireAuth, club, handle(async (req, res) => { // "Close listing"
    res.json(await opportunityService.close(Number(req.params.id), req.user));
  }));

  router.delete('/opportunities/:id', requireAuth, club, handle(async (req, res) => { // "Delete listing"
    await opportunityService.delete(Number(req.params.id), req.user);
    res.status(204).end();
  }));

  router.get('/opportunities/:id/applicants', requireAuth, club, handle(async (req, res) => { // "View applicants"
    res.json(await applicationService.listApplicants(Number(req.params.id), req.user));
  }));

  router.post('/opportunities/:id/reports', requireAuth, requireRole('STUDENT'), handle(async (req, res) => { // "Report listing"
    res.status(201).json(await reportService.report(req.user.id, Number(req.params.id), req.body.reason));
  }));

  return router;
};
