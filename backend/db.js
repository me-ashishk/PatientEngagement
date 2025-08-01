const { Pool } = require('pg');

const pool = new Pool({
  user: 'posgres',
  host: 'localhost',
  database: 'patient_engage',
  password: 'password',
  port: 5431,
});

module.exports = pool;
