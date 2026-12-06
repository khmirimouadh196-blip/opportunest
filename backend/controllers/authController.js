// Presentation layer of the API: receives HTTP requests and calls AuthService.
const express = require('express');
const handle = require('./handle');
const { requireAuth } = require('../middleware/auth');

module.exports = (authService) => {
  const router = express.Router();

  router.post('/auth/register', handle(async (req, res) => {
    res.status(201).json(await authService.register(req.body));
  }));

  router.post('/auth/login', handle(async (req, res) => {
    res.json(await authService.login(req.body.email, req.body.password));
  }));

  router.get('/users/me', requireAuth, handle(async (req, res) => {
    res.json(await authService.getProfile(req.user.id));
  }));

  router.put('/users/me', requireAuth, handle(async (req, res) => {
    res.json(await authService.updateProfile(req.user.id, req.body));
  }));

  return router;
};
