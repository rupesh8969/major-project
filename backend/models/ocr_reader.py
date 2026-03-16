"""
OCR (Optical Character Recognition) Module
Extracts text from number plate images using Tesseract or EasyOCR
"""

import cv2
import numpy as np
import re

# Try to import OCR libraries
try:
    import pytesseract
    # If Tesseract is installed, set its path (Windows)
    # Uncomment and modify the path if tesseract is not in PATH
    # pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False
    print("⚠️ Warning: pytesseract not installed")

try:
    import easyocr
    EASYOCR_AVAILABLE = True
except ImportError:
    EASYOCR_AVAILABLE = False
    print("⚠️ Warning: easyocr not installed")

class OCRReader:
    """
    Reads text from license plate images using OCR
    Supports both Tesseract and EasyOCR
    """
    
    def __init__(self, use_easyocr=True):
        """
        Initialize OCR reader
        
        Args:
            use_easyocr: If True, prefer EasyOCR over Tesseract
        """
        self.use_easyocr = use_easyocr and EASYOCR_AVAILABLE
        self.use_tesseract = TESSERACT_AVAILABLE
        self.reader = None
        
        if self.use_easyocr:
            try:
                print("📦 Loading EasyOCR (this may take a moment on first run)...")
                # Initialize EasyOCR with English language
                # gpu=False for CPU usage (set True if you have CUDA GPU)
                self.reader = easyocr.Reader(['en'], gpu=False, verbose=False)
                print("✅ EasyOCR loaded successfully!")
            except Exception as e:
                print(f"⚠️ Failed to load EasyOCR: {e}")
                self.use_easyocr = False
        
        if not self.use_easyocr and self.use_tesseract:
            print("✅ Using Tesseract OCR")
        
        if not self.use_easyocr and not self.use_tesseract:
            print("❌ No OCR engine available! Please install pytesseract or easyocr")
    
    def read_text(self, image):
        """
        Extract text from plate image
        
        Args:
            image: Preprocessed plate image (numpy array)
            
        Returns:
            Extracted text string
        """
        
        if self.use_easyocr:
            return self._read_with_easyocr(image)
        elif self.use_tesseract:
            return self._read_with_tesseract(image)
        else:
            return "NO_OCR_ENGINE"
    
    def _read_with_easyocr(self, image):
        """
        Read text using EasyOCR
        
        EasyOCR is a deep learning-based OCR that's very accurate
        It can handle various fonts and orientations
        """
        try:
            # EasyOCR can work with both grayscale and color images
            # It returns list of (bbox, text, confidence)
            results = self.reader.readtext(image)
            
            if not results:
                return ""
            
            # Combine all detected text
            # Sort by x-coordinate to maintain left-to-right order
            results.sort(key=lambda x: x[0][0][0])  # Sort by left-most x coordinate
            
            text = " ".join([result[1] for result in results])
            
            # Clean the text
            text = self._clean_plate_text(text)
            
            return text
            
        except Exception as e:
            print(f"❌ EasyOCR error: {e}")
            return ""
    
    def _read_with_tesseract(self, image):
        """
        Read text using Tesseract OCR
        
        Tesseract is Google's open-source OCR engine
        Fast but may need more preprocessing
        """
        try:
            # Tesseract configuration
            # --psm 7: Treat image as a single text line
            # --oem 3: Use default OCR Engine Mode
            # -c tessedit_char_whitelist: Only allow these characters
            custom_config = r'--oem 3 --psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
            
            # Extract text
            text = pytesseract.image_to_string(image, config=custom_config)
            
            # Clean the text
            text = self._clean_plate_text(text)
            
            return text
            
        except Exception as e:
            print(f"❌ Tesseract error: {e}")
            return ""
    
    def _clean_plate_text(self, text):
        """
        Clean and format the extracted text
        
        - Remove special characters
        - Convert to uppercase
        - Remove spaces (plates usually don't have spaces in data)
        - Fix common OCR mistakes
        """
        
        # Convert to uppercase
        text = text.upper()
        
        # Remove newlines and extra spaces
        text = text.replace('\n', ' ').replace('\r', '')
        text = ' '.join(text.split())
        
        # Fix common OCR mistakes for license plates
        # O (letter) vs 0 (zero), I (letter) vs 1 (one), etc.
        replacements = {
            'O': '0',  # In most Indian plates, O is actually 0
            'I': '1',  # I is usually 1
            'Z': '2',  # Sometimes Z is misread 2
            'S': '5',  # S can be 5
            'B': '8',  # B can be 8
            'G': '6',  # G can be 6
        }
        
        # Apply replacements intelligently (only for digits in expected positions)
        # Indian format: XX00XX0000 or XX-00-XX-0000
        # First 2-4 chars are letters, rest are numbers
        
        # Keep only alphanumeric characters
        text = re.sub(r'[^A-Z0-9]', '', text)
        
        return text
    
    def read_text_with_confidence(self, image):
        """
        Extract text along with confidence scores
        
        Args:
            image: Preprocessed plate image
            
        Returns:
            Dictionary with 'text' and 'confidence'
        """
        
        if self.use_easyocr:
            try:
                results = self.reader.readtext(image)
                
                if not results:
                    return {"text": "", "confidence": 0.0}
                
                # Get text with highest confidence
                best_result = max(results, key=lambda x: x[2])
                text = self._clean_plate_text(best_result[1])
                confidence = best_result[2]
                
                return {"text": text, "confidence": confidence}
                
            except Exception as e:
                print(f"❌ Error: {e}")
                return {"text": "", "confidence": 0.0}
        
        elif self.use_tesseract:
            try:
                # Get detailed data from Tesseract
                custom_config = r'--oem 3 --psm 7'
                data = pytesseract.image_to_data(image, config=custom_config, output_type=pytesseract.Output.DICT)
                
                # Filter out empty text and low confidence
                texts = []
                confidences = []
                
                for i, conf in enumerate(data['conf']):
                    if int(conf) > 0:  # Valid confidence
                        text = data['text'][i]
                        if text.strip():
                            texts.append(text)
                            confidences.append(int(conf))
                
                if not texts:
                    return {"text": "", "confidence": 0.0}
                
                # Combine texts and calculate average confidence
                combined_text = " ".join(texts)
                avg_confidence = sum(confidences) / len(confidences) / 100.0  # Convert to 0-1 scale
                
                cleaned_text = self._clean_plate_text(combined_text)
                
                return {"text": cleaned_text, "confidence": avg_confidence}
                
            except Exception as e:
                print(f"❌ Error: {e}")
                return {"text": "", "confidence": 0.0}
        
        else:
            return {"text": "NO_OCR_ENGINE", "confidence": 0.0}
    
    def validate_plate_format(self, text):
        """
        Validate if extracted text matches Indian license plate format
        
        Indian formats:
        - XX00XX0000 (old format)
        - XX00XX0000 (new format, same structure)
        
        Returns:
            True if valid format, False otherwise
        """
        
        # Remove spaces and hyphens
        text = text.replace(" ", "").replace("-", "")
        
        # Check length (should be 10 characters)
        if len(text) != 10:
            return False
        
        # Check pattern: 2 letters, 2 digits, 2 letters, 4 digits
        pattern = r'^[A-Z]{2}[0-9]{2}[A-Z]{2}[0-9]{4}$'
        
        return bool(re.match(pattern, text))
    
    def format_plate_text(self, text):
        """
        Format plate text in standard format: XX-00-XX-0000
        
        Args:
            text: Raw plate text
            
        Returns:
            Formatted plate text
        """
        
        # Clean text
        text = text.replace(" ", "").replace("-", "").upper()
        
        # If length is correct, format it
        if len(text) == 10:
            return f"{text[0:2]}-{text[2:4]}-{text[4:6]}-{text[6:10]}"
        
        return text

# Example usage (for testing)
if __name__ == "__main__":
    ocr = OCRReader()
    
    # Test with a sample plate image
    test_image_path = "test_plate.jpg"
    import os
    
    if os.path.exists(test_image_path):
        image = cv2.imread(test_image_path)
        
        # Read text
        text = ocr.read_text(image)
        print(f"📝 Extracted Text: {text}")
        
        # Read with confidence
        result = ocr.read_text_with_confidence(image)
        print(f"📝 Text: {result['text']}")
        print(f"📊 Confidence: {result['confidence']:.2%}")
        
        # Validate format
        is_valid = ocr.validate_plate_format(result['text'])
        print(f"✅ Valid format: {is_valid}")
        
        # Format text
        formatted = ocr.format_plate_text(result['text'])
        print(f"📋 Formatted: {formatted}")
    else:
        print("⚠️ No test image found. Place a test_plate.jpg in the same directory.")
