# Patient Engagement Application: Symptom Management

This project is a multi-stack application for patient engagement and symptom management.

## Structure
- `frontend/` — Python Flask app (UI)
- `backend/` — Node.js service (API, business logic)
- `database/` — Graph database setup (Neo4j)

## Getting Started

### Frontend (Flask)
1. Navigate to `frontend`.
2. Install Flask: `pip install flask`
3. Run: `python app.py`

### Backend (Node.js)
1. Navigate to `backend`.
2. Run: `npm init -y` (first time only)
3. Install Express: `npm install express`
4. Run: `node index.js`

### Database (Neo4j)
- See `database/README.md` for setup instructions.

## Notes
- Update backend to connect to Neo4j as needed.
- Extend frontend/backend for more features.
