const express = require('express');
const app = express();
const port = 3001;
const pool = require('./db');

app.get('/', (req, res) => {
  res.send('Node.js backend for Patient Engagement - Symptom Management');
});



// Create a new patient
app.use(express.json());
app.post('/api/patients', async (req, res) => {
  const { name, age, gender, history } = req.body;
  try {
    const result = await pool.query(
      'INSERT INTO patient (name, age, gender, history) VALUES ($1, $2, $3, $4) RETURNING *',
      [name, age, gender, history]
    );
    res.status(201).json(result.rows[0]);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// Get all patients
app.get('/api/patients', async (req, res) => {
  try {
    const result = await pool.query('SELECT * FROM patient ORDER BY patient_id');
    res.json(result.rows);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// Create a new symptom record for a patient
app.post('/api/symptoms', async (req, res) => {
  const { patient_id, areas } = req.body; // areas: array of strings
  try {
    const result = await pool.query(
      'INSERT INTO symptoms (patient_id, areas) VALUES ($1, $2) RETURNING *',
      [patient_id, areas]
    );
    res.status(201).json(result.rows[0]);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

// Get symptoms for a patient
app.get('/api/symptoms/:patient_id', async (req, res) => {
  const { patient_id } = req.params;
  try {
    const result = await pool.query(
      'SELECT * FROM symptoms WHERE patient_id = $1 ORDER BY symptom_id',
      [patient_id]
    );
    res.json(result.rows);
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

app.listen(port, () => {
  console.log(`Backend service running at http://localhost:${port}`);
});
