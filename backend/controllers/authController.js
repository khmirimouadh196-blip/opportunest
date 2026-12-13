// authController.js – presentation layer of the API: Register, Request club account, Log in, Manage profile.

const express = require('express');                // to create a Router
const handle = require('./handle');                // sends async errors to the error handler
const { requireAuth } = require('../middleware/auth'); // checks the login token

module.exports = (authService) => {                // server.js calls this function and gives the service
  const router = express.Router();                 // a group of routes

  router.post('/auth/register', handle(async (req, res) => {       // POST /api/auth/register (role STUDENT or CLUB_MEMBER)
    res.status(201).json(await authService.register(req.body));    // 201 = created; {token, user} or {pending, message}
  }));

  router.post('/auth/login', handle(async (req, res) => {          // POST /api/auth/login
    res.json(await authService.login(req.body.email, req.body.password)); // sends {token, user}
  }));

  router.get('/users/me', requireAuth, handle(async (req, res) => { // GET /api/users/me (logged in only)
    res.json(await authService.getProfile(req.user.id));            // sends the profile of the caller
  }));

  router.put('/users/me', requireAuth, handle(async (req, res) => { // PUT /api/users/me (logged in only)
    res.json(await authService.updateProfile(req.user.id, req.body)); // saves and sends the new profile
  }));

  return router;                                   // gives the routes back to server.js
};
