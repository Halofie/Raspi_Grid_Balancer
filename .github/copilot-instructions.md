<!-- Simple 3-Phase Grid Monitoring System -->

This is a simplified system for monitoring 3-phase electrical loads using Raspberry Pi and ESP32 with direct serial communication.

## Project Structure
- `raspberry_pi_code/` - Raspberry Pi monitoring code
- `esp32_code/` - ESP32 Arduino code for receiving commands
- `tests/` - Test scripts

## Network Configuration
- WiFi SSID: Sai Ram
- WiFi Password: SaiJagannath
- Serial communication: /dev/ttyUSB0 at 115200 baud

## Key Features
- Real-time 3-phase load monitoring
- Phase balance algorithm
- Direct serial communication between Pi and ESP32
- No database storage - lightweight system
- LED status indicators

## Development Guidelines
- Keep it simple - no complex frameworks
- Use direct serial communication
- Focus on the phase balance algorithm
- Minimal dependencies
- Real-time monitoring only