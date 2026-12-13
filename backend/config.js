// config.js – all the settings of the backend in one place, so we never repeat them in other files.

module.exports = {                       // "module.exports" makes this object available to other files with require('./config')
  port: 3000,                            // the web server listens on port 3000 → the app opens at http://localhost:3000
  db: {                                  // settings used to connect to MySQL
    host: 'localhost',                   // MySQL runs on this same computer
    port: 3306,                          // 3306 is the default MySQL port (the one shown in XAMPP)
    user: 'root',                        // XAMPP's default MySQL user
    password: '',                        // XAMPP's default password is empty; write yours here if you set one
    database: 'opportunest',             // the name of our database (created by schema.sql)
  },
  tokenSecret: 'opportunest-sda-2026-change-me', // secret key used to sign login tokens; only the server knows it
  tokenHours: 8,                         // a login token stays valid for 8 hours, then the user must log in again
};
