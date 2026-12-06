const express = require('express');
const handle = require('./handle');
const { requireAuth, requireRole } = require('../middleware/auth');

module.exports = (opportunityService) => {
  const router = express.Router();
  const canPublish = requireRole('CLUB_MEMBER', 'ADMIN');

  // Search with filters: ?type=&field=&location=&deadline=&q=
  router.get('/opportunities', requireAuth, handle(async (req, res) => {
    const { type, field, location, deadline, q } = req.query;
    res.json(await opportunityService.search({ type, field, location, deadline, q }));
  }));

  // Listings created by the logged-in club member / admin
  router.get('/opportunities/mine', requireAuth, canPublish, handle(async (req, res) => {
    res.json(await opportunityService.listMine(req.user));
  }));

  // Admin: listings waiting for validation
  router.get('/opportunities/pending', requireAuth, requireRole('ADMIN'), handle(async (req, res) => {
    res.json(await opportunityService.listPending());
  }));

  router.get('/opportunities/:id', requireAuth, handle(async (req, res) => {
    res.json(await opportunityService.getById(Number(req.params.id)));
  }));

  router.post('/opportunities', requireAuth, canPublish, handle(async (req, res) => {
    const { type, ...data } = req.body;
    res.status(201).json(await opportunityService.create(type, data, req.user));
  }));

  router.put('/opportunities/:id', requireAuth, canPublish, handle(async (req, res) => {
    const { type, ...data } = req.body;
    res.json(await opportunityService.update(Number(req.params.id), type, data, req.user));
  }));

  router.delete('/opportunities/:id', requireAuth, canPublish, handle(async (req, res) => {
    await opportunityService.delete(Number(req.params.id), req.user);
    res.status(204).end();
  }));

  // Admin: validate or reject a listing
  router.patch('/opportunities/:id/status', requireAuth, requireRole('ADMIN'), handle(async (req, res) => {
    res.json(await opportunityService.setStatus(Number(req.params.id), req.body.status));
  }));

  return router;
};
