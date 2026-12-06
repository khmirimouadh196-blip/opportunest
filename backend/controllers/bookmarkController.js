const express = require('express');
const handle = require('./handle');
const { requireAuth, requireRole } = require('../middleware/auth');

module.exports = (bookmarkService) => {
  const router = express.Router();
  router.use('/bookmarks', requireAuth, requireRole('STUDENT'));

  router.get('/bookmarks', handle(async (req, res) => {
    res.json(await bookmarkService.list(req.user.id));
  }));

  router.post('/bookmarks', handle(async (req, res) => {
    res.status(201).json(await bookmarkService.add(req.user.id, Number(req.body.opportunityId)));
  }));

  router.delete('/bookmarks/:opportunityId', handle(async (req, res) => {
    await bookmarkService.remove(req.user.id, Number(req.params.opportunityId));
    res.status(204).end();
  }));

  return router;
};
