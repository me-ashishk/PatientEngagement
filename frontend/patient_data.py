# Use Node.js API for patient CRUD operations
import requests

API_BASE = 'http://localhost:3001/api'

def add_patient(record):
    resp = requests.post(f'{API_BASE}/patients', json=record)
    resp.raise_for_status()
    return resp.json()

def get_all_patients():
    resp = requests.get(f'{API_BASE}/patients')
    resp.raise_for_status()
    return resp.json()

def clear_patients():
    # Not implemented in API; no-op or could be added as needed
    pass
