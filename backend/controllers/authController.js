// authController.js – presentation layer of the API: accounts and profile.

const express = require('express');                // to create a Router
const handle = require('./handle');                // sends async errors to the error handler
const { requireAuth } = require('../middleware/auth'); // checks the login token

module.exports = (authService) => {
  const router = express.Router();

  router.post('/auth/register', handle(async (req, res) => {        // "Register" (students)
    res.status(201).json(await authService.register(req.body));
  }));

  router.post('/auth/request-club', handle(async (req, res) => {    // "Request club account"
    res.status(201).json(await authService.requestClubAccount(req.body));
  }));

  router.post('/auth/login', handle(async (req, res) => {           // "Log in"
    res.json(await authService.login(req.body.email, req.body.password));
  }));

  router.get('/users/me', requireAuth, handle(async (req, res) => { // "Manage profile" (read)
    res.json(await authService.getProfile(req.user.id));
  }));

  router.put('/users/me', requireAuth, handle(async (req, res) => { // "Manage profile" (save)
    res.json(await authService.updateProfile(req.user.id, req.body));
  }));

  return router;
};
