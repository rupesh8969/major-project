"""
OCR (Optical Character Recognition) Module
Extracts text from number plate images using Tesseract or EasyOCR.
Enhanced with multi-pass recognition and smart character correction.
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
                print("✅ EasyOCR initialized successfully")
            except Exception as e:
                print(f"❌ Error initializing EasyOCR: {e}")
                self.use_easyocr = False
        
        if not self.use_easyocr and not self.use_tesseract:
            print("❌ Critical Error: No OCR library available (Install easyocr or pytesseract)")

    def read_text(self, image_variations):
        """
        Tries to read text from a list of preprocessed images.
        Returns the best result.
        
        Args:
           image_variations: A single numpy array (image) or a list of numpy arrays.
           
        Returns:
            Best detected text string
        """
        best_text = ""
        max_conf = 0.0
        
        # If a single image is passed, wrap it in a list
        if not isinstance(image_variations, list):
            image_variations = [image_variations]
            
        for img in image_variations:
            text, conf = self._read_single_image(img)
            
            # Smart cleanup
            clean_text = self._smart_cleanup(text)
            
            # Heuristic to choose the best result:
            # 1. Prefer longer alphanumeric strings (likely to be full plate)
            # 2. If same length, prefer higher confidence
            
            if len(clean_text) > len(best_text):
                best_text = clean_text
                max_conf = conf
            elif len(clean_text) == len(best_text) and conf > max_conf:
                best_text = clean_text
                max_conf = conf
                
        return best_text
    
    def _read_single_image(self, image):
        """
        Reads text from a single image using configured OCR engine
        """
        text = ""
        conf = 0.0
        
        if self.use_easyocr:
            try:
                # detail=1 gives bounding box, text, and confidence
                # paragraph=False treats each line separately (good for plates)
                results = self.reader.readtext(image, detail=1, paragraph=False)
                
                # Sort results from left to right based on bounding box x-coordinate
                # bbox is [[x_min, y_min], [x_max, y_min], [x_max, y_max], [x_min, y_max]]
                results.sort(key=lambda r: r[0][0][0]) 
                
                # Join texts found
                text_parts = []
                total_conf = 0
                count = 0
                
                for (_, txt, confidence) in results:
                    # Filter out low confidence noise or very short distinct blocks usually noise
                    if confidence > 0.3: 
                        text_parts.append(txt)
                        total_conf += confidence
                        count += 1
                
                text = "".join(text_parts)
                if count > 0:
                    conf = total_conf / count
                    
            except Exception as e:
                print(f"EasyOCR Error: {e}")
                
        elif self.use_tesseract:
            try:
                # Tesseract configuration for single line of text
                # psm 7 = Treat the image as a single text line.
                custom_config = r'--oem 3 --psm 7 -c tessedit_char_whitelist=ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789'
                text = pytesseract.image_to_string(image, config=custom_config)
                conf = 0.5 # Tesseract doesn't give confidence easily with image_to_string
            except Exception as e:
                print(f"Tesseract Error: {e}")
                
        return text, conf
        
    def _smart_cleanup(self, text):
        """
        Cleans up OCR text and corrects common mistakes for license plates.
        """
        if not text:
            return ""

        # Upper case and remove special characters
        text = text.upper()
        # Remove anything that is NOT A-Z or 0-9
        text = re.sub(r'[^A-Z0-9]', '', text)
        
        if len(text) < 4:
            return ""

        # Common OCR Logic Errors Mapping
        # This is a bit tricky since 'O' can be '0' and '0' can be 'O'.
        # We can use position based logic if we assume standard format strings, 
        # but plates vary. 
        # A safer bet for generic "fix":
        
        # 1. Letters that look like numbers (to be fixed if found in numeric positions)
        # 2. Numbers that look like letters (to be fixed if found in alpha positions)
        
        # Indian Plate Standard: SS DD SS DDDD (Total 10)
        # or old: SS DD DDDD (Total 8-9)
        # Commercial: SS DD S DDDD
        
        text_list = list(text)
        length = len(text_list)
        
        # Helper dicts
        dict_char_to_int = {'O': '0', 'I': '1', 'Z': '2', 'J': '3', 'A': '4', 'S': '5', 'G': '6', 'T': '7', 'B': '8', 'Q': '0'}
        dict_int_to_char = {'0': 'O', '1': 'I', '2': 'Z', '3': 'J', '4': 'A', '5': 'S', '6': 'G', '7': 'T', '8': 'B'}
        
        # Heuristic: First 2 chars are usually State Code (Letters)
        for i in range(min(2, length)):
            if text_list[i] in dict_int_to_char:
                text_list[i] = dict_int_to_char[text_list[i]]
                
        # Heuristic: Next 2 chars are usually District Code (Numbers)
        # Indices 2, 3
        if length >= 4:
            for i in range(2, 4):
                 if text_list[i] in dict_char_to_int:
                    text_list[i] = dict_char_to_int[text_list[i]]

        # Heuristic: Last 4 chars are usually unique number (Numbers)
        # Indices length-4 to length
        if length >= 8:
            for i in range(length - 4, length):
                 if text_list[i] in dict_char_to_int:
                    text_list[i] = dict_char_to_int[text_list[i]]
                    
        clean_text = "".join(text_list)
        return clean_text

if __name__ == "__main__":
    ocr = OCRReader()
    # Mock test if needed
    print("OCR Reader Loaded")
