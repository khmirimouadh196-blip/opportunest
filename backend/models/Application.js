// Application.js – business rules of the association class Application (Student applies to Opportunity).

const STATUSES = ['APPLIED', 'INTERVIEW', 'ACCEPTED', 'REJECTED', 'WITHDRAWN']; // enumeration ApplicationStatus
const CLUB_STATUSES = ['APPLIED', 'INTERVIEW', 'ACCEPTED', 'REJECTED'];         // what the listing owner can set (WITHDRAWN is the student's choice)

function canChangeStatus(from, to) {               // changeStatus(): a withdrawn application cannot change any more
  return from !== 'WITHDRAWN' && CLUB_STATUSES.includes(to) && from !== to;
}

module.exports = { STATUSES, CLUB_STATUSES, canChangeStatus };
