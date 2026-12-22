# MediDrop — Automated Pharmacy Collection System

MediDrop is a Final Year Project that explores a self-service prescription collection workflow for hospital pharmacies. It combines a web application, facial and QR-based patient verification, and an IoT-controlled collection drawer to support a more structured medicine pickup process.

The project focuses on reducing manual coordination during prescription collection while ensuring that access to the collection drawer is preceded by patient verification.

## Project Objectives

- Develop a web-based system for managing patients, healthcare staff and prescriptions.
- Implement facial recognition and QR-based prescription verification as part of the collection workflow.
- Integrate an ESP32-controlled drawer to demonstrate the physical collection stage.
- Explore how web technologies and IoT can work together in a pharmacy collection prototype.

## Key Features

- **Patient management:** Registration, login, patient dashboard and password-reset workflows.
- **Facial verification:** Facial matching using the Python `face_recognition` library, with browser-side face processing supported by `face-api.js`.
- **QR-based verification:** QR tokens form part of the prescription collection verification process.
- **Prescription management:** Doctor-side prescription creation and management.
- **Pharmacist workflow:** Prescription search, review, verification and rejection.
- **Administration:** Staff and patient management views and activity logging.
- **IoT collection drawer:** Flask communicates with an ESP32 over HTTP to control the drawer.
- **Weight monitoring:** An HX711 load-cell amplifier measures changes in drawer weight and supports the drawer's closure logic.
- **Testing utilities:** Pytest modules and separate diagnostic and evaluation scripts are included in the repository.

## System Architecture

```text
Patient / Doctor / Pharmacist / Administrator
                    |
                    v
          Web Interface
       HTML, CSS, JavaScript
                    |
                    v
              Flask App
               /     \
              v       v
        MySQL DB    ESP32 HTTP Server
                         |
                         v
                  Servo + HX711
                   Load Cell
```

## Application Workflow

1. Patients access the web application and complete the relevant account workflow.
2. Doctors create prescriptions through the application.
3. Pharmacists search for and review prescriptions, then verify or reject them.
4. During collection, the patient completes the facial and QR-based verification steps.
5. The Flask application sends a control request to the ESP32.
6. The ESP32 operates the servo-controlled drawer and monitors weight changes using the load cell.

## Technology Stack

| Area | Technologies |
|---|---|
| Backend | Python, Flask, Flask-CORS |
| Database | MySQL, MySQL Connector/Python |
| Frontend | HTML, CSS, JavaScript |
| Facial recognition | `face_recognition`, Dlib, OpenCV, NumPy, face-api.js |
| QR/token handling | PyJWT and QR-related application logic |
| IoT firmware | C++, ESP32, Arduino framework |
| Hardware | Servo motor, HX711 load-cell amplifier, load cell, status LED |
| Testing | pytest, Requests |

## Project Scope

The physical prototype demonstrates an **IoT-controlled collection drawer**. It does not automatically identify, sort or dispense individual medicines from stocked inventory. Weight sensing detects changes in the drawer; it does not identify which medicine has been collected.

MediDrop is an academic prototype and has not been validated for deployment in a real clinical environment.

## Repository Contents

- `app.py` — Flask application routes and workflows.
- `db.py` — MySQL database operations.
- `main.cpp` — ESP32 drawer-controller firmware.
- `database/schema.sql` — MySQL table definitions.
- `templates/` — Flask/Jinja web pages.
- `static/` — Frontend assets and JavaScript libraries.
- `tests/` — Pytest test modules and configuration.
- Root-level diagnostic and evaluation scripts — standalone checks for selected application and biometric-related functions.

## Testing Status

The repository includes automated test modules and standalone diagnostic/evaluation scripts. The test suite has **not been rerun as part of the GitHub preparation**, so the presence of these files should not be interpreted as confirmation that all tests currently pass. Some tests require a configured MySQL test database and application state.

## Limitations and Future Improvements

- Implement automated medicine identification, selection and dispensing if the system is extended beyond the collection-drawer prototype.
- Complete end-to-end testing across the web application, database and physical hardware.
- Strengthen server-side authentication and role-based authorisation for sensitive operations.
- Validate QR-token signatures, claims and expiry during verification.
- Secure communication between the Flask application and ESP32.
- Conduct a documented biometric evaluation using a suitable consented dataset and reproducible metrics.
- Evaluate hardware reliability, load-cell calibration and collection workflow performance under controlled conditions.

## Security and Privacy

This repository is a sanitised academic project copy. Patient records and biometric evaluation image datasets have been excluded. The application still has security limitations and must not be used with real patient information or deployed in a clinical environment.

---

**Project:** MediDrop — Automated Pharmacy Collection System  
**Project type:** Final Year Project
