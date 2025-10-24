#!/usr/bin/env python3
"""
OpenCV-based Food Spoilage Detection
Analyzes food color patterns to detect spoiled vs fresh food
"""

import cv2
import numpy as np
from typing import Tuple, Dict, List
import json
import os

class FoodSpoilageDetector:
    def __init__(self):
        """
        Initialize the food spoilage detector with color thresholds
        """
        # Color ranges for different food spoilage indicators
        self.color_ranges = {
            # Brown/gray colors (spoilage indicators)
            'spoiled_brown': {
                'lower': np.array([10, 50, 50]),   # Lower bound for brown/gray
                'upper': np.array([20, 255, 200])  # Upper bound for brown/gray
            },
            # Green mold colors
            'spoiled_green': {
                'lower': np.array([40, 40, 40]),   # Lower bound for green mold
                'upper': np.array([80, 255, 255])  # Upper bound for green mold
            },
            # Dark spots/black areas
            'spoiled_dark': {
                'lower': np.array([0, 0, 0]),      # Lower bound for dark areas
                'upper': np.array([180, 255, 50])  # Upper bound for dark areas
            },
            # Fresh food colors (bright, vibrant)
            'fresh_bright': {
                'lower': np.array([0, 100, 100]),  # Lower bound for bright colors
                'upper': np.array([180, 255, 255]) # Upper bound for bright colors
            }
        }
        
        # Spoilage detection parameters
        self.spoilage_threshold = 0.15  # 15% of image area showing spoilage signs
        self.min_contour_area = 100    # Minimum area for spoilage detection
        
    def preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Preprocess image for better spoilage detection
        
        Args:
            image: Input image
            
        Returns:
            Preprocessed image
        """
        # Convert to HSV for better color analysis
        hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
        
        # Apply Gaussian blur to reduce noise
        blurred = cv2.GaussianBlur(hsv, (5, 5), 0)
        
        return blurred
    
    def detect_spoilage_colors(self, image: np.ndarray) -> Dict[str, np.ndarray]:
        """
        Detect spoilage-related colors in the image
        
        Args:
            image: Preprocessed HSV image
            
        Returns:
            Dictionary of masks for different spoilage indicators
        """
        masks = {}
        
        # Create masks for each spoilage color range
        for color_name, color_range in self.color_ranges.items():
            if 'spoiled' in color_name:
                mask = cv2.inRange(image, color_range['lower'], color_range['upper'])
                masks[color_name] = mask
        
        return masks
    
    def analyze_spoilage_regions(self, masks: Dict[str, np.ndarray]) -> Dict[str, float]:
        """
        Analyze spoilage regions and calculate percentages
        
        Args:
            masks: Dictionary of color masks
            
        Returns:
            Dictionary with spoilage analysis results
        """
        results = {}
        total_pixels = masks[list(masks.keys())[0]].shape[0] * masks[list(masks.keys())[0]].shape[1]
        
        for color_name, mask in masks.items():
            # Find contours
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Calculate area of significant contours
            significant_area = 0
            for contour in contours:
                area = cv2.contourArea(contour)
                if area > self.min_contour_area:
                    significant_area += area
            
            # Calculate percentage
            percentage = (significant_area / total_pixels) * 100
            results[color_name] = percentage
            
        return results
    
    def detect_freshness_indicators(self, image: np.ndarray) -> float:
        """
        Detect freshness indicators (bright, vibrant colors)
        
        Args:
            image: Preprocessed HSV image
            
        Returns:
            Percentage of fresh-looking areas
        """
        fresh_mask = cv2.inRange(image, 
                                self.color_ranges['fresh_bright']['lower'],
                                self.color_ranges['fresh_bright']['upper'])
        
        total_pixels = fresh_mask.shape[0] * fresh_mask.shape[1]
        fresh_pixels = cv2.countNonZero(fresh_mask)
        
        return (fresh_pixels / total_pixels) * 100
    
    def determine_food_status(self, spoilage_results: Dict[str, float], 
                            freshness_percentage: float) -> Tuple[str, float]:
        """
        Determine overall food status based on analysis
        
        Args:
            spoilage_results: Results from spoilage analysis
            freshness_percentage: Percentage of fresh-looking areas
            
        Returns:
            Tuple of (status, confidence)
        """
        # Calculate total spoilage percentage
        total_spoilage = sum(spoilage_results.values())
        
        # Determine status based on thresholds
        if total_spoilage > self.spoilage_threshold * 100:
            status = "SPOILED"
            confidence = min(total_spoilage / 50, 1.0)  # Normalize to 0-1
        elif freshness_percentage > 30:
            status = "FRESH"
            confidence = min(freshness_percentage / 50, 1.0)
        else:
            status = "UNCERTAIN"
            confidence = 0.5
        
        return status, confidence
    
    def analyze_food_image(self, image_path: str) -> Dict:
        """
        Complete analysis of a food image
        
        Args:
            image_path: Path to the food image
            
        Returns:
            Dictionary with analysis results
        """
        # Load image
        image = cv2.imread(image_path)
        if image is None:
            return {"error": "Could not load image"}
        
        # Preprocess image
        processed_image = self.preprocess_image(image)
        
        # Detect spoilage colors
        spoilage_masks = self.detect_spoilage_colors(processed_image)
        
        # Analyze spoilage regions
        spoilage_results = self.analyze_spoilage_regions(spoilage_masks)
        
        # Detect freshness indicators
        freshness_percentage = self.detect_freshness_indicators(processed_image)
        
        # Determine overall status
        status, confidence = self.determine_food_status(spoilage_results, freshness_percentage)
        
        # Compile results
        results = {
            "status": status,
            "confidence": confidence,
            "spoilage_analysis": spoilage_results,
            "freshness_percentage": freshness_percentage,
            "total_spoilage_percentage": sum(spoilage_results.values()),
            "image_path": image_path
        }
        
        return results
    
    def analyze_camera_feed(self, camera_index: int = 0) -> Dict:
        """
        Analyze food from camera feed
        
        Args:
            camera_index: Camera index (default 0)
            
        Returns:
            Dictionary with analysis results
        """
        cap = cv2.VideoCapture(camera_index)
        
        if not cap.isOpened():
            return {"error": "Could not open camera"}
        
        # Capture frame
        ret, frame = cap.read()
        cap.release()
        
        if not ret:
            return {"error": "Could not capture frame"}
        
        # Save temporary image
        temp_path = "/tmp/food_analysis.jpg"
        cv2.imwrite(temp_path, frame)
        
        # Analyze the captured image
        results = self.analyze_food_image(temp_path)
        
        # Clean up temporary file
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        return results
    
    def create_visualization(self, image_path: str, results: Dict) -> np.ndarray:
        """
        Create visualization of analysis results
        
        Args:
            image_path: Path to original image
            results: Analysis results
            
        Returns:
            Image with visualization overlay
        """
        image = cv2.imread(image_path)
        if image is None:
            return None
        
        # Create overlay
        overlay = image.copy()
        
        # Add text with results
        status = results.get("status", "UNKNOWN")
        confidence = results.get("confidence", 0.0)
        
        # Choose color based on status
        if status == "FRESH":
            color = (0, 255, 0)  # Green
        elif status == "SPOILED":
            color = (0, 0, 255)  # Red
        else:
            color = (0, 255, 255)  # Yellow
        
        # Add status text
        cv2.putText(overlay, f"Status: {status}", (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
        cv2.putText(overlay, f"Confidence: {confidence:.2f}", (10, 70), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
        
        # Add spoilage percentages
        y_offset = 110
        for spoilage_type, percentage in results.get("spoilage_analysis", {}).items():
            cv2.putText(overlay, f"{spoilage_type}: {percentage:.1f}%", 
                       (10, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            y_offset += 25
        
        return overlay

# Example usage
if __name__ == "__main__":
    detector = FoodSpoilageDetector()
    
    # Test with camera
    print("Analyzing food from camera...")
    results = detector.analyze_camera_feed()
    
    if "error" not in results:
        print(f"Food Status: {results['status']}")
        print(f"Confidence: {results['confidence']:.2f}")
        print(f"Freshness: {results['freshness_percentage']:.1f}%")
        print(f"Total Spoilage: {results['total_spoilage_percentage']:.1f}%")
    else:
        print(f"Error: {results['error']}")
