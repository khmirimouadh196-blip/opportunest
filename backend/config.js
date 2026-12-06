// All settings in one place.
// XAMPP's MySQL uses the user "root" with an empty password by default.
module.exports = {
  port: 3000,
  db: {
    host: 'localhost',
    port: 3306,
    user: 'root',
    password: '',
    database: 'opportunest',
  },
  // Secret used to sign login tokens. Change it if you deploy the app for real.
  tokenSecret: 'opportunest-sda-2026-change-me',
  tokenHours: 8,
};
