// User.js – business rules of the User class hierarchy (Student, ClubMember, Admin) from the class diagram.

const AppError = require('../utils/AppError');     // to send clear errors

const MAX_INTERESTS = 5;                           // interests : String [0..5]

function parseInterests(text) {                    // "web, AI , robotics" → "web, AI, robotics" (checked)
  const list = String(text || '').split(',').map((s) => s.trim()).filter(Boolean); // cut at commas, remove spaces and empty parts
  if (list.length > MAX_INTERESTS) throw new AppError(400, `You can give at most ${MAX_INTERESTS} interests`);
  return list.length ? list.join(', ') : null;     // saved as one text, or NULL when empty
}

function isProfileComplete(user) {                 // derived attribute /isProfileComplete of Student
  return Boolean(user.full_name && user.field && user.level); // name, field and level are needed to apply
}

function isActive(user) {                          // derived attribute /isActive of User
  return user.account_status === 'ACTIVE';
}

module.exports = { MAX_INTERESTS, parseInterests, isProfileComplete, isActive };
