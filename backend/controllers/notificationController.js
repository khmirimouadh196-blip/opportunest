// notificationController.js – presentation layer of the API for notifications.

const express = require('express');                // to create a Router
const handle = require('./handle');                // sends async errors to the error handler
const { requireAuth } = require('../middleware/auth'); // login check

module.exports = (notificationService) => {        // server.js gives the service
  const router = express.Router();                 // a group of routes

  router.get('/notifications', requireAuth, handle(async (req, res) => {      // GET /api/notifications
    res.json(await notificationService.list(req.user.id));                    // the caller's notifications
  }));

  router.post('/notifications/read', requireAuth, handle(async (req, res) => { // POST /api/notifications/read
    await notificationService.markAllRead(req.user.id);                       // marks them all as read
    res.status(204).end();                         // 204 = done, nothing to send back
  }));

  return router;                                   // gives the routes back to server.js
};
