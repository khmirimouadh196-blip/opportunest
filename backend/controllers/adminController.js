// adminController.js – presentation layer of the API: Verify club account, Handle reported listings (Admin only).

const express = require('express');
const handle = require('./handle');
const { requireAuth, requireRole } = require('../middleware/auth');

module.exports = (adminService) => {
  const router = express.Router();
  router.use('/admin', requireAuth, requireRole('ADMIN')); // every /admin route: logged in AND admin

  router.get('/admin/club-requests', handle(async (req, res) => {               // club accounts to verify
    res.json(await adminService.listClubRequests());
  }));

  router.post('/admin/club-requests/:id/verify', handle(async (req, res) => {   // Verify club account
    res.json(await adminService.verifyClubAccount(Number(req.params.id), req.user));
  }));

  router.get('/admin/reports', handle(async (req, res) => {                     // open reports
    res.json(await adminService.listReports());
  }));

  router.post('/admin/reports/:id/handle', handle(async (req, res) => {         // {action: DISMISS | REJECT_LISTING, comment}
    res.json(await adminService.handleReport(Number(req.params.id), req.user, req.body.action, req.body.comment));
  }));

  return router;
};
