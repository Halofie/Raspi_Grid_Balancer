# Simple 3-Phase Grid Monitoring System

A simplified system for monitoring 3-phase electrical loads using a Raspberry Pi and ESP32 with direct serial communication.

## System Overview

This system consists of two main components:

1. **Raspberry Pi** - Monitors 3-phase electrical loads and runs phase balance algorithm
2. **ESP32** - Receives phase balance results from Raspberry Pi via serial communication

## Architecture

```
[3-Phase Grid] → [Current Sensors] → [ADC] → [Raspberry Pi] → [Serial] → [ESP32]
```

## Features

- **Real-time 3-Phase Monitoring** - Continuous monitoring of R, Y, B phase loads
- **Phase Balance Algorithm** - Determines if phases are balanced or identifies lowest load phase
- **Direct Communication** - Simple serial communication between Pi and ESP32
- **No Database** - Lightweight system with no storage requirements
- **LED Status Indicators** - Visual feedback on ESP32

## Phase Balance Algorithm

The system uses this core algorithm:

```python
def check_phase_balance(phase_values, threshold=0.1):
    if len(phase_values) != 3:
        raise ValueError("phase_values must contain exactly 3 values [R, Y, B]")
    phases = ["R", "Y", "B"]
    avg = sum(phase_values) / 3
    deviations = [(val - avg) / avg for val in phase_values]
    if all(abs(dev) <= threshold for dev in deviations):
        return "BALANCED"
    else:
        # Find the phase with minimum load
        min_index = phase_values.index(min(phase_values))
        return f"LOWEST={phases[min_index]}"
```

## Quick Start

### 1. Raspberry Pi Setup

```bash
cd raspberry_pi_code/

# Install dependencies
pip3 install -r simple_requirements.txt

# Manual run for testing
python3 simple_phase_monitor.py

# Or install as service
chmod +x install_simple_service.sh
sudo ./install_simple_service.sh
```

### 2. ESP32 Setup

1. Install Arduino IDE
2. Upload `esp32_code/simple_esp32_controller.ino` to your ESP32
3. Connect ESP32 to Raspberry Pi via USB
4. Connect status LED to GPIO22

### 3. Hardware Connections

**Current Sensors → ADC → Raspberry Pi:**
- Phase R → ADC Channel 0
- Phase Y → ADC Channel 1  
- Phase B → ADC Channel 2

**Raspberry Pi → ESP32:**
- USB connection for serial communication

### 4. Network Configuration

- WiFi SSID: "Sai Ram"
- WiFi Password: "SaiJagannath"
- Serial: /dev/ttyUSB0 at 115200 baud

## Project Structure

```
raspiserver2/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI application entry point
│   ├── api/
│   │   ├── __init__.py
│   │   ├── devices.py       # Device management endpoints
│   │   ├── data.py          # Data collection endpoints
│   │   └── websocket.py     # WebSocket handlers
│   ├── models/
│   │   ├── __init__.py
│   │   ├── device.py        # Device data models
│   │   └── sensor_data.py   # Sensor data models
│   └── database/
│       ├── __init__.py
│       ├── connection.py    # Database connection
│       └── crud.py          # Database operations
├── config/
│   ├── __init__.py
│   └── settings.py          # Application configuration
├── esp32_code/
│   └── esp32_client.ino     # Example ESP32 Arduino code
├── data/                    # SQLite database files
├── tests/                   # Unit tests
└── requirements.txt
```

## ESP32 Integration

The server expects ESP32 devices to:
1. Connect to the WiFi hotspot "Sai Ram"
2. Register with the server via POST `/api/devices/register`
3. Send periodic data via POST `/api/data/sensor`
4. Maintain WebSocket connection for real-time updates

See `esp32_code/esp32_client.ino` for example implementation.

## API Endpoints

### Device Management
- `POST /api/devices/register` - Register a new ESP32 device
- `GET /api/devices` - List all registered devices
- `GET /api/devices/{device_id}` - Get device details
- `DELETE /api/devices/{device_id}` - Remove device

### Data Collection
- `POST /api/data/sensor` - Submit sensor data
- `GET /api/data/sensor/{device_id}` - Get device sensor history
- `GET /api/data/latest` - Get latest data from all devices

### WebSocket
- `WS /ws/{device_id}` - Real-time device communication

## Development

### Running Tests
```bash
pytest tests/
```

### Development Server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Configuration

Network settings and server configuration can be modified in `config/settings.py`.

## License

MIT License