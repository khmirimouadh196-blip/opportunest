// AuthService.js – business layer: register (students), request club account, login, profile.

const AppError = require('../utils/AppError');                       // errors with an HTTP status
const { hashPassword, checkPassword } = require('../utils/password'); // password hashing functions
const jwt = require('../utils/jwt');                                 // login token functions

class AuthService {
  constructor(userRepository) {                    // receives the repository (dependency injection)
    this.users = userRepository;
  }

  // Checks shared by "Register" and "Request club account"; returns the cleaned values.
  async #checkNewAccount(data) {
    const fullName = (data.fullName || '').trim();              // name without extra spaces
    const email = (data.email || '').trim().toLowerCase();      // email in lowercase, so "A@b.tn" = "a@b.tn"
    const password = data.password || '';
    if (!fullName || !email || !password) throw new AppError(400, 'Name, email and password are required');
    if (!/^\S+@\S+\.\S+$/.test(email)) throw new AppError(400, 'Email is not valid');         // simple format check
    if (password.length < 6) throw new AppError(400, 'Password must have at least 6 characters');
    if (await this.users.findByEmail(email)) throw new AppError(400, 'This email is already used'); // email must be unique
    return { fullName, email, passwordHash: hashPassword(password) }; // the HASH, never the password itself
  }

  async register(data) {                           // use case "Register": STUDENTS only, active at once
    const base = await this.#checkNewAccount(data);
    const interests = this.#cleanInterests(data.interests);
    const id = await this.users.create({ ...base, role: 'STUDENT', accountStatus: 'ACTIVE',
      field: data.field || null, level: data.level || null, interests });
    return this.#session(await this.users.findById(id)); // logs the new student in directly
  }

  async requestClubAccount(data) {                 // use case "Request club account": waits for an admin
    const base = await this.#checkNewAccount(data);
    const clubName = (data.clubName || '').trim();
    if (!clubName) throw new AppError(400, 'Club name is required');
    await this.users.create({ ...base, role: 'CLUB_MEMBER', accountStatus: 'PENDING_VERIFICATION',
      clubName, proofDocument: (data.proofDocument || '').trim() || null });
    return { message: 'Request sent. You can log in once an admin verifies your club account.' }; // no token yet
  }

  async login(email, password) {                   // use case "Log in"
    const user = await this.users.findByEmail(String(email || '').trim().toLowerCase());
    if (!user || !checkPassword(password || '', user.password_hash)) {
      throw new AppError(401, 'Invalid email or password'); // same message for both cases, so attackers cannot guess which was wrong
    }
    if (user.account_status === 'PENDING_VERIFICATION') throw new AppError(403, 'Your club account is waiting for verification by an admin');
    if (user.account_status === 'BLOCKED') throw new AppError(403, 'Your account has been blocked by an admin');
    return this.#session(user);
  }

  async isActive(userId) {                         // used by the auth middleware on every request (a blocked user is stopped at once)
    const user = await this.users.findById(userId);
    return Boolean(user && user.account_status === 'ACTIVE');
  }

  async getProfile(userId) {                       // "Manage profile": with the derived attribute /isProfileComplete
    const user = await this.users.findById(userId);
    if (!user) throw new AppError(404, 'User not found');
    return { ...user, is_profile_complete: AuthService.isProfileComplete(user) };
  }

  async updateProfile(userId, data) {
    const fullName = (data.fullName || '').trim();
    if (!fullName) throw new AppError(400, 'Name is required');
    await this.users.updateProfile(userId, {
      fullName,
      field: data.field || null,
      level: data.level || null,
      interests: this.#cleanInterests(data.interests),
      clubName: data.clubName || null,
    });
    return this.getProfile(userId);
  }

  static isProfileComplete(user) {                 // /isProfileComplete: a student needs a field and a level to apply
    return Boolean(user.field && user.level);
  }

  #cleanInterests(text) {                          // interests : String [0..5] → keep at most 5, separated by commas
    const list = String(text || '').split(',').map((s) => s.trim()).filter(Boolean);
    if (list.length > 5) throw new AppError(400, 'You can give at most 5 interests');
    return list.length ? list.join(', ') : null;
  }

  #session(user) {                                 // the answer after login/register: token + public user data
    const token = jwt.sign({ id: user.id, role: user.role, name: user.full_name });
    return { token, user: { id: user.id, fullName: user.full_name, email: user.email, role: user.role } };
  }
}

module.exports = AuthService;                      // exports the class
