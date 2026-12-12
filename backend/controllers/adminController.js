// adminController.js – presentation layer of the API: everything only the admin can do.

const express = require('express');
const handle = require('./handle');
const { requireAuth, requireRole } = require('../middleware/auth');

module.exports = (adminService) => {
  const router = express.Router();
  router.use('/admin', requireAuth, requireRole('ADMIN')); // every /api/admin route: logged in AND admin

  router.get('/admin/listings/pending', handle(async (req, res) => {          // listings waiting for review
    res.json(await adminService.listPendingListings());
  }));

  router.patch('/admin/listings/:id/review', handle(async (req, res) => {     // "Validate listing" / "Reject listing"
    res.json(await adminService.reviewListing(Number(req.params.id), req.user, req.body.decision, req.body.comment));
  }));

  router.get('/admin/reports', handle(async (req, res) => {                   // open reports
    res.json(await adminService.listOpenReports());
  }));

  router.patch('/admin/reports/:id', handle(async (req, res) => {             // "Handle reported listings"
    res.json(await adminService.handleReport(Number(req.params.id), Boolean(req.body.closeListing)));
  }));

  router.get('/admin/clubs/pending', handle(async (req, res) => {             // club accounts waiting for verification
    res.json(await adminService.listPendingClubs());
  }));

  router.patch('/admin/clubs/:id/verify', handle(async (req, res) => {        // "Verify club account"
    res.json(await adminService.verifyClub(Number(req.params.id), req.user));
  }));

  router.get('/admin/users', handle(async (req, res) => {                     // "Manage users" (list)
    res.json(await adminService.listUsers());
  }));

  router.patch('/admin/users/:id/block', handle(async (req, res) => {         // "Manage users" (block / unblock)
    res.json(await adminService.setBlocked(Number(req.params.id), req.user, Boolean(req.body.blocked)));
  }));

  return router;
};
