// applicationController.js – presentation layer of the API: applications (student side and club member side).

const express = require('express');
const CvService = require('../services/CvService'); // to find the CV file on disk
const handle = require('./handle');
const { requireAuth, requireRole } = require('../middleware/auth');

module.exports = (applicationService) => {
  const router = express.Router();
  const student = [requireAuth, requireRole('STUDENT')];
  const club = [requireAuth, requireRole('CLUB_MEMBER')];

  router.get('/applications', ...student, handle(async (req, res) => {           // "Track applications"
    res.json(await applicationService.list(req.user.id));
  }));

  router.post('/applications', ...student, handle(async (req, res) => {          // "Apply to opportunity"
    res.status(201).json(await applicationService.apply(req.user.id, Number(req.body.opportunityId), req.body.message));
  }));

  router.patch('/applications/:id/withdraw', ...student, handle(async (req, res) => { // "Withdraw application"
    res.json(await applicationService.withdraw(Number(req.params.id), req.user.id));
  }));

  router.get('/applications/:id/notes', ...student, handle(async (req, res) => {  // read the notes
    res.json(await applicationService.listNotes(Number(req.params.id), req.user.id));
  }));

  router.post('/applications/:id/notes', ...student, handle(async (req, res) => { // "Add notes to an application"
    res.status(201).json(await applicationService.addNote(Number(req.params.id), req.user.id, req.body.text));
  }));

  router.patch('/applications/:id/status', ...club, handle(async (req, res) => {  // "Update application status" (Observer)
    res.json(await applicationService.updateStatus(Number(req.params.id), req.user, req.body.status));
  }));

  router.get('/applications/:id/cv', ...club, handle(async (req, res) => {        // the club member opens the applicant's CV
    const cv = await applicationService.getApplicantCv(Number(req.params.id), req.user);
    res.download(CvService.absolutePath(cv), cv.file_name);           // sends the PDF file
  }));

  return router;
};
