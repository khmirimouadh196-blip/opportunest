// auth.js – keeps the login token and user in the browser (localStorage).
const Auth = {
  save(session) {
    localStorage.setItem('opportunest_token', session.token);
    localStorage.setItem('opportunest_user', JSON.stringify(session.user));
  },
  token() {
    return localStorage.getItem('opportunest_token');
  },
  user() {
    try { return JSON.parse(localStorage.getItem('opportunest_user')); } catch { return null; }
  },
  logout() {
    localStorage.removeItem('opportunest_token');
    localStorage.removeItem('opportunest_user');
    window.location.href = 'index.html';
  },
  // Call at the top of each protected page. Optional list of allowed roles.
  require(...roles) {
    const user = this.user();
    if (!user || !this.token()) { window.location.href = 'index.html'; return null; }
    if (roles.length && !roles.includes(user.role)) { window.location.href = this.homeFor(user); return null; }
    return user;
  },
  homeFor(user) {
    return user.role === 'STUDENT' ? 'opportunities.html' : 'manage.html';
  },
};
