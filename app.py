#!/usr/bin/env python3
"""
Flask Web Application for Food Spoilage Detection System
Provides a web interface to monitor and control the food detection system
"""

from flask import Flask, render_template, jsonify, request, Response
import json
import time
import threading
from datetime import datetime
import base64
import cv2
import numpy as np
from typing import Dict, List, Optional

# Import our custom modules
from esp32_communicator import ESP32Communicator
from food_detector import FoodSpoilageDetector
from voice_alerts import VoiceAlertSystem

app = Flask(__name__)

# Global system components
esp32_comm = None
food_detector = None
voice_system = None
system_status = {
    'esp32_connected': False,
    'camera_available': False,
    'voice_enabled': False,
    'last_update': None,
    'current_status': 'UNKNOWN',
    'gas_value': 0,
    'confidence': 0.0,
    'spoilage_percentage': 0.0,
    'freshness_percentage': 0.0
}

# Data storage for history
detection_history = []

class SystemManager:
    def __init__(self):
        """Initialize all system components"""
        global esp32_comm, food_detector, voice_system
        
        # Initialize components
        esp32_comm = ESP32Communicator()
        food_detector = FoodSpoilageDetector()
        voice_system = VoiceAlertSystem()
        
        # Start system monitoring
        self.monitoring_thread = threading.Thread(target=self._monitor_system)
        self.monitoring_thread.daemon = True
        self.monitoring_thread.start()
    
    def _monitor_system(self):
        """Background monitoring of all system components"""
        while True:
            try:
                # Check ESP32 connection
                if esp32_comm and esp32_comm.serial_connection:
                    system_status['esp32_connected'] = esp32_comm.serial_connection.is_open
                    
                    # Get latest gas sensor data
                    data = esp32_comm.get_latest_data()
                    if data:
                        gas_value, food_status = data
                        system_status['gas_value'] = gas_value
                        system_status['current_status'] = food_status
                        
                        # Control LEDs based on status
                        esp32_comm.control_leds(food_status)
                else:
                    system_status['esp32_connected'] = False
                
                # Check camera availability
                cap = cv2.VideoCapture(0)
                system_status['camera_available'] = cap.isOpened()
                cap.release()
                
                # Check voice system
                voice_status = voice_system.get_status()
                system_status['voice_enabled'] = voice_status['engine_available']
                
                system_status['last_update'] = datetime.now().isoformat()
                
                time.sleep(1)  # Update every second
                
            except Exception as e:
                print(f"Error in system monitoring: {e}")
                time.sleep(5)
    
    def analyze_food_from_camera(self) -> Dict:
        """Analyze food from camera feed"""
        if not food_detector:
            return {"error": "Food detector not initialized"}
        
        try:
            results = food_detector.analyze_camera_feed()
            
            if "error" not in results:
                # Update system status
                system_status['current_status'] = results['status']
                system_status['confidence'] = results['confidence']
                system_status['spoilage_percentage'] = results['total_spoilage_percentage']
                system_status['freshness_percentage'] = results['freshness_percentage']
                
                # Add to history
                detection_history.append({
                    'timestamp': datetime.now().isoformat(),
                    'status': results['status'],
                    'confidence': results['confidence'],
                    'spoilage_percentage': results['total_spoilage_percentage'],
                    'freshness_percentage': results['freshness_percentage'],
                    'gas_value': system_status['gas_value']
                })
                
                # Keep only last 100 entries
                if len(detection_history) > 100:
                    detection_history.pop(0)
                
                # Trigger voice alert
                if voice_system:
                    voice_system.alert_food_status(
                        results['status'],
                        results['confidence'],
                        system_status['gas_value'],
                        results['total_spoilage_percentage']
                    )
            
            return results
            
        except Exception as e:
            return {"error": f"Analysis failed: {str(e)}"}

# Initialize system manager
system_manager = SystemManager()

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/api/status')
def get_status():
    """Get current system status"""
    return jsonify(system_status)

@app.route('/api/analyze', methods=['POST'])
def analyze_food():
    """Analyze food from camera"""
    try:
        results = system_manager.analyze_food_from_camera()
        return jsonify(results)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/history')
def get_history():
    """Get detection history"""
    return jsonify(detection_history[-20:])  # Return last 20 entries

@app.route('/api/esp32/connect', methods=['POST'])
def connect_esp32():
    """Connect to ESP32"""
    try:
        if esp32_comm:
            success = esp32_comm.connect()
            if success:
                esp32_comm.start_reading()
                return jsonify({"success": True, "message": "Connected to ESP32"})
            else:
                return jsonify({"success": False, "message": "Failed to connect to ESP32"}), 400
        else:
            return jsonify({"success": False, "message": "ESP32 communicator not initialized"}), 500
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/esp32/disconnect', methods=['POST'])
def disconnect_esp32():
    """Disconnect from ESP32"""
    try:
        if esp32_comm:
            esp32_comm.disconnect()
            return jsonify({"success": True, "message": "Disconnected from ESP32"})
        else:
            return jsonify({"success": False, "message": "ESP32 communicator not initialized"}), 500
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/leds/control', methods=['POST'])
def control_leds():
    """Control ESP32 LEDs"""
    try:
        data = request.get_json()
        status = data.get('status', 'LEDS_OFF')
        
        if esp32_comm:
            esp32_comm.control_leds(status)
            return jsonify({"success": True, "message": f"LEDs set to {status}"})
        else:
            return jsonify({"success": False, "message": "ESP32 communicator not initialized"}), 500
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/voice/alert', methods=['POST'])
def send_voice_alert():
    """Send custom voice alert"""
    try:
        data = request.get_json()
        message = data.get('message', '')
        priority = data.get('priority', 'normal')
        
        if voice_system:
            voice_system.custom_alert(message, priority)
            return jsonify({"success": True, "message": "Voice alert sent"})
        else:
            return jsonify({"success": False, "message": "Voice system not initialized"}), 500
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/voice/stop', methods=['POST'])
def stop_voice():
    """Stop current voice output"""
    try:
        if voice_system:
            voice_system.stop_speaking()
            return jsonify({"success": True, "message": "Voice output stopped"})
        else:
            return jsonify({"success": False, "message": "Voice system not initialized"}), 500
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

@app.route('/api/camera/feed')
def camera_feed():
    """Live camera feed"""
    def generate_frames():
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            return
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Resize frame for web display
            frame = cv2.resize(frame, (640, 480))
            
            # Encode frame as JPEG
            ret, buffer = cv2.imencode('.jpg', frame)
            if not ret:
                continue
            
            frame_bytes = buffer.tobytes()
            
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
        
        cap.release()
    
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    import os
    os.makedirs('templates', exist_ok=True)
    os.makedirs('static', exist_ok=True)
    
    print("Starting Food Spoilage Detection System...")
    print("Web interface will be available at: http://localhost:5000")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
