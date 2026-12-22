# MediDrop — Automated Pharmacy Collection System

MediDrop is a Final Year Project that explores a self-service prescription collection workflow for hospital pharmacies. It combines a role-based web application, facial and QR-based patient verification, and an ESP32-controlled medicine collection drawer.

The prototype demonstrates how a digital prescription workflow can be connected to a physical collection compartment. It focuses on the collection and verification process rather than automated medicine selection or sorting.

## Project Objectives

- Develop a web application to manage patients, healthcare staff and prescriptions.
- Implement facial recognition and QR-based prescription verification in the collection workflow.
- Integrate an ESP32-controlled drawer to demonstrate the physical collection stage.
- Explore the integration of web application, database and IoT hardware in a pharmacy collection prototype.

## Key Features

- **Patient portal:** registration, login, dashboard and password-reset workflows.
- **Facial verification:** facial matching implemented with the Python `face_recognition` library, alongside browser-side face processing using `face-api.js`.
- **QR-based verification:** QR tokens are incorporated into the prescription collection verification workflow.
- **Doctor workflow:** prescription creation and management.
- **Pharmacist workflow:** prescription search, review, verification and rejection.
- **Administrator workflow:** staff and patient management views, with activity logging.
- **IoT collection drawer:** Flask communicates with an ESP32 over HTTP to control the physical drawer.
- **Weight monitoring:** an HX711 load-cell amplifier measures changes in drawer weight and supports the drawer-control logic.

## System Architecture

![MediDrop system architecture](screenshots/10-system-architecture.png)

At a high level, the web interface communicates with the Flask backend. The backend interacts with MySQL for application data and sends HTTP requests to the ESP32 controller. The ESP32 operates the servo-driven drawer and reads the load cell through the HX711 amplifier.

```text
Patient / Doctor / Pharmacist / Administrator
                    |
                    v
        HTML, CSS and JavaScript UI
                    |
                    v
              Python Flask
               /        \
              v          v
          MySQL DB    ESP32 HTTP Server
                           |
                           v
                    Servo + HX711
                      Load Cell
```

## Application Workflow

1. Patients register or sign in to the application.
2. Doctors create prescriptions through the doctor interface.
3. Pharmacists review prescriptions and verify or reject them.
4. At collection, the patient completes the facial and QR-based verification steps.
5. The Flask backend sends a control request to the ESP32.
6. The ESP32 operates the collection drawer and monitors weight changes through the load cell.

## Application Screenshots

The following screenshots show the main interfaces implemented for the different user roles.

### Patient Interface

![MediDrop dispenser home screen](screenshots/01-dispenser-home.jpg)

![Patient dashboard with active prescription](screenshots/02-patient-dashboard.jpg)

### Doctor Interface

![Doctor dashboard and prescription creation](screenshots/03-doctor-dashboard.png)

### Pharmacist Interface

![Pharmacist dashboard with pending prescriptions](screenshots/04-pharmacist-dashboard.png)

### Administrator Interface

![Administrator dashboard and staff list](screenshots/05-admin-dashboard.png)

## Dual Authentication and Collection Workflow

The collection interface combines facial verification with QR-based prescription verification before the backend initiates the drawer-control process.

![Facial verification interface](screenshots/06-facial-verification.jpg)

![QR verification interface](screenshots/07-qr-verification.jpg)

![Medicine collection interface](screenshots/08-collection-interface.jpg)

## Hardware Prototype

The physical prototype consists of an enclosed collection drawer integrated with the application. The photographs below show two states of the prototype: the collection compartment open and the compartment closed. They document the assembled prototype and its collection opening; they are not intended to show the internal wiring connections.

| Collection compartment open | Collection compartment closed |
|---|---|
| ![Physical prototype with drawer open](screenshots/11-physical-prototype-open.webp) | ![Physical prototype with drawer closed](screenshots/12-physical-prototype-closed.webp) |

The wiring diagram below provides the available documentation of the hardware connections.

![Hardware wiring diagram](screenshots/09-hardware-wiring-diagram.png)

## Technology Stack

| Area | Technologies |
|---|---|
| Backend | Python, Flask, Flask-CORS |
| Database | MySQL, MySQL Connector/Python |
| Frontend | HTML, CSS, JavaScript |
| Facial recognition and image processing | `face_recognition`, Dlib, OpenCV, NumPy, `face-api.js` |
| QR/token handling | PyJWT and QR-related application logic |
| IoT firmware | C++, ESP32, Arduino framework |
| Hardware | Servo motor, HX711 load-cell amplifier, load cell, status LED |
| Testing | pytest, Requests |

## Project Scope and Limitations

The implemented hardware is an **IoT-controlled collection drawer**. It does not automatically identify, sort or dispense individual medicines from stocked inventory. Weight sensing detects changes in the drawer; it does not identify which medicine has been collected.

The project is an academic prototype and has not been validated for deployment in a real clinical environment. The automated test suite has not been rerun as part of this GitHub preparation, so the presence of test files should not be interpreted as confirmation that all tests currently pass.

Further work would include end-to-end testing across the application, database and hardware; stronger server-side authorisation; consistent QR-token signature and expiry validation; secure ESP32 communication; and a documented biometric evaluation using a suitable consented dataset and reproducible metrics.

## Security and Privacy

This repository should not be used with real patient information or deployed in a clinical environment. Patient records and biometric evaluation image datasets have been excluded from the sanitised project copy. The application still has security limitations; configuration secrets must remain private, and the remaining security issues require review before any deployment beyond a controlled academic demonstration.

---

**Project type:** Final Year Project  
**Project focus:** Web application, dual authentication and IoT hardware integration
