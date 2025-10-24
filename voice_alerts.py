#!/usr/bin/env python3
"""
Voice Alert System for Food Spoilage Detection
Provides audio alerts based on food analysis results
"""

import pyttsx3
import threading
import time
from typing import Optional, Dict
import queue
import os

class VoiceAlertSystem:
    def __init__(self):
        """
        Initialize the voice alert system
        """
        self.engine = None
        self.alert_queue = queue.Queue()
        self.is_speaking = False
        self.last_alert_time = 0
        self.alert_cooldown = 5  # Minimum seconds between alerts
        
        # Initialize text-to-speech engine
        self._initialize_tts()
        
        # Start background thread for processing alerts
        self.alert_thread = threading.Thread(target=self._process_alerts)
        self.alert_thread.daemon = True
        self.alert_thread.start()
    
    def _initialize_tts(self):
        """
        Initialize the text-to-speech engine
        """
        try:
            self.engine = pyttsx3.init()
            
            # Configure voice properties
            voices = self.engine.getProperty('voices')
            if voices:
                # Try to use a female voice (usually index 1)
                if len(voices) > 1:
                    self.engine.setProperty('voice', voices[1].id)
                else:
                    self.engine.setProperty('voice', voices[0].id)
            
            # Set speech rate and volume
            self.engine.setProperty('rate', 150)  # Speed of speech
            self.engine.setProperty('volume', 0.8)  # Volume level (0.0 to 1.0)
            
            print("Voice alert system initialized successfully")
            
        except Exception as e:
            print(f"Failed to initialize voice alert system: {e}")
            self.engine = None
    
    def _process_alerts(self):
        """
        Background thread to process voice alerts
        """
        while True:
            try:
                alert_data = self.alert_queue.get(timeout=1)
                if alert_data:
                    self._speak_alert(alert_data)
                    self.alert_queue.task_done()
            except queue.Empty:
                continue
            except Exception as e:
                print(f"Error processing voice alert: {e}")
    
    def _speak_alert(self, alert_data: Dict):
        """
        Speak the alert message
        
        Args:
            alert_data: Dictionary containing alert information
        """
        if not self.engine:
            print("TTS engine not available")
            return
        
        current_time = time.time()
        
        # Check cooldown period
        if current_time - self.last_alert_time < self.alert_cooldown:
            return
        
        try:
            self.is_speaking = True
            self.last_alert_time = current_time
            
            message = alert_data.get('message', '')
            priority = alert_data.get('priority', 'normal')
            
            # Adjust speech rate based on priority
            if priority == 'high':
                self.engine.setProperty('rate', 120)  # Slower for important alerts
            else:
                self.engine.setProperty('rate', 150)  # Normal speed
            
            # Speak the message
            self.engine.say(message)
            self.engine.runAndWait()
            
            self.is_speaking = False
            
        except Exception as e:
            print(f"Error speaking alert: {e}")
            self.is_speaking = False
    
    def alert_food_status(self, status: str, confidence: float, 
                         gas_value: Optional[int] = None, 
                         spoilage_percentage: Optional[float] = None):
        """
        Generate voice alert based on food status
        
        Args:
            status: Food status ("FRESH", "SPOILED", "UNCERTAIN")
            confidence: Confidence level (0.0 to 1.0)
            gas_value: Gas sensor reading (optional)
            spoilage_percentage: Percentage of spoilage detected (optional)
        """
        if not self.engine:
            return
        
        # Create appropriate message based on status
        if status == "FRESH":
            message = self._create_fresh_alert(confidence, gas_value)
            priority = "normal"
        elif status == "SPOILED":
            message = self._create_spoiled_alert(confidence, gas_value, spoilage_percentage)
            priority = "high"
        else:
            message = self._create_uncertain_alert(confidence, gas_value)
            priority = "normal"
        
        # Add alert to queue
        alert_data = {
            'message': message,
            'priority': priority,
            'status': status,
            'confidence': confidence,
            'timestamp': time.time()
        }
        
        self.alert_queue.put(alert_data)
    
    def _create_fresh_alert(self, confidence: float, gas_value: Optional[int]) -> str:
        """
        Create alert message for fresh food
        
        Args:
            confidence: Confidence level
            gas_value: Gas sensor reading
            
        Returns:
            Alert message string
        """
        if confidence > 0.8:
            message = "Food appears to be fresh and safe to eat!"
        elif confidence > 0.6:
            message = "Food seems to be fresh, but please double-check."
        else:
            message = "Food might be fresh, but analysis is uncertain."
        
        if gas_value is not None:
            message += f" Gas sensor reading is {gas_value}."
        
        return message
    
    def _create_spoiled_alert(self, confidence: float, gas_value: Optional[int], 
                            spoilage_percentage: Optional[float]) -> str:
        """
        Create alert message for spoiled food
        
        Args:
            confidence: Confidence level
            gas_value: Gas sensor reading
            spoilage_percentage: Percentage of spoilage detected
            
        Returns:
            Alert message string
        """
        if confidence > 0.8:
            message = "WARNING! Food appears to be spoiled and unsafe to eat!"
        elif confidence > 0.6:
            message = "CAUTION! Food shows signs of spoilage. Do not consume!"
        else:
            message = "Food may be spoiled. Please inspect carefully before eating."
        
        if spoilage_percentage is not None:
            message += f" Spoilage detected in {spoilage_percentage:.1f} percent of the food."
        
        if gas_value is not None:
            message += f" Gas sensor reading is {gas_value}, indicating potential spoilage."
        
        return message
    
    def _create_uncertain_alert(self, confidence: float, gas_value: Optional[int]) -> str:
        """
        Create alert message for uncertain food status
        
        Args:
            confidence: Confidence level
            gas_value: Gas sensor reading
            
        Returns:
            Alert message string
        """
        message = "Food analysis is uncertain. Please inspect the food manually."
        
        if gas_value is not None:
            message += f" Gas sensor reading is {gas_value}."
        
        return message
    
    def custom_alert(self, message: str, priority: str = "normal"):
        """
        Send a custom voice alert
        
        Args:
            message: Custom message to speak
            priority: Alert priority ("normal" or "high")
        """
        alert_data = {
            'message': message,
            'priority': priority,
            'timestamp': time.time()
        }
        
        self.alert_queue.put(alert_data)
    
    def stop_speaking(self):
        """
        Stop current speech
        """
        if self.engine and self.is_speaking:
            self.engine.stop()
            self.is_speaking = False
    
    def set_alert_cooldown(self, seconds: int):
        """
        Set the minimum time between alerts
        
        Args:
            seconds: Minimum seconds between alerts
        """
        self.alert_cooldown = seconds
    
    def get_status(self) -> Dict:
        """
        Get current status of the voice alert system
        
        Returns:
            Dictionary with system status
        """
        return {
            'engine_available': self.engine is not None,
            'is_speaking': self.is_speaking,
            'queue_size': self.alert_queue.qsize(),
            'last_alert_time': self.last_alert_time,
            'alert_cooldown': self.alert_cooldown
        }

# Example usage
if __name__ == "__main__":
    voice_system = VoiceAlertSystem()
    
    # Test different alert types
    print("Testing voice alerts...")
    
    # Test fresh food alert
    voice_system.alert_food_status("FRESH", 0.85, gas_value=250)
    time.sleep(2)
    
    # Test spoiled food alert
    voice_system.alert_food_status("SPOILED", 0.75, gas_value=750, spoilage_percentage=25.5)
    time.sleep(2)
    
    # Test uncertain alert
    voice_system.alert_food_status("UNCERTAIN", 0.45, gas_value=450)
    time.sleep(2)
    
    # Test custom alert
    voice_system.custom_alert("System test completed successfully!", "normal")
    
    # Wait for all alerts to complete
    time.sleep(5)
    
    print("Voice alert testing completed")
