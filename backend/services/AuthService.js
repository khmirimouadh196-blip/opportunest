// Business layer: registration, login and profile.
const AppError = require('../utils/AppError');
const { hashPassword, checkPassword } = require('../utils/password');
const jwt = require('../utils/jwt');

class AuthService {
  constructor(userRepository) {
    this.users = userRepository;
  }

  async register(data) {
    const fullName = (data.fullName || '').trim();
    const email = (data.email || '').trim().toLowerCase();
    const password = data.password || '';
    // Admin accounts cannot be created from the public form.
    const role = data.role === 'CLUB_MEMBER' ? 'CLUB_MEMBER' : 'STUDENT';

    if (!fullName || !email || !password) throw new AppError(400, 'Name, email and password are required');
    if (!/^\S+@\S+\.\S+$/.test(email)) throw new AppError(400, 'Email is not valid');
    if (password.length < 6) throw new AppError(400, 'Password must have at least 6 characters');
    if (await this.users.findByEmail(email)) throw new AppError(400, 'This email is already used');

    const id = await this.users.create({
      fullName, email, role,
      passwordHash: hashPassword(password),
      field: data.field || null, level: data.level || null, interests: data.interests || null,
    });
    return this.#session({ id, full_name: fullName, email, role });
  }

  async login(email, password) {
    const user = await this.users.findByEmail(String(email || '').trim().toLowerCase());
    if (!user || !checkPassword(password || '', user.password_hash)) {
      throw new AppError(401, 'Invalid email or password');
    }
    return this.#session(user);
  }

  async getProfile(userId) {
    const user = await this.users.findById(userId);
    if (!user) throw new AppError(404, 'User not found');
    return user;
  }

  async updateProfile(userId, data) {
    const fullName = (data.fullName || '').trim();
    if (!fullName) throw new AppError(400, 'Name is required');
    await this.users.updateProfile(userId, {
      fullName, field: data.field || null, level: data.level || null, interests: data.interests || null,
    });
    return this.getProfile(userId);
  }

  // Token + the public user data sent to the browser.
  #session(user) {
    const token = jwt.sign({ id: user.id, role: user.role, name: user.full_name });
    return { token, user: { id: user.id, fullName: user.full_name, email: user.email, role: user.role } };
  }
}

module.exports = AuthService;
