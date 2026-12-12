// auth.js – keeps the login token and the user in the browser (localStorage).
// localStorage = a small storage inside the browser that stays after closing the tab.

const Auth = {                                     // one object that groups all the login helpers
  save(session) {                                  // called after login/register with {token, user}
    localStorage.setItem('opportunest_token', session.token);               // stores the token
    localStorage.setItem('opportunest_user', JSON.stringify(session.user)); // stores the user (as JSON text)
  },
  token() {                                        // returns the stored token (or null)
    return localStorage.getItem('opportunest_token');
  },
  user() {                                         // returns the stored user as an object (or null)
    try { return JSON.parse(localStorage.getItem('opportunest_user')); } catch { return null; } // null if missing or broken
  },
  logout() {                                       // forgets the user and goes back to the login page
    localStorage.removeItem('opportunest_token');
    localStorage.removeItem('opportunest_user');
    window.location.href = 'index.html';           // changes the page
  },
  require(...roles) {                              // called at the top of each protected page, e.g. Auth.require('STUDENT')
    const user = this.user();                      // who is logged in?
    if (!user || !this.token()) { window.location.href = 'index.html'; return null; } // nobody → login page
    if (roles.length && !roles.includes(user.role)) { window.location.href = this.homeFor(user); return null; } // wrong role → their home page
    return user;                                   // allowed: give the user to the page
  },
  homeFor(user) {                                  // the first page of each role
    if (user.role === 'ADMIN') return 'admin.html';            // admins review listings, reports, clubs and users
    if (user.role === 'CLUB_MEMBER') return 'manage.html';     // club members manage their listings
    return 'opportunities.html';                               // students search opportunities
  },
};
