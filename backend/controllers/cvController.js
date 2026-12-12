// cvController.js – presentation layer of the API: "Upload CV" (students only).

const express = require('express');
const CvService = require('../services/CvService'); // to find the CV file on disk
const handle = require('./handle');
const { requireAuth, requireRole } = require('../middleware/auth');

module.exports = (cvService) => {
  const router = express.Router();
  router.use('/cv', requireAuth, requireRole('STUDENT'));

  router.get('/cv', handle(async (req, res) => {   // info about my CV (null if none)
    res.json(await cvService.getMine(req.user.id));
  }));

  router.put('/cv', handle(async (req, res) => {   // upload or replace my CV: { fileName, data (base64) }
    res.json(await cvService.upload(req.user.id, req.body.fileName, req.body.data));
  }));

  router.get('/cv/file', handle(async (req, res) => { // download my CV
    const cv = await cvService.getMineFile(req.user.id);
    res.download(CvService.absolutePath(cv), cv.file_name);
  }));

  return router;
};
