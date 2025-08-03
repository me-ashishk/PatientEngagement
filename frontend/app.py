
from flask import Flask, render_template, request, redirect, url_for, session
from flask_dance.contrib.google import make_google_blueprint, google
from flask_dance.contrib.facebook import make_facebook_blueprint, facebook

import os
from dotenv import load_dotenv
import requests


load_dotenv()
app = Flask(__name__)
app.secret_key = "supersecretkey"  # Change this in production

# OAuth setup (replace client_id and client_secret with your actual values)
google_bp = make_google_blueprint(
    client_id=os.environ.get("GOOGLE_CLIENT_ID"),
    client_secret=os.environ.get("GOOGLE_CLIENT_SECRET"),
    scope=[
        "https://www.googleapis.com/auth/userinfo.email",
        "openid",
        "https://www.googleapis.com/auth/userinfo.profile"
    ]
)
facebook_bp = make_facebook_blueprint(
    client_id=os.environ.get("FACEBOOK_CLIENT_ID"),
    client_secret=os.environ.get("FACEBOOK_CLIENT_SECRET"),
    scope=["email"]
)

app.register_blueprint(google_bp, url_prefix="/google_login")
app.register_blueprint(facebook_bp, url_prefix="/facebook_login")

# Debug: print all registered routes
print("Registered routes:")
print(app.url_map)



def get_logged_in_user():
    # Check Google login
    if google.authorized:
        resp = google.get("/oauth2/v2/userinfo")
        if resp.ok:
            info = resp.json()
            return {"provider": "google", "name": info.get("name"), "email": info.get("email")}
    # Check Facebook login
    if facebook.authorized:
        resp = facebook.get("/me?fields=name,email")
        if resp.ok:
            info = resp.json()
            return {"provider": "facebook", "name": info.get("name"), "email": info.get("email")}
    return None

@app.route('/')
def home():
    user = get_logged_in_user()
    return render_template('home.html', user=user)

# Patient page for demographics and history
@app.route('/patient', methods=['GET', 'POST'])
def patient():
    user = get_logged_in_user()
    if not user:
        return redirect(url_for('login'))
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
    return render_template('patient.html', message=message, user=user)

# Route to view all patients
# Route to view all patients
@app.route('/patients')
def patients_list():
    user = get_logged_in_user()
    if not user:
        return redirect(url_for('login'))
    API_BASE = 'http://localhost:3001/api'
    resp = requests.get(f'{API_BASE}/patients')
    if resp.status_code == 200:
        all_patients = resp.json()
    else:
        all_patients = []
    return render_template('patient_list.html', patients=all_patients, user=user)


# Route to capture symptoms for a patient
@app.route('/symptoms/<int:patient_id>', methods=['GET', 'POST'])
def symptoms(patient_id):
    user = get_logged_in_user()
    if not user:
        return redirect(url_for('login'))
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
        patient_age=patient.get('age', ''),
        user=user
    )
@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/logout')
def logout():
    # Revoke tokens and clear session
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)
