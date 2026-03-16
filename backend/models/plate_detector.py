"""
Number Plate Detection using YOLO (You Only Look Once)
This module handles detecting license plates in images using YOLOv8
"""

import cv2
import numpy as np
from pathlib import Path
import os

try:
    from ultralytics import YOLO
    YOLO_AVAILABLE = True
except ImportError:
    YOLO_AVAILABLE = False
    print("⚠️ Warning: ultralytics not installed. Using fallback detection.")

class PlateDetector:
    """
    Detects number plates in images using YOLO or fallback methods
    """
    
    def __init__(self, model_path=None):
        """
        Initialize the plate detector
        
        Args:
            model_path: Path to custom trained YOLO model (optional)
        """
        self.model = None
        self.use_yolo = False
        
        # Path to YOLO weights
        if model_path is None:
            # Check for custom model in yolo_weights folder
            weights_dir = Path(__file__).parent.parent.parent / "yolo_weights"
            custom_model = weights_dir / "plate_detector.pt"
            
            if custom_model.exists():
                model_path = str(custom_model)
            else:
                # Use pre-trained YOLOv8 (will download automatically)
                model_path = "yolov8n.pt"  # Nano model (fastest)
        
        # Try to load YOLO model
        if YOLO_AVAILABLE:
            try:
                print(f"📦 Loading YOLO model: {model_path}")
                self.model = YOLO(model_path)
                self.use_yolo = True
                print("✅ YOLO model loaded successfully!")
            except Exception as e:
                print(f"⚠️ Failed to load YOLO: {e}")
                print("📦 Using Haar Cascade fallback method...")
                self.use_yolo = False
        
        # Fallback: Haar Cascade for plate detection
        if not self.use_yolo:
            self._init_haar_cascade()
    
    def _init_haar_cascade(self):
        """
        Initialize Haar Cascade classifier as fallback
        Uses OpenCV's pre-trained Russian license plate detector
        """
        try:
            # Try to load Haar Cascade for Russian plates (works for Indian plates too)
            cascade_path = cv2.data.haarcascades + 'haarcascade_russian_plate_number.xml'
            self.haar_cascade = cv2.CascadeClassifier(cascade_path)
            
            if self.haar_cascade.empty():
                raise Exception("Failed to load Haar Cascade")
                
            print("✅ Haar Cascade loaded as fallback detector")
        except:
            print("⚠️ Haar Cascade not available. Using contour detection.")
            self.haar_cascade = None
    
    def detect(self, image):
        """
        Detect number plates in the given image
        
        Args:
            image: numpy array (BGR image from cv2.imread)
            
        Returns:
            List of detected plates with bounding boxes and confidence
            Format: [{'bbox': [x1, y1, x2, y2], 'confidence': 0.95}, ...]
        """
        
        if self.use_yolo and self.model is not None:
            return self._detect_with_yolo(image)
        elif self.haar_cascade is not None:
            return self._detect_with_haar(image)
        else:
            return self._detect_with_contours(image)
    
    def _detect_with_yolo(self, image):
        """
        Detect plates using YOLO model
        
        YOLO is a state-of-the-art object detection algorithm
        It divides image into grid and predicts bounding boxes
        """
        results = self.model(image, conf=0.25)  # Confidence threshold 25%
        
        detected_plates = []
        
        for result in results:
            boxes = result.boxes
            
            for box in boxes:
                # Get bounding box coordinates
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy().astype(int)
                confidence = float(box.conf[0])
                
                # Add to detected plates
                detected_plates.append({
                    'bbox': [x1, y1, x2, y2],
                    'confidence': confidence
                })
        
        # Sort by confidence (highest first)
        detected_plates.sort(key=lambda x: x['confidence'], reverse=True)
        
        return detected_plates
    
    def _detect_with_haar(self, image):
        """
        Detect plates using Haar Cascade classifier
        
        Haar Cascade uses machine learning based approach
        It's faster but less accurate than YOLO
        """
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Detect plates
        plates = self.haar_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,  # Image pyramid scale
            minNeighbors=4,   # Minimum neighbors for detection
            minSize=(50, 20)  # Minimum plate size
        )
        
        detected_plates = []
        
        for (x, y, w, h) in plates:
            # Filter based on aspect ratio (plates are wider than tall)
            aspect_ratio = w / h
            if 1.5 < aspect_ratio < 6:  # Typical plate ratio
                detected_plates.append({
                    'bbox': [x, y, x + w, y + h],
                    'confidence': 0.80  # Haar doesn't give confidence, use default
                })
        
        return detected_plates
    
    def _detect_with_contours(self, image):
        """
        Detect plates using contour detection (most basic method)
        
        This method finds rectangular shapes that might be plates
        It's the least accurate but works without external models
        """
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply bilateral filter to reduce noise while keeping edges sharp
        gray = cv2.bilateralFilter(gray, 11, 17, 17)
        
        # Edge detection using Canny
        edged = cv2.Canny(gray, 30, 200)
        
        # Find contours
        contours, _ = cv2.findContours(edged.copy(), cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        
        # Sort contours by area (largest first)
        contours = sorted(contours, key=cv2.contourArea, reverse=True)[:30]
        
        detected_plates = []
        
        for contour in contours:
            # Approximate contour to polygon
            peri = cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, 0.018 * peri, True)
            
            # If polygon has 4 corners, it might be a plate
            if len(approx) == 4:
                x, y, w, h = cv2.boundingRect(approx)
                
                # Check aspect ratio
                aspect_ratio = w / h
                if 1.5 < aspect_ratio < 6 and w > 60 and h > 20:
                    detected_plates.append({
                        'bbox': [x, y, x + w, y + h],
                        'confidence': 0.70  # Lower confidence for contour method
                    })
                    
                    # Take only the first good detection
                    if len(detected_plates) >= 3:
                        break
        
        return detected_plates
    
    def draw_detections(self, image, detections):
        """
        Draw bounding boxes on image for visualization
        
        Args:
            image: Original image
            detections: List of detected plates
            
        Returns:
            Image with drawn bounding boxes
        """
        image_copy = image.copy()
        
        for detection in detections:
            x1, y1, x2, y2 = detection['bbox']
            confidence = detection['confidence']
            
            # Draw rectangle
            cv2.rectangle(image_copy, (x1, y1), (x2, y2), (0, 255, 0), 2)
            
            # Draw confidence text
            label = f"Plate: {confidence:.2%}"
            cv2.putText(image_copy, label, (x1, y1 - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        return image_copy

# Example usage (for testing)
if __name__ == "__main__":
    detector = PlateDetector()
    
    # Test with an image
    test_image_path = "test_car.jpg"
    if os.path.exists(test_image_path):
        image = cv2.imread(test_image_path)
        detections = detector.detect(image)
        
        print(f"Found {len(detections)} plates:")
        for i, det in enumerate(detections):
            print(f"  Plate {i+1}: Confidence = {det['confidence']:.2%}")
        
        # Draw and save result
        result_image = detector.draw_detections(image, detections)
        cv2.imwrite("detection_result.jpg", result_image)
        print("✅ Result saved to detection_result.jpg")
    else:
        print("⚠️ No test image found. Place a test_car.jpg in the same directory.")
