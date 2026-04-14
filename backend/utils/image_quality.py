"""
Image Quality Analysis and Character Confidence Utils
Enhanced analysis for better OCR accuracy reporting
"""

import cv2
import numpy as np

def analyze_image_quality(image):
    """
    Analyze the quality of an image for license plate recognition
    Returns a quality score (0-100) and feedback text
    """
    if image is None or image.size == 0:
        return 0, "Invalid image"
    
    # Convert to grayscale if needed
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()
    
    quality_checks = {}
    scores = []
    
    # 1. Check brightness (Laplacian variance for sharpness)
    laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
    sharpness_score = min(100, (laplacian_var / 100))
    quality_checks['sharpness'] = sharpness_score
    scores.append(sharpness_score * 0.25)  # 25% weight
    
    # 2. Check contrast
    contrast = gray.std()
    contrast_score = min(100, (contrast / 40) * 100)
    quality_checks['contrast'] = contrast_score
    scores.append(contrast_score * 0.25)  # 25% weight
    
    # 3. Check brightness level (not too dark, not too bright)
    brightness = gray.mean()
    if brightness < 50:
        brightness_score = 30  # Too dark
    elif brightness > 200:
        brightness_score = 50  # Too bright
    else:
        brightness_score = 100  # Good
    quality_checks['brightness'] = brightness_score
    scores.append(brightness_score * 0.25)  # 25% weight
    
    # 4. Check for noise (edge density)
    edges = cv2.Canny(gray, 50, 150)
    edge_density = np.count_nonzero(edges) / edges.size * 100
    noise_score = max(0, 100 - edge_density * 2)
    quality_checks['noise'] = noise_score
    scores.append(noise_score * 0.25)  # 25% weight
    
    # Calculate final score
    final_score = sum(scores)
    final_score = max(0, min(100, final_score))
    
    # Generate feedback
    feedback = []
    
    if quality_checks['sharpness'] < 40:
        feedback.append("⚠️ Image is blurry - try a sharper photo")
    
    if quality_checks['contrast'] < 50:
        feedback.append("⚠️ Low contrast - improve lighting")
    
    if quality_checks['brightness'] < 70:
        feedback.append("⚠️ Too dark - increase brightness")
    elif quality_checks['brightness'] < 100:
        feedback.append("⚠️ Slightly overexposed")
    
    if quality_checks['noise'] < 60:
        feedback.append("⚠️ High noise - use higher resolution")
    
    if not feedback:
        feedback.append("✅ Image quality is good!")
    
    return int(final_score), " | ".join(feedback)

def generate_plate_format_info(plate_text):
    """
    Parse and analyze Indian license plate format
    Returns state code, vehicle type, and format validation
    """
    if not plate_text or len(plate_text) < 4:
        return {
            "valid": False,
            "format": "Invalid",
            "state_code": "Unknown",
            "vehicle_type": "Unknown"
        }
    
    # Remove all special characters
    clean_text = ''.join(c for c in plate_text if c.isalnum()).upper()
    
    # Indian plate standard formats:
    # New Format: XX DD XX DDDD (Total 10 characters)
    # Old Format: XX DD DDDD (Total 8 characters)
    # Bikes: XX DD D (Total 4-5 characters)
    
    state_code = "Unknown"
    vehicle_type = "Unknown"
    format_type = "Invalid"
    is_valid = False
    
    if len(clean_text) == 10:
        # New format: 2 Letters + 2 Digits + 2 Letters + 4 Digits
        if clean_text[0:2].isalpha() and clean_text[2:4].isdigit() and \
           clean_text[4:6].isalpha() and clean_text[6:10].isdigit():
            state_code = clean_text[0:2]
            vehicle_type = "Four Wheeler"
            format_type = "New Format (Standard)"
            is_valid = True
    
    elif len(clean_text) == 8 or len(clean_text) == 9:
        # Old format or commercial
        if clean_text[0:2].isalpha() and clean_text[2:4].isdigit():
            state_code = clean_text[0:2]
            vehicle_type = "Commercial/Special"
            format_type = "Old Format"
            is_valid = True
    
    return {
        "valid": is_valid,
        "format": format_type,
        "state_code": state_code,
        "vehicle_type": vehicle_type,
        "plate_text": clean_text
    }

def estimate_character_confidence(text, avg_confidence_from_ocr):
    """
    Estimate per-character confidence scores
    For display purposes - shows which characters are less reliable
    """
    if not text:
        return {}
    
    char_confidence = {}
    
    # Basic heuristic: characters from OCR confidence varies
    # For simplified version, distribute the average confidence with some variance
    for i, char in enumerate(text):
        # Add some variance based on character type
        if char.isdigit():
            # Digits can be confused with letters (0-O, 1-I, etc)
            base_conf = avg_confidence_from_ocr * 0.95
        else:
            # Letters tend to be more reliable
            base_conf = avg_confidence_from_ocr * 1.05
        
        # Add position-based variance (middle chars usually better)
        position_factor = 1.0 - (abs(i - len(text) / 2) / len(text)) * 0.1
        
        char_confidence[f"char_{i}_{char}"] = min(100, max(0, base_conf * position_factor))
    
    return char_confidence

