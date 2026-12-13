// setup.js – creates the database, the tables and the test data with one command: npm run setup
// It runs database/schema.sql (the tables) and then database/seed.sql (the demo data).

const fs = require('fs');                          // "fs" (file system) is built into Node.js: it reads files
const path = require('path');                      // "path" is built into Node.js: it builds file paths that work on Windows and Linux
const mysql = require('mysql2/promise');           // the MySQL library, in its "promise" version so we can use async/await
const config = require('./config');               // our settings (MySQL user, password, ...)

async function runFile(connection, fileName) {     // runs every SQL command of one .sql file
  const filePath = path.join(__dirname, '..', 'database', fileName); // builds the path: backend/../database/<fileName>
  const sql = fs.readFileSync(filePath, 'utf8');   // reads the whole .sql file as text
  await connection.query(sql);                     // sends all the SQL to MySQL and waits until it is done
  console.log(`  ✔ ${fileName} executed`);         // prints a success line in the terminal
}

async function main() {                            // the main steps of the setup
  console.log('Setting up the OpportuNest database...'); // tells the user that the setup started
  const { database, ...serverSettings } = config.db;     // takes all DB settings EXCEPT the database name (it does not exist yet)
  const connection = await mysql.createConnection({ ...serverSettings, multipleStatements: true }); // connects to MySQL; multipleStatements lets one call run many SQL commands
  try {                                            // "try" so that the connection is closed even if something fails
    await runFile(connection, 'schema.sql');       // 1. creates the database and the 9 tables
    await runFile(connection, 'seed.sql');         // 2. inserts the test users and opportunities
    console.log('Done! Now run: npm start');       // tells the user what to do next
  } finally {                                      // "finally" always runs, error or not
    await connection.end();                        // closes the connection to MySQL
  }
}

main().catch((err) => {                            // runs main(); if any error happens, this function receives it
  console.error('\nSetup failed:', err.message);   // prints the error message in the terminal
  console.error('Check that MySQL is started (green) in the XAMPP Control Panel.'); // the most common cause
  process.exit(1);                                 // stops the program with an error code
});
