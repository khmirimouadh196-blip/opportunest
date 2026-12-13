// AuthService.js – business layer: Register, Request club account, Log in, Manage profile.

const AppError = require('../utils/AppError');                       // errors with an HTTP status
const { hashPassword, checkPassword } = require('../utils/password'); // password hashing functions
const jwt = require('../utils/jwt');                                 // login token functions
const { parseInterests, isProfileComplete } = require('../models/User'); // rules of the User classes

class AuthService {
  constructor(userRepository, cvRepository) {      // receives the repositories (dependency injection)
    this.users = userRepository;                   // to read/write users
    this.cvs = cvRepository;                       // to show the student's CV in the profile
  }

  // Register (Student) and Request club account (ClubMember). Nobody can register as ADMIN:
  // admin accounts are created by the setup script.
  async register(data) {
    const fullName = (data.fullName || '').trim();              // name without extra spaces
    const email = (data.email || '').trim().toLowerCase();      // email in lowercase, so "A@b.tn" = "a@b.tn"
    const password = data.password || '';                       // the typed password
    const isClub = data.role === 'CLUB_MEMBER';                 // anything else becomes STUDENT

    if (!fullName || !email || !password) throw new AppError(400, 'Name, email and password are required'); // mandatory fields
    if (!/^\S+@\S+\.\S+$/.test(email)) throw new AppError(400, 'Email is not valid');        // simple email format check
    if (password.length < 6) throw new AppError(400, 'Password must have at least 6 characters'); // minimum password length
    if (await this.users.findByEmail(email)) throw new AppError(400, 'This email is already used'); // email must be unique

    const clubName = (data.clubName || '').trim();
    if (isClub && !clubName) throw new AppError(400, 'The club name is required to request a club account');

    const id = await this.users.create({           // saves the user...
      fullName, email,
      passwordHash: hashPassword(password),        // ...with the HASH, never the password itself
      role: isClub ? 'CLUB_MEMBER' : 'STUDENT',
      accountStatus: isClub ? 'PENDING_VERIFICATION' : 'ACTIVE', // a club account waits for "Verify club account"
      field: isClub ? null : (data.field || '').trim() || null,
      level: isClub ? null : (data.level || '').trim() || null,
      interests: isClub ? null : parseInterests(data.interests), // at most 5 interests
      clubName: isClub ? clubName : null,
      proofDocument: isClub ? (data.proofDocument || '').trim() || null : null,
    });

    if (isClub) {                                  // no session yet: the admin must verify the club first
      return { pending: true, message: 'Your club account request was sent. You can log in after an admin verifies it.' };
    }
    return this.#session({ id, full_name: fullName, email, role: 'STUDENT' }); // a student is logged in directly
  }

  async login(email, password) {                   // checks email + password + account status
    const user = await this.users.findByEmail(String(email || '').trim().toLowerCase()); // finds the user by email
    if (!user || !checkPassword(password || '', user.password_hash)) { // unknown email OR wrong password...
      throw new AppError(401, 'Invalid email or password');          // ...same message, so attackers cannot guess which one was wrong
    }
    if (user.account_status === 'PENDING_VERIFICATION') {            // club account not verified yet
      throw new AppError(403, 'Your club account is waiting for verification by an admin');
    }
    if (user.account_status === 'BLOCKED') throw new AppError(403, 'Your account is blocked. Contact the administration.');
    return this.#session(user);                    // correct and active: give a token
  }

  async getProfile(userId) {                       // reads the profile of the logged-in user
    const user = await this.users.findById(userId);
    if (!user) throw new AppError(404, 'User not found'); // the account was deleted
    if (user.role === 'STUDENT') {                 // Student: completeness + CV
      user.is_profile_complete = isProfileComplete(user);
      const cv = await this.cvs.findByStudent(userId);
      user.cv = cv ? { fileName: cv.file_name, uploadedAt: cv.uploaded_at } : null;
    }
    return user;
  }

  async updateProfile(userId, data) {              // Manage profile
    const user = await this.getProfile(userId);
    const fullName = (data.fullName || '').trim();
    if (!fullName) throw new AppError(400, 'Name is required'); // the name cannot be empty
    const isStudent = user.role === 'STUDENT';
    await this.users.updateProfile(userId, {
      fullName,
      field: isStudent ? (data.field || '').trim() || null : null,
      level: isStudent ? (data.level || '').trim() || null : null,
      interests: isStudent ? parseInterests(data.interests) : null,
      clubName: isStudent ? null : (data.clubName || '').trim() || user.club_name, // club members can rename their club
    });
    return this.getProfile(userId);                // returns the updated profile
  }

  #session(user) {                                 // private method ("#"): builds the answer sent after login/register
    const token = jwt.sign({ id: user.id, role: user.role, name: user.full_name }); // the signed token
    return { token, user: { id: user.id, fullName: user.full_name, email: user.email, role: user.role } }; // token + public user data
  }
}

module.exports = AuthService;                      // exports the class
