# ESP32 firmware setup

The firmware source is `main.cpp` and uses the Arduino framework with an ESP32 board. The source archive did not include a PlatformIO project file, so this repository does not claim to be a ready-to-build PlatformIO project.

## Local Wi-Fi configuration
1. Copy `secrets.h.example` to `secrets.h`.
2. Set `WIFI_SSID` and `WIFI_PASSWORD` to your local 2.4 GHz network credentials.
3. Keep `secrets.h` untracked; it is excluded by `.gitignore`.
4. Install the ESP32 board support package and the `ESP32Servo` and `HX711` libraries in the Arduino development environment.
5. Verify the GPIO wiring and calibration values against your actual hardware before powering the mechanism.

The ESP32 currently exposes HTTP endpoints for drawer control and status. Device authentication and transport encryption are not implemented in the inspected firmware; do not expose the device endpoint to an untrusted network.
