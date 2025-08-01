from flask import Flask, render_template, request, redirect, url_for
from patient_data import add_patient, get_all_patients
import requests

app = Flask(__name__)


@app.route('/')
def home():
    return render_template('home.html')

# Patient page for demographics and history
@app.route('/patient', methods=['GET', 'POST'])
def patient():
    message = None
    API_BASE = 'http://localhost:3001/api'
    if request.method == 'POST':
        if request.form.get('action') == 'submit':
            # Capture form data
            name = request.form.get('name')
            age = request.form.get('age')
            gender = request.form.get('gender')
            history = request.form.get('history')
            # Save to Node.js API
            resp = requests.post(f'{API_BASE}/patients', json={
                'name': name,
                'age': age,
                'gender': gender,
                'history': history
            })
            if resp.status_code == 201:
                message = f"Patient {name} (Age: {age}, Gender: {gender}) submitted successfully!"
            else:
                message = f"Error saving patient: {resp.text}"
        elif request.form.get('action') == 'clear':
            return redirect(url_for('patient'))
    return render_template('patient.html', message=message)

# Route to view all patients
# Route to view all patients
@app.route('/patients')
def patients_list():
    API_BASE = 'http://localhost:3001/api'
    resp = requests.get(f'{API_BASE}/patients')
    if resp.status_code == 200:
        all_patients = resp.json()
    else:
        all_patients = []
    return render_template('patient_list.html', patients=all_patients)


# Route to capture symptoms for a patient
@app.route('/symptoms/<int:patient_id>', methods=['GET', 'POST'])
def symptoms(patient_id):
    message = None
    API_BASE = 'http://localhost:3001/api'
    # Fetch patient info
    patient_resp = requests.get(f'{API_BASE}/patients')
    patient_resp.raise_for_status()
    patients = patient_resp.json()
    patient = next((p for p in patients if p['patient_id'] == patient_id), None)
    if not patient:
        return "Invalid patient ID", 404

    # Handle POST to save symptoms
    if request.method == 'POST':
        areas = request.form.get('areas', '')
        areas_list = areas.split(',') if areas else []
        # Save symptoms to API
        resp = requests.post(f'{API_BASE}/symptoms', json={
            'patient_id': patient_id,
            'areas': areas_list
        })
        resp.raise_for_status()
        message = 'Symptoms saved!'

    # Fetch symptoms for this patient
    symptoms_resp = requests.get(f'{API_BASE}/symptoms/{patient_id}')
    symptoms_resp.raise_for_status()
    symptoms_data = symptoms_resp.json()
    # Get the latest symptoms record if exists
    selected_areas = symptoms_data[-1]['areas'] if symptoms_data and 'areas' in symptoms_data[-1] else []

    return render_template(
        'symptoms.html',
        patient_id=patient_id,
        message=message,
        selected_areas=selected_areas,
        patient_name=patient.get('name', ''),
        patient_age=patient.get('age', '')
    )

if __name__ == '__main__':
    app.run(debug=True)
