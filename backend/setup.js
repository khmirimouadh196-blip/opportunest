// Creates the database, the tables and the test data in one command:
//   npm run setup
// It runs database/schema.sql and then database/seed.sql.
const fs = require('fs');
const path = require('path');
const mysql = require('mysql2/promise');
const config = require('./config');

async function runFile(connection, fileName) {
  const sql = fs.readFileSync(path.join(__dirname, '..', 'database', fileName), 'utf8');
  await connection.query(sql);
  console.log(`  ✔ ${fileName} executed`);
}

async function main() {
  console.log('Setting up the OpportuNest database...');
  const { database, ...serverSettings } = config.db; // connect without choosing a database yet
  const connection = await mysql.createConnection({ ...serverSettings, multipleStatements: true });
  try {
    await runFile(connection, 'schema.sql');
    await runFile(connection, 'seed.sql');
    console.log('Done! Now run: npm start');
  } finally {
    await connection.end();
  }
}

main().catch((err) => {
  console.error('\nSetup failed:', err.message);
  console.error('Check that MySQL is started (green) in the XAMPP Control Panel.');
  process.exit(1);
});
