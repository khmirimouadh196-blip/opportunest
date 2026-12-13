// bookmarkController.js – presentation layer of the API for bookmarks (students only).

const express = require('express');                // to create a Router
const handle = require('./handle');                // sends async errors to the error handler
const { requireAuth, requireRole } = require('../middleware/auth'); // login and role checks

module.exports = (bookmarkService) => {            // server.js gives the service
  const router = express.Router();                 // a group of routes
  router.use('/bookmarks', requireAuth, requireRole('STUDENT')); // every /bookmarks route: logged in AND student

  router.get('/bookmarks', handle(async (req, res) => {             // GET /api/bookmarks
    res.json(await bookmarkService.list(req.user.id));              // the student's bookmarks
  }));

  router.post('/bookmarks', handle(async (req, res) => {            // POST /api/bookmarks {opportunityId}
    res.status(201).json(await bookmarkService.add(req.user.id, Number(req.body.opportunityId))); // saves it
  }));

  router.delete('/bookmarks/:opportunityId', handle(async (req, res) => { // DELETE /api/bookmarks/5
    await bookmarkService.remove(req.user.id, Number(req.params.opportunityId)); // removes it
    res.status(204).end();                         // 204 = done, nothing to send back
  }));

  return router;                                   // gives the routes back to server.js
};
