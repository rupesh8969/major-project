"""
Image Preprocessing Utilities
This module contains functions to preprocess number plate images
for better OCR accuracy.
"""

import cv2
import numpy as np

def preprocess_plate(image):
    """
    Main preprocessing function that returns the best version for OCR.
    It tries to create a high-contrast,, noise-free image.
    """
    # 1. Resize (Upscale) - OCR works better on larger text
    # Scale up if width is small
    height, width = image.shape[:2]
    if width < 300:
        scale = 300 / width
        image = cv2.resize(image, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    
    # 2. Convert to grayscale
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()
        
    # 3. Denoise
    denoised = cv2.bilateralFilter(gray, 11, 17, 17)
    
    # 4. Enhance Contrast using CLAHE
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    enhanced = clahe.apply(denoised)
    
    # 5. Thresholding (Binarization)
    # Otsu's thresholding automatically finds optimum threshold
    _, binary = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    return binary

def get_preprocessing_variations(image):
    """
    Returns a list of different preprocessed versions of the plate image.
    Different OCR engines/lighting conditions might prefer different processing.
    """
    variations = []
    
    # Variation 1: Grayscale + Resize (Basic)
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()
        
    height, width = gray.shape[:2]
    if width < 300:
        scale = 300 / width
        gray = cv2.resize(gray, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    
    variations.append(gray)
    
    # Variation 2: Contrast Enhanced (CLAHE)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    contrast = clahe.apply(gray)
    variations.append(contrast)
    
    # Variation 3: Binary (Thresholded)
    _, binary = cv2.threshold(contrast, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    variations.append(binary)
    
    # Variation 4: Denoised Binary
    denoised = cv2.fastNlMeansDenoising(binary, None, 10, 7, 21)
    variations.append(denoised)
    
    return variations

    white_pixels = np.sum(binary == 255)
    black_pixels = np.sum(binary == 0)
    
    if white_pixels > black_pixels:
        binary = cv2.bitwise_not(binary)
    
    # Dilate to make characters thicker
    kernel = np.ones((2, 2), np.uint8)
    dilated = cv2.dilate(binary, kernel, iterations=1)
    
    return dilated

def preprocess_for_dark_images(image):
    """
    Special preprocessing for dark/night images
    """
    
    # Convert to grayscale
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image.copy()
    
    # Increase brightness and contrast
    # Formula: new_image = alpha * image + beta
    alpha = 1.5  # Contrast control
    beta = 50    # Brightness control
    
    adjusted = cv2.convertScaleAbs(gray, alpha=alpha, beta=beta)
    
    # Apply histogram equalization
    equalized = cv2.equalizeHist(adjusted)
    
    # Denoise
    denoised = cv2.fastNlMeansDenoising(equalized, None, 10, 7, 21)
    
    # Threshold
    _, binary = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    
    return binary

def remove_borders(image):
    """
    Remove plate borders to keep only the text region
    Useful when plate has thick colored borders
    """
    
    # Find contours
    contours, _ = cv2.findContours(image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    if not contours:
        return image
    
    # Get the largest contour (assumed to be the plate content)
    largest_contour = max(contours, key=cv2.contourArea)
    
    # Get bounding rectangle
    x, y, w, h = cv2.boundingRect(largest_contour)
    
    # Crop to content
    cropped = image[y:y+h, x:x+w]
    
    return cropped

def deskew(image):
    """
    Correct skewed/tilted plate images
    This improves OCR accuracy for angled plates
    """
    
    # Find all white pixels
    coords = np.column_stack(np.where(image > 0))
    
    if len(coords) < 10:
        return image
    
    # Find minimum area rectangle
    angle = cv2.minAreaRect(coords)[-1]
    
    # Normalize angle
    if angle < -45:
        angle = -(90 + angle)
    else:
        angle = -angle
    
    # Rotate image to deskew
    (h, w) = image.shape[:2]
    center = (w // 2, h // 2)
    M = cv2.getRotationMatrix2D(center, angle, 1.0)
    rotated = cv2.warpAffine(image, M, (w, h), flags=cv2.INTER_CUBIC, 
                            borderMode=cv2.BORDER_REPLICATE)
    
    return rotated

def auto_preprocess(image):
    """
    Automatically choose best preprocessing method
    Tries multiple methods and picks the best one
    """
    
    # Try all preprocessing methods
    methods = [
        preprocess_plate(image),
        preprocess_aggressive(image),
        preprocess_for_dark_images(image)
    ]
    
    # Score each method based on image quality metrics
    scores = []
    
    for processed in methods:
        # Calculate variance (sharpness measure)
        variance = cv2.Laplacian(processed, cv2.CV_64F).var()
        
        # Calculate edge density
        edges = cv2.Canny(processed, 50, 150)
        edge_density = np.sum(edges) / edges.size
        
        # Combined score
        score = variance * 0.7 + edge_density * 100000 * 0.3
        scores.append(score)
    
    # Return the best preprocessed image
    best_idx = np.argmax(scores)
    return methods[best_idx]

def enhance_contrast(image):
    """
    Enhance image contrast for better visibility
    """
    
    # Apply CLAHE
    clahe = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8))
    
    if len(image.shape) == 3:
        # Convert to LAB color space
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        
        # Apply CLAHE to L channel
        l = clahe.apply(l)
        
        # Merge and convert back
        enhanced_lab = cv2.merge([l, a, b])
        enhanced = cv2.cvtColor(enhanced_lab, cv2.COLOR_LAB2BGR)
    else:
        # Grayscale image
        enhanced = clahe.apply(image)
    
    return enhanced

def sharpen_image(image):
    """
    Sharpen the image to make text clearer
    """
    
    # Create sharpening kernel
    kernel = np.array([[-1, -1, -1],
                      [-1,  9, -1],
                      [-1, -1, -1]])
    
    # Apply kernel
    sharpened = cv2.filter2D(image, -1, kernel)
    
    return sharpened

# Example usage and testing
if __name__ == "__main__":
    import os
    
    test_image = "test_plate.jpg"
    
    if os.path.exists(test_image):
        # Load image
        image = cv2.imread(test_image)
        
        print("🔧 Testing preprocessing methods...")
        
        # Test standard preprocessing
        processed = preprocess_plate(image)
        cv2.imwrite("preprocessed_standard.jpg", processed)
        print("✅ Standard preprocessing saved")
        
        # Test aggressive preprocessing
        processed_aggressive = preprocess_aggressive(image)
        cv2.imwrite("preprocessed_aggressive.jpg", processed_aggressive)
        print("✅ Aggressive preprocessing saved")
        
        # Test dark image preprocessing
        processed_dark = preprocess_for_dark_images(image)
        cv2.imwrite("preprocessed_dark.jpg", processed_dark)
        print("✅ Dark image preprocessing saved")
        
        # Test auto preprocessing
        processed_auto = auto_preprocess(image)
        cv2.imwrite("preprocessed_auto.jpg", processed_auto)
        print("✅ Auto preprocessing saved")
        
        print("\n📁 All preprocessing results saved!")
    else:
        print("⚠️ No test image found. Place test_plate.jpg in the same directory.")
