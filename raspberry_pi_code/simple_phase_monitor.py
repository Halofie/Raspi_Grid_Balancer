#!/usr/bin/env python3
"""
Simplified Phase Monitor for Raspberry Pi
Monitors 3-phase loads and sends balance results to ESP32
No database storage - direct communication only
"""

import time
import serial
import logging
from datetime import datetime
import spidev

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/var/log/simple_phase_monitor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def check_phase_balance(phase_values, threshold=0.1):
    """
    Check phase balance and return result
    Args:
        phase_values: List of 3 values [R, Y, B]
        threshold: Balance threshold (default 0.1 = 10%)
    Returns:
        "BALANCED" or "LOWEST=R/Y/B"
    """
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

class SimplePhaseMonitor:
    def __init__(self):
        # Configuration
        self.esp32_serial_port = "/dev/ttyUSB0"
        self.esp32_baudrate = 115200
        self.monitoring_interval = 5.0  # seconds
        
        # Phase monitoring ADC channels
        self.phase_r_channel = 0
        self.phase_y_channel = 1
        self.phase_b_channel = 2
        
        # Hardware settings
        self.adc_reference_voltage = 3.3
        self.adc_resolution = 1024
        self.current_sensor_sensitivity = 0.1  # V/A
        self.max_current_rating = 20.0  # Amps
        
        # Serial connection
        self.esp32_serial = None
        
    def initialize(self):
        """Initialize ESP32 serial connection"""
        try:
            self.esp32_serial = serial.Serial(
                self.esp32_serial_port,
                self.esp32_baudrate,
                timeout=1
            )
            logger.info(f"ESP32 connection established on {self.esp32_serial_port}")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize ESP32 connection: {e}")
            return False
    
    def read_adc_channel(self, spi, channel):
        """Read ADC channel using SPI (MCP3008)"""
        try:
            adc = spi.xfer2([1, (8 + channel) << 4, 0])
            data = ((adc[1] & 3) << 8) + adc[2]
            return data
        except Exception as e:
            logger.error(f"Error reading ADC channel {channel}: {e}")
            return 0
    
    def convert_to_load_percentage(self, adc_value):
        """Convert ADC reading to load percentage"""
        try:
            # Convert ADC to voltage
            voltage = (adc_value * self.adc_reference_voltage) / self.adc_resolution
            
            # Convert voltage to current (based on current sensor)
            current = voltage / self.current_sensor_sensitivity
            
            # Convert current to load percentage
            load_percentage = (current / self.max_current_rating) * 100
            
            # Clamp to 0-100%
            return max(0, min(load_percentage, 100))
        except Exception as e:
            logger.error(f"Error converting ADC value {adc_value}: {e}")
            return 0
    
    def read_phase_loads(self):
        """Read current loads from all 3 phases"""
        try:
            # Initialize SPI
            spi = spidev.SpiDev()
            spi.open(0, 0)  # Bus 0, Device 0
            spi.max_speed_hz = 1000000
            
            # Read each phase
            r_raw = self.read_adc_channel(spi, self.phase_r_channel)
            y_raw = self.read_adc_channel(spi, self.phase_y_channel)
            b_raw = self.read_adc_channel(spi, self.phase_b_channel)
            
            spi.close()
            
            # Convert to load percentages
            loads = [
                self.convert_to_load_percentage(r_raw),
                self.convert_to_load_percentage(y_raw),
                self.convert_to_load_percentage(b_raw)
            ]
            
            return loads
            
        except Exception as e:
            logger.error(f"Error reading phase loads: {e}")
            # Return simulated data for testing
            import random
            return [
                random.uniform(20, 80),
                random.uniform(20, 80),
                random.uniform(20, 80)
            ]
    
    def send_result_to_esp32(self, result):
        """Send phase balance result to ESP32"""
        try:
            if self.esp32_serial and self.esp32_serial.is_open:
                command = f"PHASE_RESULT:{result}\n"
                self.esp32_serial.write(command.encode())
                
                # Wait for acknowledgment
                response = self.esp32_serial.readline().decode().strip()
                if response.startswith("ACK:"):
                    logger.info(f"ESP32 acknowledged: {response}")
                    return True
                else:
                    logger.warning(f"Unexpected ESP32 response: {response}")
                    return False
            else:
                logger.error("ESP32 serial connection not available")
                return False
                
        except Exception as e:
            logger.error(f"Error sending result to ESP32: {e}")
            return False
    
    def run_monitoring_loop(self):
        """Main monitoring loop"""
        logger.info("Starting simple phase monitoring loop...")
        
        while True:
            try:
                # Read current phase loads
                phase_loads = self.read_phase_loads()
                
                # Check phase balance using your algorithm
                result = check_phase_balance(phase_loads, threshold=0.1)
                
                # Log current status
                logger.info(f"Phase Loads: R={phase_loads[0]:.1f}% Y={phase_loads[1]:.1f}% B={phase_loads[2]:.1f}% | Result: {result}")
                
                # Send result to ESP32
                self.send_result_to_esp32(result)
                
                # Wait for next monitoring cycle
                time.sleep(self.monitoring_interval)
                
            except KeyboardInterrupt:
                logger.info("Monitoring stopped by user")
                break
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                time.sleep(5)  # Wait before retrying
    
    def cleanup(self):
        """Clean up resources"""
        if self.esp32_serial and self.esp32_serial.is_open:
            self.esp32_serial.close()
        logger.info("Cleanup completed")

def main():
    """Main function"""
    monitor = SimplePhaseMonitor()
    
    try:
        if monitor.initialize():
            monitor.run_monitoring_loop()
        else:
            logger.error("Failed to initialize monitor")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
    finally:
        monitor.cleanup()

if __name__ == "__main__":
    main()