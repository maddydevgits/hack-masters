#!/usr/bin/env python3
"""
ESP32 Serial Communication Module
Handles communication with ESP32 gas sensor and LED control
"""

import serial
import time
import threading
import queue
from typing import Optional, Tuple

class ESP32Communicator:
    def __init__(self, port: str = None, baudrate: int = 115200):
        """
        Initialize ESP32 communication
        
        Args:
            port: Serial port (e.g., '/dev/ttyUSB0' on Linux, 'COM3' on Windows)
            baudrate: Serial communication baudrate
        """
        self.port = port
        self.baudrate = baudrate
        self.serial_connection: Optional[serial.Serial] = None
        self.data_queue = queue.Queue()
        self.running = False
        self.reading_thread = None
        
    def connect(self) -> bool:
        """
        Connect to ESP32 via serial
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            if self.port is None:
                # Auto-detect port (common ESP32 ports)
                possible_ports = ['/dev/ttyUSB0', '/dev/ttyUSB1', '/dev/ttyACM0', 
                                'COM3', 'COM4', 'COM5', 'COM6']
                
                for port in possible_ports:
                    try:
                        self.serial_connection = serial.Serial(port, self.baudrate, timeout=1)
                        time.sleep(2)  # Wait for ESP32 to initialize
                        self.port = port
                        print(f"Connected to ESP32 on {port}")
                        return True
                    except serial.SerialException:
                        continue
                        
                print("Could not find ESP32 on any common ports")
                return False
            else:
                self.serial_connection = serial.Serial(self.port, self.baudrate, timeout=1)
                time.sleep(2)
                print(f"Connected to ESP32 on {self.port}")
                return True
                
        except Exception as e:
            print(f"Failed to connect to ESP32: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from ESP32"""
        self.running = False
        if self.reading_thread:
            self.reading_thread.join()
        
        if self.serial_connection and self.serial_connection.is_open:
            self.serial_connection.close()
            print("Disconnected from ESP32")
    
    def start_reading(self):
        """Start reading data from ESP32 in background thread"""
        if not self.serial_connection or not self.serial_connection.is_open:
            print("Not connected to ESP32")
            return
            
        self.running = True
        self.reading_thread = threading.Thread(target=self._read_data)
        self.reading_thread.daemon = True
        self.reading_thread.start()
        print("Started reading data from ESP32")
    
    def _read_data(self):
        """Background thread function to read data from ESP32"""
        while self.running:
            try:
                if self.serial_connection.in_waiting > 0:
                    line = self.serial_connection.readline().decode('utf-8').strip()
                    if line and ',' in line:
                        # Parse gas value and food status
                        parts = line.split(',')
                        if len(parts) == 2:
                            try:
                                gas_value = int(parts[0])
                                food_status = parts[1]
                                self.data_queue.put((gas_value, food_status))
                            except ValueError:
                                continue
                                
            except Exception as e:
                print(f"Error reading from ESP32: {e}")
                time.sleep(0.1)
    
    def get_latest_data(self) -> Optional[Tuple[int, str]]:
        """
        Get the latest gas sensor data
        
        Returns:
            Tuple of (gas_value, food_status) or None if no data available
        """
        try:
            return self.data_queue.get_nowait()
        except queue.Empty:
            return None
    
    def send_command(self, command: str) -> bool:
        """
        Send command to ESP32
        
        Args:
            command: Command to send (e.g., "RED_ON", "GREEN_ON", "LEDS_OFF")
            
        Returns:
            bool: True if command sent successfully
        """
        if not self.serial_connection or not self.serial_connection.is_open:
            return False
            
        try:
            self.serial_connection.write(f"{command}\n".encode())
            return True
        except Exception as e:
            print(f"Error sending command to ESP32: {e}")
            return False
    
    def control_leds(self, status: str):
        """
        Control LEDs based on food status
        
        Args:
            status: "FRESH", "SPOILED", or "UNCERTAIN"
        """
        if status == "FRESH":
            self.send_command("GREEN_ON")
        elif status == "SPOILED":
            self.send_command("RED_ON")
        else:
            self.send_command("LEDS_OFF")

# Example usage
if __name__ == "__main__":
    esp32 = ESP32Communicator()
    
    if esp32.connect():
        esp32.start_reading()
        
        try:
            while True:
                data = esp32.get_latest_data()
                if data:
                    gas_value, food_status = data
                    print(f"Gas Value: {gas_value}, Status: {food_status}")
                    
                    # Control LEDs based on status
                    esp32.control_leds(food_status)
                
                time.sleep(0.1)
                
        except KeyboardInterrupt:
            print("Stopping...")
            esp32.disconnect()
    else:
        print("Failed to connect to ESP32")
