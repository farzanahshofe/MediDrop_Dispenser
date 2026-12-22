# GitHub Preparation Notes

This is a sanitised working copy prepared from the supplied MediDrop source archive. The original archive was not modified.

## Removed from this public-facing copy
- Patient JSON records and patient face-image directory.
- Biometric evaluation image directories (reference, authorised, impostor and distance images).
- Python bytecode and pytest cache files.
- Local patient-registration, test-data seeding, administrator-reset and pharmacist-update utility scripts that were tied to local data or database state.

The biometric evaluation scripts are retained, but they require an independently collected, consented and locally supplied dataset before they can be run. Do not publish identifiable face images or derived biometric templates without an appropriate lawful basis and explicit permission.

## Configuration changes
- Flask session secret now reads `FLASK_SECRET_KEY`; a random per-process fallback is used if it is absent.
- JWT signing key now reads `JWT_SECRET_KEY`; a random per-process fallback is used by the application. Set a stable secret in a private `.env` file for consistent QR-token generation.
- `generate_real_qr.py` requires `JWT_SECRET_KEY` to be configured.
- ESP32 Wi-Fi credentials are loaded from a local `secrets.h` file. Copy `secrets.h.example` to `secrets.h` and edit locally. `secrets.h` is ignored by Git.

**Credential rotation:** the original source archive contained hardcoded Wi-Fi and JWT credentials. Rotate both credentials wherever they may have been used. If the original archive or files were ever committed to a remote Git repository, remove secrets from Git history as well; changing the current files does not erase old commits.

## Important setup gaps
- No database schema or migration file was included in the supplied archive. A reproducible `schema.sql` still needs to be created from the actual MySQL database structure.
- No `platformio.ini` was included. The firmware source is retained at the project root; configure the actual board and libraries in the selected Arduino/PlatformIO environment.
- The Python dependency list is an initial manifest inferred from imports. Pin and verify versions in a clean virtual environment before treating it as a reproducible lockfile.
- The original code expects a MySQL database and ESP32 endpoint. Do not point tests at a production database. Configure `TEST_DB_NAME` to a dedicated disposable test database.

## Security issues not fixed by this preparation pass
- Review authentication and role enforcement on all sensitive Flask routes, especially face/QR verification, dispensing and drawer-control endpoints.
- Enforce the complete authentication sequence server-side before any dispensing action.
- Validate JWT signatures, claims and expiry during QR verification.
- Add device authentication and stronger transport protection for ESP32 communication.
- Review global CORS configuration and restrict allowed origins.
- Review database transaction boundaries for dispensing and inventory updates.

This preparation pass removes private data and hardcoded credentials from the working copy; it is not a security remediation or production-readiness certification.
