# 🍎 Food Spoilage Detection System

A comprehensive IoT system that combines ESP32 gas sensor readings, computer vision-based food analysis, voice alerts, and a web interface to detect spoiled food in real-time.

## 🌟 Features

- **ESP32 Gas Sensor Integration**: Real-time monitoring of food spoilage gases
- **Computer Vision Analysis**: OpenCV-based color detection for spoiled food identification
- **Voice Alerts**: Text-to-speech notifications for food status
- **Web Interface**: Modern Flask web app with Tailwind CSS for monitoring and control
- **LED Control**: Visual indicators (Red/Green LEDs) based on food status
- **Real-time Monitoring**: Live camera feed and sensor data visualization
- **Detection History**: Track analysis results over time

## 🛠️ Hardware Requirements

### ESP32 Setup
- ESP32 development board
- Gas sensor (MQ-135 or similar)
- Red LED
- Green LED
- Resistors (220Ω for LEDs)
- Breadboard and jumper wires

### Computer Setup
- Python 3.8+
- USB camera or webcam
- Speakers/audio output for voice alerts
- USB cable for ESP32 connection

## 📋 Software Requirements

### Python Dependencies
```bash
pip install -r requirements.txt
```

### Required Libraries
- Flask (web framework)
- OpenCV (computer vision)
- PySerial (ESP32 communication)
- pyttsx3 (text-to-speech)
- NumPy (numerical computing)
- Pillow (image processing)

## 🔧 Hardware Setup

### ESP32 Circuit Connections

```
ESP32 Pin Connections:
- A0 (Analog) → Gas Sensor Signal Pin
- Pin 2 (Digital) → Red LED (with 220Ω resistor)
- Pin 4 (Digital) → Green LED (with 220Ω resistor)
- 3.3V → Gas Sensor VCC
- GND → Gas Sensor GND, LED cathodes
```

### Gas Sensor Wiring
- **VCC**: Connect to ESP32 3.3V
- **GND**: Connect to ESP32 GND
- **Signal**: Connect to ESP32 A0 (analog pin)

### LED Wiring
- **Red LED**: Anode → 220Ω resistor → ESP32 Pin 2, Cathode → GND
- **Green LED**: Anode → 220Ω resistor → ESP32 Pin 4, Cathode → GND

## 🚀 Installation & Setup

### 1. Clone/Download the Project
```bash
git clone <repository-url>
cd hack-masters
```

### 2. Install Python Dependencies
```bash
pip install -r requirements.txt
```

### 3. Upload ESP32 Code
1. Open Arduino IDE
2. Install ESP32 board support
3. Open `esp32_gas_sensor.ino`
4. Select your ESP32 board and COM port
5. Upload the code

### 4. Connect Hardware
- Connect ESP32 to computer via USB
- Ensure gas sensor and LEDs are properly wired
- Connect camera/webcam to computer

## 🎯 Usage

### Quick Start
```bash
# Start the complete system
python main.py

# Start with auto-analysis enabled
python main.py --auto-analysis --interval 30

# Start only web interface
python main.py --web-only
```

### Web Interface
1. Open browser and navigate to `http://localhost:5000`
2. Click "Connect" to establish ESP32 connection
3. Use "Analyze Food" button for manual analysis
4. Monitor real-time sensor data and camera feed

### Command Line Options
- `--auto-analysis`: Enable automatic periodic analysis
- `--interval N`: Set analysis interval in seconds (default: 30)
- `--web-only`: Start only the web interface

## 📊 System Components

### 1. ESP32 Gas Sensor (`esp32_gas_sensor.ino`)
- Reads gas sensor values
- Controls LED indicators
- Sends data via Serial communication
- Thresholds: <300 (Fresh), >600 (Spoiled)

### 2. ESP32 Communicator (`esp32_communicator.py`)
- Handles serial communication with ESP32
- Auto-detects COM ports
- Manages LED control commands
- Thread-safe data reading

### 3. Food Detector (`food_detector.py`)
- OpenCV-based color analysis
- Detects spoilage indicators (brown, green mold, dark spots)
- Calculates freshness percentages
- Camera feed integration

### 4. Voice Alerts (`voice_alerts.py`)
- Text-to-speech notifications
- Priority-based alert system
- Configurable voice settings
- Background processing

### 5. Flask Web App (`app.py`)
- RESTful API endpoints
- Real-time status monitoring
- Camera feed streaming
- Control panel interface

### 6. Main Integration (`main.py`)
- Orchestrates all components
- System monitoring and management
- Command-line interface
- Graceful shutdown handling

## 🔍 API Endpoints

### System Status
- `GET /api/status` - Get current system status
- `GET /api/history` - Get detection history

### Analysis
- `POST /api/analyze` - Analyze food from camera

### ESP32 Control
- `POST /api/esp32/connect` - Connect to ESP32
- `POST /api/esp32/disconnect` - Disconnect from ESP32
- `POST /api/leds/control` - Control LED status

### Voice Control
- `POST /api/voice/alert` - Send custom voice alert
- `POST /api/voice/stop` - Stop current voice output

### Camera
- `GET /api/camera/feed` - Live camera feed stream

## 🎛️ Configuration

### Gas Sensor Thresholds
Modify in `esp32_gas_sensor.ino`:
```cpp
const int GAS_THRESHOLD_LOW = 300;   // Below this = fresh food
const int GAS_THRESHOLD_HIGH = 600;  // Above this = spoiled food
```

### Color Detection Parameters
Modify in `food_detector.py`:
```python
self.spoilage_threshold = 0.15  # 15% spoilage threshold
self.min_contour_area = 100     # Minimum contour area
```

### Voice Settings
Modify in `voice_alerts.py`:
```python
self.engine.setProperty('rate', 150)    # Speech rate
self.engine.setProperty('volume', 0.8)   # Volume level
```

## 🐛 Troubleshooting

### ESP32 Connection Issues
1. Check COM port in Device Manager
2. Ensure ESP32 drivers are installed
3. Try different USB cables/ports
4. Verify baudrate settings (115200)

### Camera Issues
1. Ensure camera is not used by other applications
2. Check camera permissions
3. Try different camera indices (0, 1, 2...)

### Voice Alert Issues
1. Install system TTS voices
2. Check audio output settings
3. Verify pyttsx3 installation

### Web Interface Issues
1. Check if port 5000 is available
2. Ensure Flask is properly installed
3. Check browser console for errors

## 📈 Performance Optimization

### For Better Accuracy
- Ensure good lighting for camera analysis
- Calibrate gas sensor thresholds for your environment
- Use high-quality camera/webcam
- Position food properly in camera view

### For Better Performance
- Close unnecessary applications
- Use SSD storage for faster I/O
- Ensure stable USB connection to ESP32
- Monitor system resources

## 🔒 Security Considerations

- The web interface runs on localhost by default
- No authentication is implemented (suitable for local use only)
- Consider adding authentication for production deployment
- Ensure ESP32 communication is secure in sensitive environments

## 📝 License

This project is open source. Please check the license file for details.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit pull requests or open issues for bugs and feature requests.

## 📞 Support

For support and questions:
1. Check the troubleshooting section
2. Review the code comments and documentation
3. Open an issue on the project repository

---

**Happy Food Detection! 🍎✨**
