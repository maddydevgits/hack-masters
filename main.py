#!/usr/bin/env python3
"""
Main Integration Script for Food Spoilage Detection System
Combines ESP32 gas sensor, camera analysis, voice alerts, and web interface
"""

import sys
import time
import threading
import signal
from typing import Dict, Optional

# Import our custom modules
from esp32_communicator import ESP32Communicator
from food_detector import FoodSpoilageDetector
from voice_alerts import VoiceAlertSystem

class FoodSpoilageSystem:
    def __init__(self):
        """
        Initialize the complete food spoilage detection system
        """
        print("🍎 Initializing Food Spoilage Detection System...")
        
        # Initialize components
        self.esp32_comm = ESP32Communicator()
        self.food_detector = FoodSpoilageDetector()
        self.voice_system = VoiceAlertSystem()
        
        # System state
        self.running = False
        self.auto_analysis_enabled = False
        self.analysis_interval = 30  # seconds
        
        # Data storage
        self.current_status = {
            'gas_value': 0,
            'gas_status': 'UNKNOWN',
            'camera_status': 'UNKNOWN',
            'camera_confidence': 0.0,
            'spoilage_percentage': 0.0,
            'freshness_percentage': 0.0,
            'combined_status': 'UNKNOWN',
            'last_update': None
        }
        
        # Analysis history
        self.analysis_history = []
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self._signal_handler)
        signal.signal(signal.SIGTERM, self._signal_handler)
        
        print("✅ System initialization complete!")
    
    def _signal_handler(self, signum, frame):
        """Handle shutdown signals gracefully"""
        print(f"\n🛑 Received signal {signum}, shutting down...")
        self.stop()
        sys.exit(0)
    
    def start(self):
        """Start the complete system"""
        print("🚀 Starting Food Spoilage Detection System...")
        
        self.running = True
        
        # Connect to ESP32
        if self._connect_esp32():
            print("✅ ESP32 connected successfully")
        else:
            print("⚠️  ESP32 connection failed, continuing without ESP32...")
        
        # Start monitoring threads
        self._start_monitoring_threads()
        
        # Start auto-analysis if enabled
        if self.auto_analysis_enabled:
            self._start_auto_analysis()
        
        print("🎯 System is now running!")
        print("📱 Web interface available at: http://localhost:5000")
        print("🎤 Voice alerts are enabled")
        print("📷 Camera analysis is ready")
        print("\nPress Ctrl+C to stop the system")
        
        # Keep main thread alive
        try:
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()
    
    def stop(self):
        """Stop the system gracefully"""
        print("🛑 Stopping system...")
        
        self.running = False
        
        # Disconnect ESP32
        if self.esp32_comm:
            self.esp32_comm.disconnect()
        
        # Stop voice system
        if self.voice_system:
            self.voice_system.stop_speaking()
        
        print("✅ System stopped successfully")
    
    def _connect_esp32(self) -> bool:
        """Connect to ESP32"""
        if not self.esp32_comm:
            return False
        
        success = self.esp32_comm.connect()
        if success:
            self.esp32_comm.start_reading()
        
        return success
    
    def _start_monitoring_threads(self):
        """Start background monitoring threads"""
        # ESP32 monitoring thread
        esp32_thread = threading.Thread(target=self._monitor_esp32)
        esp32_thread.daemon = True
        esp32_thread.start()
        
        # System status monitoring thread
        status_thread = threading.Thread(target=self._monitor_system_status)
        status_thread.daemon = True
        status_thread.start()
    
    def _monitor_esp32(self):
        """Monitor ESP32 data in background"""
        while self.running:
            try:
                if self.esp32_comm and self.esp32_comm.serial_connection:
                    data = self.esp32_comm.get_latest_data()
                    if data:
                        gas_value, gas_status = data
                        self.current_status['gas_value'] = gas_value
                        self.current_status['gas_status'] = gas_status
                        self.current_status['last_update'] = time.time()
                        
                        # Update combined status
                        self._update_combined_status()
                
                time.sleep(0.5)  # Check every 500ms
                
            except Exception as e:
                print(f"Error monitoring ESP32: {e}")
                time.sleep(5)
    
    def _monitor_system_status(self):
        """Monitor overall system status"""
        while self.running:
            try:
                # Check ESP32 connection
                esp32_connected = (self.esp32_comm and 
                                 self.esp32_comm.serial_connection and 
                                 self.esp32_comm.serial_connection.is_open)
                
                # Check camera availability
                camera_available = self._check_camera_availability()
                
                # Check voice system
                voice_available = self.voice_system.get_status()['engine_available']
                
                # Log status every 30 seconds
                if int(time.time()) % 30 == 0:
                    print(f"📊 System Status - ESP32: {'✅' if esp32_connected else '❌'}, "
                          f"Camera: {'✅' if camera_available else '❌'}, "
                          f"Voice: {'✅' if voice_available else '❌'}")
                
                time.sleep(1)
                
            except Exception as e:
                print(f"Error monitoring system status: {e}")
                time.sleep(5)
    
    def _check_camera_availability(self) -> bool:
        """Check if camera is available"""
        try:
            import cv2
            cap = cv2.VideoCapture(0)
            available = cap.isOpened()
            cap.release()
            return available
        except:
            return False
    
    def _update_combined_status(self):
        """Update combined status based on all sensors"""
        gas_status = self.current_status['gas_status']
        camera_status = self.current_status['camera_status']
        
        # Simple logic for combined status
        if gas_status == 'SPOILED' or camera_status == 'SPOILED':
            self.current_status['combined_status'] = 'SPOILED'
        elif gas_status == 'FRESH' and camera_status == 'FRESH':
            self.current_status['combined_status'] = 'FRESH'
        else:
            self.current_status['combined_status'] = 'UNCERTAIN'
    
    def analyze_food(self) -> Dict:
        """Perform complete food analysis"""
        print("🔍 Analyzing food...")
        
        results = {
            'timestamp': time.time(),
            'gas_analysis': None,
            'camera_analysis': None,
            'combined_result': None
        }
        
        # Gas sensor analysis
        if self.esp32_comm and self.esp32_comm.serial_connection:
            data = self.esp32_comm.get_latest_data()
            if data:
                gas_value, gas_status = data
                results['gas_analysis'] = {
                    'value': gas_value,
                    'status': gas_status
                }
        
        # Camera analysis
        try:
            camera_results = self.food_detector.analyze_camera_feed()
            if 'error' not in camera_results:
                results['camera_analysis'] = camera_results
                self.current_status['camera_status'] = camera_results['status']
                self.current_status['camera_confidence'] = camera_results['confidence']
                self.current_status['spoilage_percentage'] = camera_results['total_spoilage_percentage']
                self.current_status['freshness_percentage'] = camera_results['freshness_percentage']
        except Exception as e:
            print(f"Camera analysis error: {e}")
            results['camera_analysis'] = {'error': str(e)}
        
        # Determine combined result
        self._update_combined_status()
        results['combined_result'] = {
            'status': self.current_status['combined_status'],
            'confidence': self.current_status['camera_confidence']
        }
        
        # Add to history
        self.analysis_history.append(results)
        if len(self.analysis_history) > 100:
            self.analysis_history.pop(0)
        
        # Trigger voice alert
        if results['combined_result']['status'] != 'UNKNOWN':
            self._trigger_voice_alert(results)
        
        print(f"✅ Analysis complete: {results['combined_result']['status']}")
        return results
    
    def _trigger_voice_alert(self, results: Dict):
        """Trigger voice alert based on analysis results"""
        try:
            combined_result = results['combined_result']
            gas_analysis = results.get('gas_analysis', {})
            camera_analysis = results.get('camera_analysis', {})
            
            status = combined_result['status']
            confidence = combined_result['confidence']
            gas_value = gas_analysis.get('value') if gas_analysis else None
            spoilage_percentage = camera_analysis.get('total_spoilage_percentage') if camera_analysis else None
            
            self.voice_system.alert_food_status(
                status, confidence, gas_value, spoilage_percentage
            )
            
        except Exception as e:
            print(f"Error triggering voice alert: {e}")
    
    def _start_auto_analysis(self):
        """Start automatic periodic analysis"""
        def auto_analyze():
            while self.running and self.auto_analysis_enabled:
                try:
                    self.analyze_food()
                    time.sleep(self.analysis_interval)
                except Exception as e:
                    print(f"Error in auto-analysis: {e}")
                    time.sleep(10)
        
        auto_thread = threading.Thread(target=auto_analyze)
        auto_thread.daemon = True
        auto_thread.start()
        print(f"🔄 Auto-analysis started (every {self.analysis_interval} seconds)")
    
    def enable_auto_analysis(self, interval: int = 30):
        """Enable automatic periodic analysis"""
        self.auto_analysis_enabled = True
        self.analysis_interval = interval
        self._start_auto_analysis()
    
    def disable_auto_analysis(self):
        """Disable automatic periodic analysis"""
        self.auto_analysis_enabled = False
        print("⏹️  Auto-analysis disabled")
    
    def get_status(self) -> Dict:
        """Get current system status"""
        return {
            'running': self.running,
            'esp32_connected': (self.esp32_comm and 
                              self.esp32_comm.serial_connection and 
                              self.esp32_comm.serial_connection.is_open),
            'camera_available': self._check_camera_availability(),
            'voice_enabled': self.voice_system.get_status()['engine_available'],
            'auto_analysis_enabled': self.auto_analysis_enabled,
            'analysis_interval': self.analysis_interval,
            'current_status': self.current_status,
            'analysis_count': len(self.analysis_history)
        }
    
    def get_history(self) -> list:
        """Get analysis history"""
        return self.analysis_history[-20:]  # Return last 20 analyses

# Command-line interface
def main():
    """Main function for command-line usage"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Food Spoilage Detection System')
    parser.add_argument('--auto-analysis', action='store_true', 
                       help='Enable automatic periodic analysis')
    parser.add_argument('--interval', type=int, default=30,
                       help='Analysis interval in seconds (default: 30)')
    parser.add_argument('--web-only', action='store_true',
                       help='Start only the web interface')
    
    args = parser.parse_args()
    
    # Create and start system
    system = FoodSpoilageSystem()
    
    if args.web_only:
        print("🌐 Starting web interface only...")
        # Import and run Flask app
        from app import app
        app.run(debug=False, host='0.0.0.0', port=5000)
    else:
        if args.auto_analysis:
            system.enable_auto_analysis(args.interval)
        
        system.start()

if __name__ == "__main__":
    main()
