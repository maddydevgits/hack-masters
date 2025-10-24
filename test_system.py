#!/usr/bin/env python3
"""
Test Script for Food Spoilage Detection System
Tests individual components to ensure proper functionality
"""

import sys
import time
import traceback

def test_imports():
    """Test if all required modules can be imported"""
    print("🔍 Testing module imports...")
    
    try:
        import cv2
        print("✅ OpenCV imported successfully")
    except ImportError as e:
        print(f"❌ OpenCV import failed: {e}")
        return False
    
    try:
        import serial
        print("✅ PySerial imported successfully")
    except ImportError as e:
        print(f"❌ PySerial import failed: {e}")
        return False
    
    try:
        import pyttsx3
        print("✅ pyttsx3 imported successfully")
    except ImportError as e:
        print(f"❌ pyttsx3 import failed: {e}")
        return False
    
    try:
        import flask
        print("✅ Flask imported successfully")
    except ImportError as e:
        print(f"❌ Flask import failed: {e}")
        return False
    
    try:
        import numpy
        print("✅ NumPy imported successfully")
    except ImportError as e:
        print(f"❌ NumPy import failed: {e}")
        return False
    
    return True

def test_camera():
    """Test camera availability"""
    print("\n📷 Testing camera...")
    
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("❌ Camera not available")
            return False
        
        ret, frame = cap.read()
        cap.release()
        
        if ret:
            print("✅ Camera test successful")
            return True
        else:
            print("❌ Could not capture frame")
            return False
            
    except Exception as e:
        print(f"❌ Camera test failed: {e}")
        return False

def test_voice_system():
    """Test voice alert system"""
    print("\n🎤 Testing voice system...")
    
    try:
        from voice_alerts import VoiceAlertSystem
        
        voice_system = VoiceAlertSystem()
        status = voice_system.get_status()
        
        if status['engine_available']:
            print("✅ Voice system initialized successfully")
            
            # Test a simple alert
            voice_system.custom_alert("Voice system test successful!")
            time.sleep(2)
            
            return True
        else:
            print("❌ Voice system not available")
            return False
            
    except Exception as e:
        print(f"❌ Voice system test failed: {e}")
        traceback.print_exc()
        return False

def test_food_detector():
    """Test food detection system"""
    print("\n🔍 Testing food detector...")
    
    try:
        from food_detector import FoodSpoilageDetector
        
        detector = FoodSpoilageDetector()
        print("✅ Food detector initialized successfully")
        
        # Test camera analysis
        results = detector.analyze_camera_feed()
        
        if 'error' not in results:
            print(f"✅ Camera analysis successful: {results['status']}")
            return True
        else:
            print(f"⚠️  Camera analysis failed: {results['error']}")
            return False
            
    except Exception as e:
        print(f"❌ Food detector test failed: {e}")
        traceback.print_exc()
        return False

def test_esp32_communicator():
    """Test ESP32 communication"""
    print("\n📡 Testing ESP32 communicator...")
    
    try:
        from esp32_communicator import ESP32Communicator
        
        esp32 = ESP32Communicator()
        print("✅ ESP32 communicator initialized successfully")
        
        # Try to connect (this might fail if ESP32 is not connected)
        connected = esp32.connect()
        
        if connected:
            print("✅ ESP32 connected successfully")
            esp32.start_reading()
            time.sleep(2)
            
            # Try to get data
            data = esp32.get_latest_data()
            if data:
                print(f"✅ ESP32 data received: {data}")
            else:
                print("⚠️  No ESP32 data received")
            
            esp32.disconnect()
            return True
        else:
            print("⚠️  ESP32 not connected (this is normal if ESP32 is not plugged in)")
            return True  # Don't fail the test if ESP32 is not connected
            
    except Exception as e:
        print(f"❌ ESP32 communicator test failed: {e}")
        traceback.print_exc()
        return False

def test_flask_app():
    """Test Flask application"""
    print("\n🌐 Testing Flask application...")
    
    try:
        from app import app
        
        with app.test_client() as client:
            # Test status endpoint
            response = client.get('/api/status')
            if response.status_code == 200:
                print("✅ Flask app test successful")
                return True
            else:
                print(f"❌ Flask app test failed: {response.status_code}")
                return False
                
    except Exception as e:
        print(f"❌ Flask app test failed: {e}")
        traceback.print_exc()
        return False

def main():
    """Run all tests"""
    print("🧪 Starting Food Spoilage Detection System Tests...\n")
    
    tests = [
        ("Module Imports", test_imports),
        ("Camera", test_camera),
        ("Voice System", test_voice_system),
        ("Food Detector", test_food_detector),
        ("ESP32 Communicator", test_esp32_communicator),
        ("Flask Application", test_flask_app)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results.append((test_name, False))
    
    # Print summary
    print("\n" + "="*50)
    print("📊 TEST SUMMARY")
    print("="*50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:20} {status}")
        if result:
            passed += 1
    
    print("="*50)
    print(f"Tests passed: {passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed! System is ready to use.")
        return 0
    else:
        print("⚠️  Some tests failed. Please check the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
