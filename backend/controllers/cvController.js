// cvController.js – presentation layer of the API: Upload CV (student) and View applicant CV (club member).

const express = require('express');
const handle = require('./handle');
const { requireAuth, requireRole } = require('../middleware/auth');

module.exports = (cvService) => {
  const router = express.Router();

  router.post('/users/me/cv', requireAuth, requireRole('STUDENT'), handle(async (req, res) => { // POST {fileName, content (base64)}
    res.status(201).json(await cvService.upload(req.user.id, req.body.fileName, req.body.content));
  }));

  router.get('/users/me/cv', requireAuth, requireRole('STUDENT'), handle(async (req, res) => { // download my CV
    const file = await cvService.getOwn(req.user.id);
    res.download(file.fullPath, file.fileName);    // sends the file with its original name
  }));

  router.get('/applications/:id/cv', requireAuth, requireRole('CLUB_MEMBER', 'ADMIN'), handle(async (req, res) => { // CV of an applicant
    const file = await cvService.getForApplication(Number(req.params.id), req.user);
    res.download(file.fullPath, file.fileName);
  }));

  return router;
};
