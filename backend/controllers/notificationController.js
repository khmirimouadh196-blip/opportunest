const express = require('express');
const handle = require('./handle');
const { requireAuth } = require('../middleware/auth');

module.exports = (notificationService) => {
  const router = express.Router();

  router.get('/notifications', requireAuth, handle(async (req, res) => {
    res.json(await notificationService.list(req.user.id));
  }));

  router.post('/notifications/read', requireAuth, handle(async (req, res) => {
    await notificationService.markAllRead(req.user.id);
    res.status(204).end();
  }));

  return router;
};
