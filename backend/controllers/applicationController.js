const express = require('express');
const handle = require('./handle');
const { requireAuth, requireRole } = require('../middleware/auth');

module.exports = (applicationService) => {
  const router = express.Router();
  router.use('/applications', requireAuth, requireRole('STUDENT'));

  router.get('/applications', handle(async (req, res) => {
    res.json(await applicationService.list(req.user.id));
  }));

  router.post('/applications', handle(async (req, res) => {
    res.status(201).json(await applicationService.track(req.user.id, Number(req.body.opportunityId)));
  }));

  router.patch('/applications/:id', handle(async (req, res) => {
    const { status, notes } = req.body;
    res.json(await applicationService.updateStatus(Number(req.params.id), req.user.id, status, notes));
  }));

  router.delete('/applications/:id', handle(async (req, res) => {
    await applicationService.remove(Number(req.params.id), req.user.id);
    res.status(204).end();
  }));

  return router;
};
